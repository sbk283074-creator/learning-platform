"""Chapter 51 -- Class Loading, Reflection and the JIT.

The last chapter of the internals Part. Chapter 49 read the class file, chapter 50 read
the heap; this one reads the two things that happen between the file and the machine code
-- the loader that finds and initializes a class, and the compiler that runs while the
program does.

Every claim is a captured transcript. The two modes in which the JIT's decision is
reproducible (`-Xint` and `-Xcomp`) are the two that appear in a fence; the mode where it
is not is described in prose, and the program that measures it prints a relation rather
than a number.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from javagen import Gen  # noqa: E402

CHAPTERS = HERE.parent.parent.parent / "chapters"
gen = Gen(HERE, CHAPTERS, "51-class-loading-reflection-and-the-jit.md")

BLOCKS = {
    "core": gen.run_files(["Runner.java", "Boot.java", "Loader.java", "Shape.java",
                           "Reflect.java", "Twice.java", "Broken.java", "Depth.java"]),
    "load": gen.sh("load.sh", "run-project"),
    "chain": gen.sh("chain.sh", "run-project"),
    "reflect": gen.sh("reflect.sh", "run-project"),
    "modules": gen.sh("modules.sh", "run-project"),
    "jit": gen.sh("jit.sh", "run-project"),
    "scenario": gen.sh("scenario.sh", "run-project"),
    "broken": gen.sh("broken.sh", "run-project"),
    "missing": gen.throw("Missing.java", "java.lang.ClassNotFoundException", 1),
    "rawclass": gen.bad("RawClass.java", "incompatible types", 5),
    "legacy": gen.warn("Legacy.java", "newInstance() in Class has been deprecated", 5),
    "sol1": gen.run("Once.java"),
    "sol2": gen.run("Members.java"),
    "sol3": gen.run("Unwrap.java"),
    "sol4": gen.run("ReflectArray.java"),
}

TEMPLATE = r"""---
chapter: 51
part: 8
title: Class Loading, Reflection and the JIT
summary: A class is found, loaded, linked and initialized, and those are four steps with different timing; `loadClass` loads and `Class.forName` initializes; three loaders delegate upward, so a JDK class always comes from the bootstrap one; reflection can read what the compiler would not let you write and the module system still decides what it may touch; the same class file loaded by two loaders is two types; a class whose initializer throws is broken for good and reports it differently the second time; and the JIT changes the size of a stack frame, so how deep a stack goes is a measurement of the compiler rather than of the stack.
minutes: 80
tags: [class-loading, classloader, reflection, modules, jit, stack, initialization]
---

Chapter 49 read the class file as a data structure, and Chapter 50 read the heap as a
graph. Between the file and the running program there are two more things this Part has
not looked at, and they are the last two.

The first is the loader. A `.class` file on a disk is not a class; something has to find
it, read it, check that it is well-formed, turn its constant pool into real references,
run its static initializers, and remember it under a name. Those are separate steps with
separate timing, and the difference between them is the reason a static block can run at a
moment that surprises you.

The second is the compiler. Java has two compilers: `javac` before the program runs, which
Chapter 49 covered, and the one *inside* the JVM that runs while the program does. That
second compiler is why a method's performance can change after it has been called ten
thousand times, and -- the part that is genuinely strange -- why the *size of a stack
frame* depends on what it decided. A measurement of how deep a stack can go is therefore
not a measurement of the stack.

Four ideas, each of which will be measured rather than asserted:

1. Loading and initializing are different steps. `loadClass` does the first; `Class.forName`
   does both.
2. There are three loaders, they form a chain, and every one of them delegates upward
   before it looks at its own path.
3. Reflection can reach code the compiler would have refused, and the module system still
   decides what it may touch -- which is a rule about *packages*, not about classes.
4. The JIT is why "warm up the benchmark" is a real instruction and not superstition.

## The whole thing, running first

Eight files. `Runner` is the entry point and the only one with a `main`; the others exist
so that each section can be run on its own. The sections that are *not* reproducible are
not in the default run, and the reason is at the end of this chapter.

@@core@@

Five sections in one run. Read them in order, because they build:

