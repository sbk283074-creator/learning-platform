---
chapter: 7
part: 1
title: Functions
summary: Learn the three spellings and the one that is hoisted, how defaults and rest parameters actually bind, the four rules that decide `this`, why an arrow function is not a short function, and what a detached method costs.
minutes: 60
tags: [functions, this, arrow-functions, bind, parameters, purity]
---

A function is the unit everything else in this book is built from, and JavaScript gives you three
spellings for it that are not interchangeable. They differ in when they are created, what `this`
means inside them, and whether they can be used as a constructor. This chapter is about those
differences, and about the one mistake that produces more confusing bugs than any other in the
language: handing a method to something that calls it without its receiver.

## Three spellings, and the one that is hoisted

<<BLOCK:forms>>

The first two groups are about *when* the name is usable. A function declaration is hoisted with its
body attached, so `declared(2)` works on a line above the `function` keyword. A function expression
assigned to `var` is hoisted without its value, so the same call one line early reaches `undefined` and
throws `TypeError: expressed is not a function`. The assignment happens where you wrote it, not at the
top.

The third group is the reason the three spellings look more different than they are. `a`, `b` and `c`
are the same function written three ways, and they agree on everything observable: all three return
`2`, all three report `typeof` as `function`, and all three have a `length` of `1`. The differences
are not in what they compute. They are in `this`, in `arguments`, in whether they can be constructed,
and in whether their name is bound inside their own body.

## Parameters

<<BLOCK:params>>

Defaults are evaluated at call time, left to right, and a later default may refer to an earlier
parameter — which is why `withDefaults(3)` gives `[3,6,0]`: `b` defaults to `a * 2`, and `c` to `0`.
The second and third lines are the ones to remember. Passing `undefined` explicitly triggers the
default, so `withDefaults(3, undefined, 7)` gives `[3,6,7]` — and passing `null` does not, so
`withDefaults(3, null, 7)` gives `[3,null,7]`. A default is a test for `undefined`, not for "missing"
and not for "falsy".

That distinction is the second group, and it is the same rule chapter 6 gave for `??`. `f(null)` is
`null`, `f(0)` is `0`, `f("")` is the empty string and `f(NaN)` is `NaN`. Only `undefined` triggers
the default. So a default is a poor choice for "supply a fallback when the caller passes nothing
useful" — for that you want `??` inside the body, and the difference is exactly the `null` row.

Rest parameters are the third group, and they are a real array: `sum.length` is `0` because a rest
parameter is not counted in the arity, `Array.isArray` on the collected values is `true`, and the
`.reduce` call works directly. Compare `arguments`, which is *array-like*: `typeof` is `object`,
`Array.isArray` is `false`, and there is no `.map` — so the old idiom had to convert with
`Array.from(arguments)` before it could use array methods. Rest parameters exist so that you never
need `arguments` again, and they have the further advantage of working in arrow functions.

The last pair is a reminder that a destructured parameter is a *pattern*, not a list. `distance` takes
one object with `x` and `y`, and its second parameter has a whole-object default, so
`distance({x: 3, y: 4})` computes the distance from the origin and returns `5`. Reading the call site
alone will not tell you that; the signature is doing real work.

## Arrow functions are not short functions

An arrow function is a function with *no* `this`, *no* `arguments` and *no* constructor.

<<BLOCK:arrows>>

`obj.arrow()` returns `no this of its own` rather than `obj`. The arrow did not lose its receiver —
it never had one. It closed over the `this` of the scope where it was *written*, which here is the
module, where there is no receiver at all.

The second group shows that this is a feature. `holder.make()` returns an object whose `viaArrow` is
an arrow written inside `make`, so it captures `make`'s `this` — which is `holder`. Calling
`m.viaArrow()` gives `holder`, not `m` and not `undefined`. That is the whole reason arrows exist:
they let a callback see the enclosing `this` without a `const self = this` line or a `.bind()`.

