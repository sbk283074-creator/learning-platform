---
chapter: 61
part: 12
title: Null Safety and Data Classes — What the Compiler Refuses
summary: Kotlin's one genuinely new idea -- nullability as part of the type, not a convention -- plus the data class that generates what Chapter 16's record generates, with both member lists read back off the JVM and compared.
minutes: 55
tags: [kotlin, null-safety, data-class, records, destructuring, compiler-errors]
---

Chapter 13 spent a chapter on the `NullPointerException`: why it happens, why
`Optional` helps and does not solve it, and why the annotation-based approaches
were conventions that a determined caller could ignore. Kotlin's answer is
different in kind, not in degree. It puts nullability into the *type*, and then
makes the compiler refuse the call that Java would have allowed. This chapter is
about what that buys, what it costs, and how to read the compiler when it says
no.

The second half is the data class, which is Kotlin's record -- and the honest
claim about it is not "shorter" but "the same machinery, spelled differently".
Both claims in this chapter are settled by asking the JVM rather than by
remembering.

## Two types, not one

`String` and `String?` are different types in Kotlin, and only the first one
answers to `.length`. That single sentence is the whole feature; everything else
is syntax for getting from one to the other. There are four moves, and this
program exercises all of them:

```kotlin run
@file:JvmName("SmartenKt")

/**
 * Null safety, as four behaviours rather than a rule.
 *
 * The type is the feature: `String` and `String?` are different types, and the
 * compiler refuses to treat the second as the first. What Java spends Chapter 13
 * preventing by convention -- `Optional`, annotations, code review -- Kotlin
 * spends a type annotation on, and the four lines below are the whole vocabulary:
 *
 *   ?.        call only if not null
 *   ?:        supply a value when the left side is null
 *   !!        assert not-null, and pay for being wrong at runtime
 *   if (x != null)  a smart cast: inside the branch, the type is non-null
 *
 * The `!!` case is caught rather than allowed to crash, because the point is the
 * *exception class*, not a stack trace -- and a stack trace is not reproducible
 * text.
 */
data class Badge(val title: String?, val points: Int)

fun labelOf(badge: Badge): String =
    badge.title?.trim()?.ifEmpty { null } ?: "untitled"

fun main() {
    println("null title    : " + labelOf(Badge(null, 3)))
    println("blank title   : " + labelOf(Badge("   ", 3)))
    println("padded title  : " + labelOf(Badge("  Scout  ", 3)))

    val forced: String? = null
    val outcome = try {
        forced!!.length
        "no exception"
    } catch (e: NullPointerException) {
        e.javaClass.simpleName
    }
    println("forcing with !!: " + outcome)

    val name: String? = "Ranger"
    if (name != null) {
        println("smart cast     : " + name.length + " characters")
    }
}
```

```text
null title    : untitled
blank title   : untitled
padded title  : Scout
forcing with !!: NullPointerException
smart cast     : 6 characters
```

Read the first three lines together, because they are the pattern you will write
most often. `?.` means "call only if the receiver is not null", so a chain of them
stops at the first null and the whole expression becomes null. `?:` means "use
this instead if the left side is null", which is how the chain gets a value. The
combination -- `title?.trim()?.ifEmpty { null } ?: "untitled"` -- is one
expression that would be four nested `if` statements in Java, and it is *total*:
there is no input for which it throws.

The fourth line is the honest one. `!!` is Kotlin's escape hatch: it says "I know
better than the compiler", and if you are wrong you get exactly the
`NullPointerException` Chapter 13 taught you to fear. The exception class is
printed rather than the stack trace, because a stack trace is not reproducible
text -- but the class is the point. `!!` does not remove the null check. It moves
it from compile time to runtime, and it is the only operator in the language that
can reintroduce Java's oldest bug.

The fifth line is the quiet one and the most useful. Inside `if (name != null)`,
the compiler *knows* the type is `String`, so `name.length` compiles without any
operator at all. This is a smart cast, and it means the common case costs nothing
to read: check once, then use the value normally.

## The call the compiler refuses

Here is what Java would have compiled and Kotlin will not:

```kotlin bad
/**
 * The mistake Chapter 13 taught you to fear, written on purpose: calling a member
 * on something that might be null.
 *
 * In Java this compiles and blows up in production. In Kotlin it does not
 * compile, and the message names both the receiver type and the two ways out.
 * That is the whole trade in one diagnostic -- a class of runtime failure moved
 * to the compiler, paid for with a `?.` or a `!!` at every call site.
 */
fun describe(title: String?): Int {
    return title.length
}
```

```text
error: only safe (?.) or non-null asserted (!!.) calls are allowed on a nullable receiver of type 'String?'.
```