- The first is the one that matters: the same class is asked for twice, once with
  `loadClass` and once with `Class.forName`, and the static initializer runs between the
  two prints that surround only the second call.
- The second names the three loaders and shows which one answers for which class.
- The third prints what reflection can see on a class with private fields and a private
  method, and what happens when a private method throws.
- The fourth shows the one thing reflection is *not* allowed to do to a JDK class.
- The fifth, `Boot: static initializer ran`, is the line to watch. It appears once, and
  the whole chapter is about the conditions under which it would appear twice.

## Loading a class is not initializing it

The first section on its own:

@@load@@

`Boot` has no methods and no fields. Its only content is a static initializer that prints,
which makes it a detector: the line appears if and only if the class has been initialized.

`Boot.class.getClassLoader().loadClass("Boot")` does not initialize it. The first three
lines of the transcript are printed and the detector stays silent, because `loadClass`
loads -- it reads the class file, verifies it, and produces a `Class` object -- and stops
there.

`Class.forName("Boot")` does both. The detector fires between `before forName` and
`after forName`, which is the only place in the transcript where it could fire and still
prove the point.

And the last line says the two calls returned the *same* object. They are not two classes;
they are two steps of one class. Loading is idempotent and initialization is idempotent,
and the order they happen in is the only thing that differs.

That gives the whole vocabulary in one place:

| Step | What happens | When |
| --- | --- | --- |
| Loading | The bytes are found and read; a `Class` object exists | First use, or eagerly via `loadClass` |
| Linking | Verification, preparation (static fields set to their default values), resolution | After loading, before initialization |
| Initialization | Static initializers and static field initializers run | First *active* use |

"Active use" is narrower than it sounds, and the exceptions are worth knowing because they
are the ones people get wrong. A class literal -- `Boot.class` -- loads and does not
initialize, which is why the loader section below can use it without disturbing this one.
Declaring a variable of the type does not initialize it. Creating an array of the type does
not initialize it. What does: `new`, a static method call, a non-constant static field
read, a non-constant static field write, `Class.forName` with one argument, and any
subclass's initialization.

The practical consequence is the "constant" in that list. A `static final` field
initialized with a *constant expression* is not an active use, because Chapter 49 showed
that its value was copied into the caller at compile time -- there is no field read left to
trigger anything. So a class whose only content is constants may never be initialized at
all, and its static block, if it has one, may never run. That is not a bug, and it is
surprising every time.

## Three loaders, and a delegation rule

A class loader has one job: given a binary name, produce a `Class`. There are three of
them, and they are chained.

@@chain@@

`name` in that file is three lines long and is doing real work: a loader's `getName()` is
`"app"` or `"platform"`, and the bootstrap loader has no name at all -- it is represented
by `null`, because it is part of the virtual machine rather than a Java object. So
`null == bootstrap` is not a shortcut; it is the only way the API can express it.

The chain is: bootstrap, then platform, then app. Bootstrap has the core of the JDK --
`java.base`, which is where `String` and `java.util.List` live. Platform has the modules
that are not the core and not yours: XML, SQL, the JDK's own tooling. App has your class
path, which is where `Boot` lives.

The second half of the transcript is the rule that makes this a chain rather than three
unrelated loaders. The app loader was asked for `java.util.List`, and the class came from
the bootstrap loader.

That is delegation: **a loader asks its parent first, and only looks at its own path if
the parent cannot supply the class.** It is why you cannot shadow a JDK class by putting
your own `java.util.List` on the class path -- the app loader never gets to look, because
the bootstrap loader answers first. It is also why a library that must be loadable in
isolation is put in a loader whose parent is `null`, which is exactly what the scenario
below does.

## What reflection can see

`Class` is an object, and almost everything the compiler knows is on it.

@@reflect@@

Four things in that transcript are worth separating, because three of them are specified
and one is not.

**`getMethod` searches upward; `getDeclaredMethod` does not.** `Shape` declares three
methods and does not declare `hashCode`, so `getMethod("hashCode")` finds `Object`'s and
reports that it is declared by `Object`, while `getDeclaredMethod("hashCode")` throws
`NoSuchMethodException`. The naming is the rule: *declared* means "written in this class
file", and everything else means "visible from here".