The last two groups are the costs. An arrow inherits `arguments` from its enclosing function rather
than having its own, so `outer(1, 2, 3)` reports `object` — the outer function's `arguments`. And an
arrow has no `prototype` property, so `new arrow()` throws `TypeError: arrow is not a constructor`.
Use an arrow for callbacks; use a `function` or a method when you need `this`, `arguments` or a
constructor.

## The four rules for `this`

`this` is not "the current object". It is decided at *call* time by how the function was reached, in
a fixed order of precedence.

<<BLOCK:thisrules>>

The rules, in the order the language tries them:

1. **Called as a method** — `counter.bump()` — `this` is the object before the dot. Two calls give
   `1` then `2`, and `counter.n` confirms the object was really mutated.
2. **Called bare** — `const loose = counter.bump; loose()` — there is no object before a dot, so in
   strict mode `this` is `undefined` and the body throws. In sloppy mode it would be the global
   object instead, which is worse: the write would succeed and land somewhere you never look.
3. **`call` and `apply`** — `this` is whatever you pass as the first argument, so
   `bump.call({n: 10})` returns `11`.
4. **`bind`** — returns a *new* function with `this` fixed permanently. `bound()` gives `101`, `102`,
   `103`, and `bound.call({n: 0})` is ignored: `bind` wins over `call`.

And one that is not on the list, because it is not a way of *calling* a function: **`new`**. A
constructor call creates a fresh object and makes `this` that object, whatever `call` or `bind` might
have said. The last two lines are the trap that makes `new` worth mentioning — calling a constructor
without `new` leaves `this` undefined in strict mode, so `Point(5, 6)` throws rather than quietly
writing to the global object.

## `bind`, and what it cannot do

<<BLOCK:bind>>

`bind` fixes `this` and then fixes arguments *from the left*, in order. `plain` has only `this` bound,
so it behaves like `tag`. `log` has two arguments bound, so `log(1, 2, 3)` is `tag("[app] ", " ", 1, 2, 3)`
and gives `[app] 1 2 3`.

The third group is the limitation: you cannot leave a hole. `glued` has `prefix` fixed to `P`, and the
next argument it receives is taken as `glue`, so `glued("-", "x", "y")` gives `Px-y` — the `-` was
consumed as the glue, not as a part. If you need a placeholder in the middle, you write the wrapper
yourself, and `partial` is that wrapper: it closes over the leading arguments and spreads the rest
after them. `dashed(1, 2)` gives `[log] 1 | 2`, and `dashed()` gives `[log] ` — the glued parts are
empty, which is the correct answer rather than a crash.

Two details from the last group. A bound function's `length` is the original arity minus the number of
bound arguments, so `tag.length` is `2` and `log.length` is `0` — which means a bound function looks
like a zero-argument function to anything that inspects arity, including the `curry` in this chapter's
solutions. And `log.name` is the string `bound tag`, which is a helpful thing to see in a stack trace.

## Pure functions, and the side effects that hide

<<BLOCK:pure>>

`next()` gives `1`, `2`, `3` for three identical calls, because it reads and writes a variable outside
itself. The pure version takes the state as an argument and returns a new object: `s2` is
`{"calls":2}`, `s0` is still `{"calls":0}`, and the caller can see the whole history by holding on to
the old values. The difference is not style. It is that the pure version can be tested by comparing
return values, and the impure one can only be tested by observing its effects.

The third group is the side effect that hides in plain sight. `addBad` pushes onto its argument and
returns the new length, so `base` becomes `[1,2,3]` — the caller's array changed, and nothing in the
signature said it would. `addGood` returns `[...list, x].length` and leaves `base2` as `[1,2]`. Both
return `3`. A function that mutates its arguments is the most common impurity in real code precisely
because it looks like a normal function.