Read the message as a grammar. It names the receiver type -- `String?`, with the
question mark that is the entire cause -- and then lists the two legal ways
forward: `?.` or `!!`. There is no third option, and that is deliberate. The
language is not warning you; it is declining to guess which of the two you meant,
because the two have completely different consequences and only you know which
one is right.

Compare the two failure modes honestly. Java's version compiles, ships, and
throws at 3 a.m. on a code path nobody exercised. Kotlin's version does not
compile, and the cost is paid by the developer at their desk. The trade is not
free -- you will write `?.` in places where you know the value cannot be null --
but the direction of the trade is right, and it is the one thing Kotlin offers
that Java has no equivalent for. `Optional` is a wrapper you can ignore;
`String?` is a type you cannot.

## What a data class generates

A data class is the Kotlin you will write most, because the language makes the
common case one line. The claim to check is Chapter 60's table row -- that a data
class generates what a record generates -- so this chapter asks the JVM instead
of trusting the row:

```kotlin run
@file:JvmName("GeneratedKt")

/**
 * What a data class actually generates, read back off the JVM.
 *
 * The claim under test is the one Chapter 60 made in a table row: a data class
 * generates what a record generates. The proof is not the source -- it is the
 * member list, which is the same list Chapter 16's record produced: accessors,
 * `componentN` for destructuring, `copy`, and the three `Object` methods. Kotlin
 * adds exactly one thing Java has no syntax for, `copy$default`, for the same
 * reason `greet$default` existed in Chapter 60.
 */
data class Badge(val title: String, val points: Int)

fun main() {
    val first = Badge("Scout", 3)
    println("toString   : " + first)
    println("equals     : " + (first == Badge("Scout", 3)))
    println("copy       : " + first.copy(points = 9))

    val (title, points) = first
    println("destructure: " + title + " / " + points)

    val generated = Badge::class.java.declaredMethods.map { it.name }.sorted()
    println("generated  :")
    generated.chunked(3).forEach { println("  " + it.joinToString(", ")) }
}
```

```text
toString   : Badge(title=Scout, points=3)
equals     : true
copy       : Badge(title=Scout, points=9)
destructure: Scout / 3
generated  :
  component1, component2, copy
  copy$default, equals, getPoints
  getTitle, hashCode, toString
```

Now the same job, in Java, from Chapter 16's record:

```java run
import java.lang.reflect.Method;
import java.util.Arrays;
import java.util.stream.Collectors;

/**
 * The record from Chapter 16 doing the same job, so the two member lists can be
 * compared rather than described.
 *
 * The one visible difference is destructuring. Kotlin has a syntax for it and
 * compiles it to `componentN` calls; Java has the same generated methods and no
 * syntax, so the reader writes `first.title()` by hand. The machinery is
 * identical -- which is the point of reading both lists side by side.
 */
public class Generated {
    record Badge(String title, int points) {}

    public static void main(String[] args) {
        Badge first = new Badge("Scout", 3);
        System.out.println("toString   : " + first);
        System.out.println("equals     : " + first.equals(new Badge("Scout", 3)));
        System.out.println("copy       : " + new Badge(first.title(), 9));
        System.out.println("destructure: " + first.title() + " / " + first.points());

        String generated = Arrays.stream(Badge.class.getDeclaredMethods())
                .map(Method::getName).sorted().collect(Collectors.joining(", "));
        System.out.println("generated  : " + generated);
    }
}
```

```text
toString   : Badge[title=Scout, points=3]
equals     : true
copy       : Badge[title=Scout, points=9]
destructure: Scout / 3
generated  : equals, hashCode, points, title, toString
```

Both transcripts are member lists read back off the running JVM, and putting them
side by side is more useful than any prose summary:

| | Kotlin `data class` | Java `record` |
| --- | --- | --- |
| Accessors | `getTitle()`, `getPoints()` | `title()`, `points()` |
| Destructuring | `component1()`, `component2()` | none |
| Copy | `copy()`, `copy$default()` | none |
| `Object` methods | `equals`, `hashCode`, `toString` | `equals`, `hashCode`, `toString` |
| `toString` shape | `Badge(title=Scout, points=3)` | `Badge[title=Scout, points=3]` |

Three things fall out of that table, and each one matters in real code.

**The accessors are named differently.** Kotlin generates JavaBean-style
`getTitle()`; a record generates `title()`. Both are "just an accessor", and the
difference is invisible until Kotlin code calls a Java record -- where the
property syntax lines up with the record's accessor, not with a bean's -- or until
a reflection-based framework looks for `getX`. This is the first concrete place
where the interop boundary has a *shape*, and the next chapter is about it.