**`setAccessible(true)` is what reaches a private member.** `describe` is private, and the
call succeeds and returns `square/4`. Note what that means: `private` is a rule the
*compiler* enforces and reflection can be asked to skip. It is not a security boundary in
a single-module program, which is why the next section exists.

**The lists are sorted, and that is not a style choice.** The order of `getDeclaredMethods`
is not specified by anything -- not by the source, not by the class file, not by the JVM
specification. It happens to be stable for a given class file on a given JVM, which is
worse than unstable, because a test written against the raw order passes locally and fails
after a recompile. Every list this chapter prints is sorted first, and so should every list
you compare.

**And the fourth is the one that costs people an afternoon.** `invoke` wraps whatever the
method threw:

:::pitfall The exception inside the reflection call

A reflective call has three failure modes, and only one of them is wrapped.

If the method itself threw, `invoke` catches it and throws `InvocationTargetException`
whose `getCause()` is the real one. So a stack trace from a reflective call has the
reflection machinery at the top and the actual failure buried below it, and the exception
you catch is not the exception you care about. Always `getCause()` before logging, or the
report will name `Method.invoke` as the site of the bug.

If the *lookup* failed -- the method does not exist, or the name or parameter types do not
match -- you get a `ReflectiveOperationException`, and there is no wrapper.

And if the receiver or the argument is the wrong type, you get a plain
`IllegalArgumentException`, because the call never reached the method. That one is not
wrapped, and it is not a `ReflectiveOperationException` either, so a handler that catches
only the latter will let it escape.

:::

## What reflection is not allowed to touch

`setAccessible` is a request, and the module system can refuse it.

@@modules@@

The first half fails, and the message is worth reading in full. The program trims it,
because the last word of the real message is an identity hash of the module object -- a
number that changes every run -- and a transcript containing it would not be reproducible.
What is left is the part that is a fact: the field is `byte[] java.lang.String.value`, and
the refusal is `module java.base does not "opens java.lang" to unnamed module`.

That message is precise about what went wrong, and it is not about `private`. Strong
encapsulation is a rule about *packages*: `java.base` does not open the package
`java.lang` to code in the unnamed module, so nothing in that package is reflectively
reachable regardless of its modifiers. This is why `setAccessible` on JDK internals stopped
working at Java 9 and why every framework that does it anyway ships with a list of
`--add-opens` flags in its documentation.

The second half is that flag, and the same program against the same field succeeds:

```sh
java --add-opens java.base/java.lang=ALL-UNNAMED -cp out Runner modules
```

`--add-opens java.base/java.lang` names a module and a package, and `ALL-UNNAMED` says who
is being granted access -- the class path, which is in the unnamed module because a class
path has no module descriptor. Nothing about the program changed. The permission is
supplied from outside, on the command line, which is the point: a library cannot grant
itself this, and that is deliberate.

## The compiler that runs while your program does

`javac` is not the only compiler in the picture. The JVM contains a second one, and it
looks at your code *while the program is running*.

A measurement first. This is the number of frames that fit on one thread's stack, for one
method that recurses with no base case:

@@jit@@

The first two numbers are the demonstration. Interpreted, the same method reaches
**20590** frames; compiled, it reaches **123558** -- six times as deep. Nothing about the
stack changed, and nothing about the method changed. An interpreted frame carries an
operand stack and a slot for every local; a compiled frame keeps most of that in machine
registers, so it is a fraction of the size. The stack limit is the same in both cases, and
the frames are not.

Those two modes are in the transcript, and the default mode is not, for a reason that is
itself the point. `-Xint` turns the JIT off entirely and `-Xcomp` compiles everything
before the program starts, so in both cases the compiler's decision is already made when
the measurement happens. With no flag at all, the decision is made *during* the run, and
the number moves: the runs this chapter was written against produced 46160, 46042, 46160
and 47117 frames. Four runs, four different answers, none of them wrong. A book cannot
print a number that changes, so the transcript shows the two modes where it does not.