The last group is chapter 9's lesson arriving early: `Object.freeze` is shallow. The top-level write
to `cfg.retries` throws, but `cfg.nested.depth = 99` succeeds and `Object.isFrozen(cfg.nested)` is
`false`. A frozen object is not a frozen graph, and a "pure" function that takes a frozen config can
still mutate it two levels down.

## Functions as values

<<BLOCK:higher>>

Named steps beat one long chain of inline arrows, and the reason is the transcript: `nums.filter(isEven).map(double).reduce(add, 0)` gives `24`, and a reader can check each step against its name
instead of parsing three nested arrow bodies.

A comparator is just a function you supply, and the first two sort rows are worth comparing: the
default sort and the numeric sort produce the *same* string here, `1 1 2 3 4 5 6 9`, because these
values happen to sort the same way as text. That is a coincidence, and it is exactly the coincidence
that hides the `sort` bug until the first array contains a 10. Chapter 8 takes that apart.

The remaining groups are the three ways a function becomes data. A function can *return* a function —
`multiplier(3)` gives `triple`, and `triple(7)` is `21`. A function can be *stored* — `calc` looks up
an operator in an object and calls it, with `Object.hasOwn` guarding the lookup, so `calc(7, "/", 3)`
reports `unknown operator` rather than calling something inherited. And functions can be *composed*:
`compose(inc, double)(5)` gives `11`, which is `double(5) + 1` — `reduceRight` applies the rightmost
function first, and `double(inc(5))` gives `12`, the other order. Getting the direction wrong is a
one-line bug with a two-line explanation.

## The registry whose method stopped working

:::scenario A method that worked until it was passed somewhere

A plugin registry keeps its plugins in a `Map` on `this`, chains its `register` call with `return this`,
and exposes three methods that all read `this.plugins`. Every one of them works when called on the
object.

<<BLOCK:registry>>

The first group is fine: `names()` reports `upper, length`, and `runAll("hello")` reports both plugins.
The second group is the bug. `const runAll = registry.runAll` copies the function out of the object,
and a function copied out of an object has no object before the dot when it is called — so `this` is
`undefined` in strict mode and the body throws on `this.plugins`. Nothing about the method changed.
The *call* changed, and `this` is decided by the call.

:::solution

The fix is not to sprinkle `.bind()` at every call site. It is to notice that the registry never
needed `this` in the first place — the state can live in a closure, where no call can separate it from
the functions that use it.

<<BLOCK:registry_fix>>

Same calls, same results: `names()` is still `upper, length` and `runAll("hello")` still reports both
plugins. The difference is the second group. `runAll` and `names` are detached and called bare, and
both work, because there is no `this` to lose — the `plugins` map is a binding in the enclosing
scope, not a property of the receiver.

The last group is the bonus that comes free. `Object.keys(registry)` reports only the three methods,
and `typeof registry.plugins` is `undefined`: the state is genuinely private, where the `this` version
exposed it as a property that any caller could reassign. Choosing a closure over `this` is not just
avoiding a bug; it is choosing the smaller interface.
:::

:::pitfall The callback that lost its receiver

The registry's bug is easiest to meet in a shape that looks completely innocent: a method handed to
`forEach`.

<<BLOCK:detached>>

`t.add(5)` works and `t.total` is `5`. Then `[1, 2, 3].forEach(t.add)` throws
`TypeError: Cannot read properties of undefined (reading 'total')`. The array method calls its
callback with no receiver, so `this` is `undefined` — and the same thing happens with `setTimeout`,
`addEventListener`, `Promise.then` and any other API that takes a function rather than an object.

Three fixes, in the order to reach for them. An **arrow wrapper**, `(n) => t.add(n)`, is the most
readable and makes the receiver explicit at the call site. **`bind` once**, `const bound = t.add.bind(t)`,
is right when the same bound function is reused in many places. A **class field that is an arrow**,
`add = (n) => { ... }`, makes the method immune by construction — at the cost of one function object
per instance instead of one on the prototype, which matters if you create thousands of them.