**Kotlin generates two things a record does not**: `copy` and `componentN`.
`copy` is how you get a changed copy of an immutable object without a builder,
and `componentN` is what destructuring compiles to -- the `val (title, points) =
first` line above is exactly two `componentN` calls. A record has the same
information and no syntax for either, so Java writes `new Badge(first.title(),
9)` by hand.

**The `Object` methods are the same in both**, which is the part people get
wrong. A data class's `equals` compares every primary-constructor property --
exactly what a record's does, and exactly the same warning applies: the day one
of those properties is an array, both of them compare references and both of them
are wrong. Chapter 16's pitfall was not a Java pitfall. It was a
generated-`equals` pitfall.

## When the generator refuses

There is one more `data class` rule worth meeting, because it is the language
declining to generate something meaningless:

```kotlin bad
/**
 * A data class with no constructor parameters -- rejected.
 *
 * The rule exists because everything a data class generates is derived from the
 * parameters: `equals`, `hashCode`, `toString`, `copy`, and `componentN`. With
 * none, there is nothing to derive from and the generated members would be
 * either trivial or wrong. Kotlin refuses rather than emitting a class whose
 * `equals` compares nothing.
 */
data class Empty()
```

```text
error: data class must have at least one primary constructor parameter.
```

Everything a data class generates is derived from its primary-constructor
parameters. With none, `equals` would compare nothing -- which means every
instance would equal every other, `hashCode` would be constant, and `copy` would
be pointless. Rather than emit a class whose `equals` is a lie, Kotlin refuses.
That is the same instinct as the nullability rule: when the compiler cannot know
what you meant, it says so instead of choosing.

:::scenario The partner API that sometimes omits a field

Bulletin, the web service from Part IV, ingests JSON from a partner. The payload
has a `nickname` field that is documented as required and is, in practice, absent
about one request in a thousand. The Java handler parses it into a `String`, the
value is `null` on those requests, and the failure surfaces three frames later
when something calls a method on it.

The team is rewriting the ingestion module in Kotlin. Where exactly does the
nullability go?

:::solution

Answer: exactly one place, at the parse boundary -- and then it stops.

The mistake is to model the absence in the domain. If `Nickname` becomes
`String?` all the way down, every function that touches it grows a `?.` and the
type system has bought you nothing but punctuation. The point of a nullable type
is that it is a *boundary* type: it describes a value whose absence is expected,
and the job is to decide once, at the edge, what absence means.

So the module has one nullable type and it is the wire format:

- A `data class` mirroring the payload, with `val nickname: String?` -- because
  the wire genuinely permits absence.
- One mapping function from wire to domain, whose whole job is to answer the
  question: is an absent nickname acceptable? If it is not, throw here, with the
  request id, and the failure is one frame from its cause instead of twelve. If
  it is, substitute the documented default and the domain type is plain `String`.
- Everything downstream sees `String`. No `?.` anywhere past the mapper, because
  there is nothing nullable left to guard.

The measurable part: run Chapter 54's allocation profile before and after. The
mapping adds one object per request, and if the profile does not move, the
boundary cost nothing. The honest part: the same design works in Java with
`Optional` -- the difference is that Kotlin's compiler enforces it, and Java's
reviewer does.

:::

:::pitfall `!!` is not a null check, it is a promise

The trap is reading `!!` as "make this non-null". It does not. It asserts, at
runtime, that the value is already non-null -- and if that assertion is false you
get a `NullPointerException` with a message pointing at the `!!`, which is one
frame away from the actual cause. You have not fixed anything; you have moved the
failure to a place that is harder to debug than the original, and silenced the
compiler that was trying to help.

Three habits that keep it honest:

- **Use `!!` only where a null is genuinely impossible**, and say why in a
  comment. `!!` on a value that came from a `Map` lookup is a bug waiting; `!!` on
  a `lateinit` that was assigned in the same function is a fact.
- **Prefer `?:` with a real default** wherever absence is survivable. It is
  shorter than `!!` plus a null check and it cannot throw.
- **Prefer `requireNotNull(x) { "message" }`** when the value must be present:
  it throws `IllegalArgumentException` with *your* message instead of an NPE with
  the compiler's, and the message can name the request, the field, and what was
  expected.

A codebase that has learned this has very few `!!` in it, and every one of them
has a reason next to it.

:::

## Key takeaways

- `String` and `String?` are different types. Only the second needs an operator
  to reach a member, and that is the whole feature -- Kotlin's one idea with no
  exact Java twin.
- The four moves are `?.` to call conditionally, `?:` to supply a default, `!!`
  to assert, and a plain null check to earn a smart cast. The fourth costs
  nothing to read and should be your default.