The third group measures that variability honestly. The same method is run three times in
one process: the first descent happens before the compiler has looked at it, the second and
third after. Only the *relation* between them is printed, because only the relation is
reproducible -- whether the method is compiled at tier 3 or tier 4 changes the frame size,
and which tier it reaches is a decision the runtime makes while the program runs. The
first descent always reaches fewer frames, and the second and third always agree with each
other. That is what "the program has warmed up" means, and it is why a benchmark that
reports one number from one run is not a benchmark.

Tier 3 and tier 4 are the two levels of the optimising compiler: tier 3 is the fast,
lightly-optimising one that compiles almost immediately, and tier 4 is the slow one that
inlines, devirtualises and eliminates, and only runs on methods that have proved they are
worth it. A method is compiled by tier 3 first and recompiled by tier 4 later, if it is
still hot. And when tier 4 has made an assumption that turns out to be false -- a
subclass appeared, a branch was never taken and then was -- the compiled code is thrown
away and the method goes back to the interpreter. That is *deoptimisation*, and it is why
"it was fast in the benchmark" and "it is fast in production" are different claims.

:::scenario The class that is two types

A class is initialized once. The previous sections established that, and this one is about
the word that was doing the work in that sentence.

Two loaders are built, each with no parent at all, so neither can find `Boot` anywhere
except the directory on the command line. Each then loads `Boot` by name, with
initialization requested. Watch the initializer, and then watch the comparisons.

@@scenario@@

:::solution

1. **The initializer ran twice.** That is not a contradiction of the previous sections; it
   is the missing qualifier. A class is initialized once *per loader*, and there are two
   loaders here, so there are two classes.
2. **`one == two` is `false`, and `one.equals(two)` is `false` with it.** `Class` does not
   override `equals`, so identity is the comparison -- but the result would be the same
   either way, because these are genuinely two different runtime types that happen to have
   been built from the same bytes.
3. **So `instanceof` fails across them.** A `Boot` from the first loader is not a `Boot`
   from the second, in the only sense that matters to the JVM: an `instanceof` test, a cast,
   or a method parameter will all refuse it. This is the mechanism behind the error you get
   from a plugin system, a hot-reload, or two versions of a library on one class path --
   `ClassCastException: class Boot cannot be cast to class Boot`, which reads like a lie
   until you have seen this transcript.
4. **And the static state is not shared.** Two copies of a class means two copies of every
   static field. A singleton built under the first loader is not the singleton the second
   loader sees, so a "singleton" is only a singleton within one loader -- which is the
   precise reason a `ClassLoader` is the boundary that dependency-injection containers and
   application servers are built around.
5. **The superclass is one type in both, and that is the whole trick.** `one.getSuperclass()`
   and `two.getSuperclass()` are the same `Object`, because `Object` came from the bootstrap
   loader in both cases. A loader with a `null` parent can still find the JDK, because the
   bootstrap loader is consulted before any parent is. That is how you get two copies of
   your own classes and one copy of the language.
6. **The general rule, and the end of this Part.** A class's identity is (name, loader) --
   not the name, and not the file. Everything else follows: delegation, the refusal to
   shadow a JDK class, and the reason `Class.forName` takes a loader as an optional second
   argument. The class file is the contract, as Chapter 49 said; the loader is the
   namespace it is signed in.

:::

:::pitfall The initializer that failed once

A class that fails to initialize does not fail again the same way.

The first attempt throws `ExceptionInInitializerError`, whose cause is the real failure --
here a `NumberFormatException` from a static field initialized out of a configuration value
that was not there. The second attempt throws `NoClassDefFoundError`, whose message names
the *class* rather than the failure, and whose cause is an `ExceptionInInitializerError`
carrying only a description of the original. The text survives; the exception does not, and
neither does the stack trace that named the line.

@@broken@@

So the class is broken for the life of the loader, and the useful report was printed once,
on the first use. A handler that logs the second failure instead of the first has logged a
paraphrase -- and a retry loop around a class initializer is not a retry, because nothing
will be attempted a second time.

:::

## The name that is not there

`Class.forName` takes a string, so the compiler cannot check it, and the failure is a
runtime one.

@@missing@@

It is a checked exception, and that is a design decision worth noticing: the method does not
return `null` and it does not throw an unchecked error. The caller is being told, in the
signature, that a name might not resolve -- which is the right shape for the four situations
this method exists for: a JDBC driver named in a configuration file, a plugin discovered at
runtime, an optional dependency, and a class named in an annotation.