The last two lines are the detail that turns a working fix into a bug. `forEach` calls its callback
with **three** arguments: the element, the index, and the array. `add` ignores the extra two, so it is
harmless here — but `["1", "2", "3"].forEach(parseInt)` is a famous failure for exactly this reason,
because `parseInt` reads its second argument as the radix. When a method's signature has optional
parameters, passing it directly to an array method is a bug waiting for the right input.
:::

## What the checker knows about arity

TypeScript counts arguments, and a mismatch is an error rather than a silent `undefined`.

<<BLOCK:typed_overload>>

`area` is declared with two required parameters and called with one. The checker reports `TS2554`,
"Expected 2 arguments, but got 1", and helpfully quotes the declaration's own annotation: "An argument
for `height` was not provided". At runtime the same call returns `NaN` — `3 * undefined` — and
`console.log` prints it without complaint. This is the single most valuable thing the checker does for
function code: it turns a missing argument from a wrong number into a compile error.

The other half is what it cannot check, and this chapter has already shown two examples. It cannot
tell you that a callback will be invoked with `undefined` as its receiver — `[1,2,3].forEach(t.add)`
type-checks, because the parameter types are compatible and the receiver is not part of the function
type. And it cannot tell you that a function mutates its argument: `addBad(list, x)` has the same
signature as `addGood(list, x)`.

<<BLOCK:typed_run>>

The typed version passes, and the output is the check that the annotations are honest. `label` takes a
required `string` and an optional object whose properties are themselves optional, so all four call
shapes are legal and each one exercises a different branch: `ada`, `ADA`, `ada.....` and `ADA.....`.
The last two lines are the rest parameter typed as `number[]` — `sum(1, 2, 3)` gives `6`, and `sum()`
gives `0` rather than throwing. Every line here is a fact the checker verified before the program ran.

## Key takeaways

- **A function declaration is hoisted whole; an expression assigned to `var` is hoisted without its
  value.** Calling the latter early gives `TypeError: ... is not a function`.
- **A default parameter fires only on `undefined`.** `null`, `0`, `""` and `NaN` all come through
  unchanged, so use `??` in the body when you want a fallback for those.
- **A rest parameter is a real array and is not counted in `length`.** `arguments` is array-like only —
  no `.map`, no `.reduce`, and `Array.isArray` is `false`.
- **An arrow function has no `this`, no `arguments` and no `prototype`.** It closes over the enclosing
  `this`, and `new` on one throws.
- **`this` is decided by the call, in this order:** method call, then bare call (`undefined` in strict
  mode), then `call`/`apply`, then `bind` — and `new` overrides everything.
- **`bind` fixes arguments from the left and cannot leave a hole.** A bound function's `length` shrinks
  by the number of bound arguments, which breaks anything that infers arity from `length`.
- **A method handed to a callback loses its receiver.** `[1,2,3].forEach(t.add)` throws; wrap it,
  bind it, or make it an arrow field.
- **`Object.freeze` is shallow.** A frozen config still has mutable nested objects, so a function that
  takes one can still mutate it.
- **TypeScript counts arguments** (`TS2554` on a missing one) and cannot see receiver loss or argument
  mutation at all.

## Practice

- [ ] Predict what each of these prints, then check: a hoisted function declaration called above its
  line; a `var`-bound function expression called before its assignment; a `let`-bound name read before
  its declaration. Say which of the three throws.
- [ ] Write `withDefault(x = "dflt")` and two alternatives — `x || "dflt"` and `x ?? "dflt"`. Tabulate
  all three for `undefined`, `null`, `""`, `0` and `false`, and say which one to use for a fallback
  that should also catch `null`.
- [ ] Write the same counter object twice: once storing `count` on `this`, once storing it in a closure.
  Detach `inc` from each and call it bare. Report which one still works and why.