- The compiler's refusal names the receiver type and the two legal escapes. It
  declines to guess, which is the correct behaviour when the two escapes have
  different consequences.
- A data class generates the same `Object` methods a record does, plus `copy`
  and `componentN`. The `equals` pitfall is shared: both compare every component,
  so both are wrong the day a component is an array.
- The generated accessors are named differently -- Kotlin's `getTitle()` against
  a record's `title()` -- and that difference is visible at the interop boundary
  and to reflection-based frameworks.
- Model nullability at the boundary, not in the domain. One nullable wire type
  and one mapping function beat `String?` threaded through every signature.
- `!!` is a promise about runtime, not a check. Prefer `?:` with a default, or
  `requireNotNull` with a message that names the field and the request.

## Practice

- [ ] Build a `data class` with a nullable field and write one function that
      returns a non-null value for it using `?.`, `?:` and a smart cast. Compile
      all three versions and compare the bytecode with `javap`.
- [ ] Take the `Unsafe.kt` block from this chapter and fix it three ways: with
      `?.`, with `!!`, and with an early return. Which one changes the function's
      return type, and is that a good thing?
- [ ] Write a data class with an array component and prove its generated `equals`
      is wrong. Then fix it. Explain in one sentence why a record has the same
      bug.
- [ ] Write a data class, then call `copy` with two different named arguments and
      record what the generated `copy$default` receives. Predict the bitmask
      before you look.
- [ ] Port one of Chapter 13's `Optional`-based methods to Kotlin using `String?`
      and no `Optional` at all. Note every call site that changed and every one
      that did not.

## Solutions

:::solution Exercise 1

```kotlin compile
data class Profile(val nickname: String?)

fun display(profile: Profile): String = profile.nickname?.trim() ?: "anonymous"

fun safeLength(profile: Profile): Int {
    val name = profile.nickname ?: return 0
    return name.length
}
```

`display` returns `String` because `?:` supplies a value; `safeLength` returns
`Int` and gets there through an early return, which the compiler treats as
proof that `name` is non-null for the rest of the function. That is the smart cast
again, in its most useful form: one `?: return`, and the whole rest of the
function is written as if nullability did not exist.

:::

:::solution Exercise 2

```kotlin compile
fun describe(title: String?): Int {
    return title?.length ?: 0
}

fun describeOrThrow(title: String?): Int {
    return title!!.length
}

fun describeGuarded(title: String?): Int {
    if (title == null) return 0
    return title.length
}
```

All three return `Int`; only the first two are safe. `describeOrThrow` is the one
to notice: its *return type* is identical to the others, so nothing in the
signature tells a caller that it can throw. That is the real cost of `!!` -- it
makes a function's failure mode invisible to everyone who did not read its body.

:::

:::solution Exercise 3

```kotlin compile
data class Tags(val names: Array<String>)

fun main() {
    val a = Tags(arrayOf("x"))
    val b = Tags(arrayOf("x"))
    println(a == b)
}
```

Prints `false`. The generated `equals` delegates to `Array.equals`, which is
reference identity, so two structurally identical arrays compare unequal. The fix
is to make the component a `List<String>`, which compares structurally -- or to
write `equals` by hand, which is exactly the work the data class was supposed to
save. A record has the same defect for the same reason, and this is why
Chapter 16's pitfall generalises: the bug belongs to *generated* `equals`, not to
Java.

:::

:::solution Exercise 4

```kotlin compile
data class Point(val x: Int, val y: Int)

fun main() {
    val p = Point(1, 2)
    println(p.copy(x = 9, y = 8))
}
```

`copy` takes every property plus a bitmask, so `copy$default` receives the
original object, the two new values, an `int` flag and a `null` marker. The
bitmask is how one method covers all four combinations of supplied and defaulted
arguments -- the same mechanism as Chapter 60's `greet$default`, and the reason
Kotlin does not need a builder for a small immutable type.

:::

:::solution Exercise 5

The translation is mostly deletion. `Optional<String> findNickname()` becomes
`String? findNickname()`, `opt.isPresent()` becomes `!= null`, `opt.orElse("x")`
becomes `?: "x"`, and `opt.map(String::trim).orElse(null)` becomes
`nickname?.trim()`. Call sites that already checked for null do not change at all,
because a Java null check and a Kotlin null check compile to the same thing.

What does change is every place that *stored* the `Optional` -- in a field, a
list, a return type used as a generic parameter. Those disappear, because
nullability in Kotlin is a property of a type rather than a wrapper around one.
That is the practical difference: `Optional` is a value you can pass around
carelessly, and `String?` is a fact the compiler will not let you ignore.

:::