The other shape is worse and more common: `Class.forName` inside a `try` whose `catch` is
empty, or whose handler logs and continues. A missing class is not a warning. If the code
was going to call a method on it, the next thing that happens is a
`NullPointerException` somewhere else, and the two are now unrelated in the report.

## The wildcard the compiler will not narrow

`Class.forName` returns `Class<?>`, and the wildcard is not something you can assign past.

@@rawclass@@

The error names a capture, `CAP#1`, which is the compiler's name for "the unknown type
argument of this particular wildcard" -- a fresh type variable invented to stand for
whatever the runtime will hand back. It cannot be converted to `Class<String>`, because
nothing in the source says the class named by that string is `String`; the string is a
runtime value.

`CAP#1` is stable for a given compilation, which is why it can appear in a transcript at
all, and it is one of the few identifiers in a Java diagnostic that is not a name you wrote.
The fix is a cast, and the cast is where the honesty goes: `(Class<String>) Class.forName(…)`
compiles and warns about an unchecked cast, which is the compiler saying that you have taken
responsibility for a fact it cannot check. That is exactly what `Class.cast` exists for when
you want the check to happen at run time instead.

## The constructor call that was replaced

`Class.newInstance()` is the oldest way to call a no-arg constructor reflectively. It is
deprecated, and the message says which method and which class:

@@legacy@@

The reason is in the signature, not in the speed. `Class.newInstance()` declares that it
throws `InstantiationException` and `IllegalAccessException` -- and it also propagates
*anything the constructor threw*, checked exceptions included, without wrapping them. So
the caller cannot tell a constructor failure from a reflection failure, and a checked
exception that the constructor was never declared to throw appears at a call site that did
not declare it either.

`getDeclaredConstructor().newInstance()` is the replacement, and it is better for one
reason: it wraps whatever the constructor threw in `InvocationTargetException`, exactly as
`Method.invoke` does. The three failure modes are then distinguishable again, which is the
whole content of the pitfall earlier in this chapter -- and it is why the deprecation is
about correctness rather than about style.

## Key takeaways

- Loading, linking and initializing are three steps. `loadClass` does the first,
  `Class.forName` does all three, and only the third runs your static initializers.
- A class is initialized at most once *per loader*. Everywhere in this Part where that
  qualifier was implicit, this chapter makes it explicit.
- `Boot.class` loads and does not initialize. So does declaring a variable of the type, and
  so does creating an array of it.
- A `static final` field holding a constant expression is not an active use, because its
  value was inlined at compile time. A class that is only constants may never be
  initialized.
- There are three loaders -- bootstrap, platform, app -- and the bootstrap one is `null`,
  because it is part of the VM rather than a Java object.
- A loader asks its parent before its own path, which is why you cannot shadow a JDK class
  from the class path.
- A class's identity is (name, loader). The same file loaded twice is two types, and
  `instanceof` refuses one where it expects the other.
- Two copies of a class means two copies of its static state, which is why a `ClassLoader`
  is the boundary a container is built around.
- `getMethod` searches the superclass chain and `getDeclaredMethod` does not. *Declared*
  means written in this class file.
- The order of `getDeclaredMethods` is not specified by anything. Sort before you compare,
  or the test passes locally and fails after a recompile.
- `setAccessible(true)` reaches a private member, because `private` is a rule the compiler
  enforces rather than a boundary the runtime does.
- Strong encapsulation is a rule about packages, not about modifiers. `--add-opens` names a
  module and a package, and only the command line can grant it.
- `Method.invoke` wraps whatever the method threw in `InvocationTargetException`; the real
  failure is one `getCause()` away. A wrong receiver or argument is *not* wrapped, and is
  not a `ReflectiveOperationException` either.
- `Class.forName` throws a checked `ClassNotFoundException`, because a name might not
  resolve and the caller is expected to have a plan.
- A class whose initializer throws is broken for the life of the loader, and it reports the
  failure differently the second time. The useful trace was printed once.
- `Class.newInstance()` is deprecated because it propagates the constructor's own checked
  exceptions without wrapping them, so the three failure modes become indistinguishable.