- [ ] Write `curry(fn)` that takes arguments one at a time. Then use it on a function with a rest
  parameter and explain what goes wrong.
- [ ] Take a function that reads the clock and appends to a module-level log, and rewrite it so the
  clock and the log are both arguments. Show that the pure version can be tested with a fixed clock.
- [ ] Rewrite the scenario's registry so the state lives in a closure, then detach all three methods
  and call them bare. Confirm that none of them throws, and that the state is no longer a property.

## Solutions

:::solution Exercise 1
Two of the three fail, in different ways.

<<BLOCK:sol1>>

`declared()` works, because a function declaration is hoisted with its body. `typeof expressed` is
`undefined` and `expressed()` throws `TypeError`, because the `var` binding was hoisted but the
assignment was not. And `typeof later` throws `ReferenceError: Cannot access 'later' before
initialization` — the dead zone, which is chapter 11's subject. Note that `typeof` is not a safe way
to probe a `let`: it throws, where `typeof` on a genuinely undeclared name returns `"undefined"`.
:::

:::solution Exercise 2
Three ways to write a fallback, and they do not agree.

<<BLOCK:sol2>>

The `= dflt` column fires only on `undefined`, so `null` comes through. `||` fires on every falsy
value, so it replaces `""`, `0` and `false` — which is wrong whenever those are legitimate. `??` fires
on `null` and `undefined` only, which is the column you usually want.

The practical rule: a default parameter is for "the caller omitted this", and `??` is for "the caller
may have passed nothing meaningful". If you need a fallback to also catch `null`, a parameter default
cannot express it and `??` in the body can.
:::

:::solution Exercise 3
The closure version survives, because it never had a receiver to lose.

<<BLOCK:sol3>>

`broken.inc()` gives `1` and mutates `broken.count` as intended. `detachedBroken()` throws, because
`this` is `undefined` — the `TypeError` is caught and only the constructor name is printed. `fixed.inc()`
also gives `1`, but `detachedFixed()` gives `2`, because the closure version keeps its `count` in a
binding rather than on the receiver, so the call has nothing to lose.

`fixed.value` is `2` as well, which is the second thing the closure buys: `count` is reachable only
through the getter, so no caller can set it to a nonsense value. That is the same trade the scenario's
solution makes, at the scale of one object.
:::

:::solution Exercise 4
Currying works until the function stops reporting its arity.

<<BLOCK:sol4>>

`add3(1)(2)(3)` gives `6`, `add3(10)(20)(30)` gives `60`, and `tag("> ")(", ")([1,2])` gives `> 1, 2` —
one argument at a time, in order.

The last three lines are the failure. A rest parameter is not counted in `fn.length`, so the
`restSum` function reports an arity of `0`, and `curry` concludes it has everything it needs after the
first call. `restSum(1, 2, 3)` therefore returns `1` — the first argument, with the other two
discarded — and `typeof` confirms it returned a number rather than a function waiting for more. This
is the same `length` fact as `bind`'s shrinking arity: anything that infers "how many arguments does
this need" from `length` is wrong the moment a rest parameter, a default, or a `bind` is involved.
:::

:::solution Exercise 5
The impure version is not testable; the pure one is.

<<BLOCK:sol5>>

`stampImpure` reads the clock and appends to a module-level array, so `log` is
`00:00:00 started | 00:00:00 stopped` and there is no way to ask it "what would you produce at five
seconds past?" without waiting. The two `00:00:00` values are identical because both calls read the
same stubbed epoch — a real clock would have made the test's expected value unwritable.

`stampPure` takes the clock and the sink as arguments, so `stampPure(fixedClock, sink, "started")`
returns the string *and* writes to the caller's array, and the third group can hand it a different
clock: `seen` is `00:00:05 half past`, while `lines` — the other sink — is untouched at `1` line. Two
different clocks, two different sinks, one function, no shared state. That is the whole argument for
purity in three lines of output.
:::