- An interpreted frame and a compiled frame are different sizes, so how deep a stack goes
  is a measurement of the compiler. `-Xint` and `-Xcomp` are the two modes where that
  measurement is reproducible.
- With the JIT on, the same program reaches a different depth depending on what it has
  already done. That is what warming up a benchmark means, and it is why one number from
  one run is not a measurement.
- Tier 4's optimisations rest on assumptions, and a violated assumption throws the compiled
  code away. Fast in a benchmark and fast in production are different claims.

## Practice

- [ ] A class is initialized at most once per loader. Write a program that loads one class
  ten times -- five times without initialization and five times with -- and report how many
  times the initializer ran. Explain what the first five loads produced if not an
  initialized class.
- [ ] `getMethods` and `getDeclaredMethods` answer different questions. Write a program with
  a class that extends another and implements an interface, and report which members each
  method finds. Explain why every list must be sorted before it is compared.
- [ ] Reflection wraps the exception a method threw, and does not wrap a wrong receiver.
  Write a program that produces both, and say which handler catches each.
- [ ] An array is reflectively constructible. Write a program that builds an `int[]` with
  `Array.newInstance`, fills it, and reports the name of `int[]` and of `String[]`, and
  whether a `String[]` is also an `Object[]`.

## Solutions

:::solution Exercise 1

The initializer runs once, after the second group of loads and before the direct use. The
first five loads produced five `Class` objects -- the same `Class` object, five times --
for a class that had been read, verified and linked but not initialized. That is what makes
`Class.forName(name, false, loader)` useful: it lets you find out whether a class exists,
and what it is called, without running any of its code. The `false` is `initialize`.

The direct use at the end does not run the initializer a second time, because the second
group already did. The position of the output is the measurement: an initializer's print
appears once, and where it appears is the only evidence of which call triggered it.

@@sol1@@

:::

:::solution Exercise 2

`getDeclaredFields` returns one field and `getFields` returns two, because `getFields`
includes the public field inherited from `Base`. The same split appears in the methods:
`getDeclaredMethods` finds `name` and `own` and nothing else, while `getMethods` finds
`base` -- inherited and public -- and does not find `secret`, which is private and
therefore invisible from outside its own class whatever the search does.

`getMethods` also returns every public method of `Object`, which is why its count is
larger than the list of names you wrote. That is not noise; it is the same rule, applied to
the root of the hierarchy.

The sorting is required because the order of `getDeclaredMethods` is unspecified. A test
that compares the raw array against a literal list is asserting something the JVM never
promised, and it will pass until a recompile or a JDK upgrade changes the order -- at which
point it looks like a logic bug in your code rather than an assumption in your test.

@@sol2@@

:::

:::solution Exercise 3

The method that throws produces `InvocationTargetException`, and the real
`IllegalArgumentException` is its cause. That is the wrapped case: the call reached the
method, the method threw, and reflection caught it in order to preserve the distinction
between "the method failed" and "the call never happened".

The wrong receiver produces a bare `IllegalArgumentException` with no wrapper, because the
call never reached the method. Note that it is also not a `ReflectiveOperationException`,
so a handler that catches only that will let it escape -- and a `catch (Exception e)` around
a reflective call, which is what most code does, will report the reflection failure and the
method failure as if they were the same thing.

@@sol3@@

:::

:::solution Exercise 4

`Array.newInstance(int.class, 3)` returns an `int[]`, which is why the cast is checked at
run time: an `int[]` is not an `Object[]`, because its component type is primitive. The
array's class name is `[I`, which is the class file's notation -- `[` for an array, `I` for
`int` -- and the same string works in `Class.forName`, which is how a framework that only
has a type name in text can build the array.

A `String[]` is named `[Ljava.lang.String;`, with `L` for a reference type and a semicolon
to terminate it, and it *is* an `Object[]`, because its component type is a reference type.
That asymmetry is the reason a method that takes `Object[]` accepts a `String[]` and rejects
an `int[]`, and it is the same distinction that makes `List<int>` impossible while
`List<int[]>` is fine.

@@sol4@@

:::
"""

gen.write(TEMPLATE, BLOCKS)
