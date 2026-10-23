---
chapter: 12
part: 2
title: Closures
summary: Learn what a closure actually captures — a binding rather than a value — why that makes private state possible and the loop bug from the last chapter inevitable, how partial application and memoisation are both just closures, and where the pattern quietly breaks.
minutes: 60
tags: [closures, private-state, partial-application, currying, memoisation]
---

A closure is a function together with the bindings it was written among. That is the whole definition,
and almost everything surprising about JavaScript follows from the second half of it. A function
remembers the *variable*, not the value the variable held when the function was created — which is why
a callback can read a later assignment, why a counter can keep a secret, and why the loop in the last
chapter printed `[3,3,3]`.

This chapter is about the pattern rather than the syntax, because the syntax is nothing: any function
declared inside another one is a closure, and you have been writing them since chapter 7. What is worth
the time is knowing what they are good for, and the three places they quietly go wrong.

## A function and the bindings it was written among

<<BLOCK:counter>>

`makeCounter` returns three arrow functions, and all three close over the same `count`. The first group
shows the isolation: `a` starts at `0` and `b` at `10`, and after two increments to `a` and one to `b`
the readings are `2` and `11`. Then `a and b share?` is `false` — not because the bindings differ in
kind, but because `a.get` and `b.get` are two different function objects, created by two different
calls to the factory.

The second group is the other half. `c.inc` is pulled out into two variables and both are called, and
`c.get()` is `102` rather than `101`. The two references are the *same* function object, and it closed
over one `count`. This is where closures differ from methods: a method belongs to an object and needs a
receiver, while a closure belongs to the bindings it was written among and needs nothing.

The third group is what makes the pattern useful. `Object.keys(a)` is `["inc","dec","get"]` — only the
three functions — `"count" in a` is `false`, and `a.count` is `undefined`. The number is not a property
and there is no path to it from outside. That is a genuine guarantee, unlike a leading underscore, and
it is the same property that chapter 10's `#private` fields provide with more syntax.

The fourth group is the lifetime. `makeAccumulator` returns a function over a local array, and calling
it twice gives `1` and `2` — the array survived the return. A second accumulator built from a second
call starts over at `1`, because each call creates a fresh binding.

The fifth and sixth groups show the two idioms the pattern produces. Three counters built in one
expression each increment independently, giving `[2,3,4]`, so a loop that builds closures produces
independent state. And the module pattern — `makeStore` with a private `state` and a private
`listeners` array — exposes four methods and no state at all: the listener fires with
`listener saw theme = dark`, `snapshot()` returns `{"theme":"dark"}`, and `typeof store.state` is
`undefined`.

## Capture the binding, not the value

<<BLOCK:binding>>

This is the section the last chapter earned. `say` is created while `greeting` is `"hello"`, and it
returns `"hello"`. Then `greeting` is reassigned to `"goodbye"` and `say()` returns `"goodbye"`. The
closure did not copy anything; it captured the *variable*, and the variable now holds something else.
Any code that can reach `greeting` can change what `say` returns.

The second group shows a parameter is a binding too. `tagger("> ")` returns a function over the
parameter `prefix`, and `t("x")` gives `> x`. There is no way to change `prefix` from outside, which is
the difference: a captured parameter is private by construction, while a captured outer `let` is
private only until someone reassigns it.

The third group is where this becomes a bug. `totaler(items)` closes over the caller's array, and
`total()` is `3`. The caller then does `items.push(3)`, and `total()` is `6` — the closure is reading
the same array the caller is still holding.

The fourth group is the fix, and it is one line. `totalerCopy` writes `const own = [...items]` inside
the factory, so the snapshot is taken when the closure is *created* rather than when it runs. After the
caller pushes `4`, `items is now [1,2,3,4]`, the shared version reports `total() shared 10`, and the
copy still reports `frozenTotal() copy 6`. The number `6` is the sum of `[1,2,3]` — the array as it
was, not as it is.

The fifth group repeats the lesson on an array of *rules*, which is the shape this appears in. A
validator built over the caller's `rules` array starts out agreeing with a copy: both say `true` for
`5` and the copy says `true` for `50`. Then the caller pushes a second rule, and the two diverge —
`valid(50)` is `false` because the shared array changed under it, and `validCopy(50)` is `true` because
the snapshot did not. A function that captures a collection it did not copy has handed control of its
behaviour to whoever else holds that collection.

The last group is the reminder that `const` is about the binding and not the value. `cfg` is a `const`,
`readDebug` reads `cfg.debug`, and after `cfg.debug = true` the closure reports `true`. `const` forbids
`cfg = ...`; it says nothing about `cfg.debug = ...`.

## A closure that remembers arguments

<<BLOCK:partial>>

Partial application is the closure pattern applied to a function's own arguments. `addTo10` is the
hand-written version — `(b, c) => add3(10, b, c)` — and `addTo10(1, 2)` is `13`. The `10` is baked in
by the source, which is fine but only works for one value.

The general version closes over whatever it was given: `partial(fn, ...bound)` returns a function that
calls `fn(...bound, ...rest)`. `addTo100(1, 2)` is `103`, and `partial(add3, 1)(2, 3)` is `6`. The
`bound` array is captured, and it is captured the way the previous section described — by reference,
which is safe here only because nothing else holds it.

The third group is currying, which is partial application one argument at a time. `curry` reads
`fn.length`, the declared arity, and keeps collecting until it has enough arguments: all three of
`curriedAdd3(1)(2)(3)`, `curriedAdd3(1, 2)(3)` and `curriedAdd3()(1)(2, 3)` give `6`. The function
`step` closes over `got`, an array of the arguments so far, so the partially-applied function is a
closure over a list.

The fourth group is the limitation, and it is worth knowing before you use `curry` on anything real.
`withRest.length` is `0` — a rest parameter contributes nothing to `fn.length` — so `curry(withRest)`
cannot tell how many arguments it needs and stops after the first call. `curry(withRest)(1)` returns
`1`, a number, not a function. Currying only works on functions whose arity is visible in the
declaration.

The fifth group is `bind`, which does partial application and fixes `this` at the same time.
`tag.bind(null, "[", "]")` produces `bracket`, and `bracket("x")` is `[x]`. The evidence is in the two
`length` readings: `tag.length` is `3` and `bracket.length` is `1`, because `bind` removes the bound
arguments from the reported arity. That is the same `fn.length` the currier reads, so the two tools
agree about what "enough arguments" means.

The last two groups are the payoff. `pipe` is a closure over a list of functions, and it returns a
closure over `x`; `pipe(inc, double)(3)` is `8` and `pipe(double, inc)(3)` is `7`, because order
matters. And a step can itself be a partially applied function: `scaleBy(10)` is a closure over `k`, so
`pipe(scaleBy(10), inc)(3)` is `31`. Composition and partial application are the same idea seen from
two ends.

## A closure as a cache

<<BLOCK:memo>>

Memoisation is a closure holding a `Map`. The first group is the whole mechanism: `square(4)` is `16`
and the underlying function has run once; the second `square(4)` is `16` and the counter is *still* `1`;
`square(5)` runs it a second time. The stats object reports `{"hits":1,"misses":2,"size":2}`, which is
the honest accounting — two distinct keys, one repeat.

The second group is the failure everyone meets. The cache key is whatever you pass, and `Map` compares
keys with SameValueZero, which for objects means *identity*. Two calls with `{ a: 1 }` build two
different objects, so the second is a miss: `stats {"hits":0,"misses":2,"size":2}`. Nothing is wrong
with the code; the key is wrong.

The third group is the fix. Keying on a canonical *string* — `JSON.stringify` with sorted keys —
collapses the two objects into one entry, and the second call is a hit:
`stats {"hits":1,"misses":1,"size":1}`. The cost is that the string is now the key, so it must be
stable and must not collide.

The fourth group is the half that bites in production. Five distinct keys leave `size 5`, and nothing
evicts anything — the comment on the next line says so. A memoised function is a cache, and a cache
without a bound and an eviction policy is a leak.

The last group is the identity question. `square === slowSquare` is `false` and `square.name` is
`"wrapped"`: memoising a function produces a *different* function, so anything comparing function
identity, or reading `name` for a log line, sees the wrapper rather than the original.

## A cache keyed on an object never hits and never frees

:::pitfall The cache that grows by one on every call

<<BLOCK:weakkey>>

The first group is the diagnosis. Five calls with five brand-new objects leave `size 5` and `5`
underlying calls — not one hit. The second group proves it is identity rather than the key type: the
*same* object passed twice leaves `size 1`, one entry and one hit.

The third group is why this is worse than a cache that does not work. A `Map` holds its keys
*strongly*, so every one of those five objects is now reachable from the cache and can never be
collected — and the caller has long since dropped its own reference. A memoised function keyed on
objects is a memory leak that also fails to memoise. `wm.size` is `undefined` and `wm.keys` is
`undefined`, which is the visible sign that a `WeakMap` is a different data structure: it has no size
and nothing to iterate, precisely because it does not own its keys.

The last group is the trade. A `WeakMap` refuses a primitive key outright —
`TypeError: Invalid value used as weak map key` — because a string or a number is not something the
garbage collector can track the liveness of. So the choice is forced: key on strings and use a `Map`
with a bound, or key on objects and use a `WeakMap` and give up the ability to see the size.
:::

## The initialiser that gave up after one failure

:::scenario The connection that was never retried

A `once` helper marks itself as done so that expensive work happens one time. It marks itself done
*before* it knows whether the work succeeded.

<<BLOCK:once_bug>>

`attempt 1` throws `Error: connection refused` — which is exactly the situation a retry exists for. Then
`attempt 2` and `attempt 3` both return `undefined`, and `attempts actually made` is `1`. The function
never ran again, and it did not report a failure either.

The third group is the proof that the flag is the only reason. A healthy call works: `probe()` returns
`"ran"` on the first call and `"ran"` again on the second, which is what `once` is supposed to do. The
mechanism is not broken; it is being used on a call that can fail.

The last group is the damage. `typeof value` is `undefined`, and a caller checking
`if (value === undefined)` reads that as "not ready yet" and waits — forever, because no retry will
ever come. A swallowed exception that leaves a plausible value behind is the most expensive kind of
bug, and this is the same trade the last chapter's `var` typo made.

:::solution

The fix is one line moved: commit the flag *after* the call has succeeded.

<<BLOCK:once_fix>>

Now `call 1` and `call 2` both throw — with the attempt number in the message, so the retry is visible —
and `call 3` returns `connected on attempt 3`. `attempts made` is `3`. The difference is that
`const value = fn(...args)` runs first, so a throw leaves `called` still `false` and the next call
tries again.

The second group is the other half of the contract. `call 4` and `call 5` both return
`connected on attempt 3` and `attempts made` is *still* `3`, so once the call has succeeded the result
is cached and the underlying function is never entered again. Retry until success, then never again —
that is what a one-time initialiser should mean.

The last group closes the hole the `undefined` in the scenario came from. A function that legitimately
returns `undefined` — `sideEffect` increments `ran` and returns nothing — still runs exactly once:
`first undefined ran: 1` and `second undefined ran: 1`. The flag is what marks the call as done, and
the returned value is never consulted. Any implementation that tests the *result* instead of the flag
will re-run a function that returns `undefined`, `0` or `""` every single time.
:::

## What the checker knows about closures

<<BLOCK:nominal>>

The checker knows the type of every variable a closure touches, and it enforces that inside the closure
body: `Main.ts(6,5): error TS2322: Type 'string' is not assignable to type 'number'.` The `let count =
0` makes `count` a `number`, and the closure's `count = msg` is rejected where it is written.

This is a stronger guarantee than the closure itself provides. At runtime the assignment succeeds and
the function logs `hello`, which is what the program would print if you ignored the error — so the
closure's private state can hold a value of a type the author never intended, and nothing stops it. The
annotation is what turns "the closure remembers a variable" into "the closure remembers a variable of
a stated type".

<<BLOCK:typed>>

The passing version shows three things TypeScript adds to the pattern. `makeCounter` returns an
`interface Counter` with an `inc()` method and a `readonly value` getter, so `c.value` is `11` and
assigning to it would be refused. A `get value()` in an object literal is an accessor, exactly as in
chapter 10, and `readonly` is a compile-time promise about it.

The second group is the generic memoise, and it is the reason generics earn their place here.
`memoize<K, V>` keeps a `Map<K, V>`, so the returned function has the same signature as the one it
wraps: `square(4)` twice gives `16 16` with `calls: 1`, and the type of the result is `number` rather
than `unknown`. Without the type parameters a cache is exactly where a type checker gives up, because
the map holds values of every type at once.

The last two groups are `readonly` and generics working together. `summer(values: readonly number[])`
returns a closure that sums the array, and `readonly` is enforced *inside the closure body* — the
closure cannot `push` to what it captured. And `firstOf<T>` returns `() => T | undefined`, so
`firstOf(["a","b"])` is typed as a function returning `string | undefined`, and the output
`firstOf a string` shows the type parameter survived into the returned closure. A closure that loses
its type parameter is a closure whose result you cannot use.

## Key takeaways

- **A closure is a function plus the bindings it was written among.** Any function declared inside
  another one is a closure; there is no special syntax.
- **A closure captures the binding, not the value.** A later reassignment is visible to it, which is
  the whole reason the last chapter's `for (var i ...)` loop printed `[3,3,3]`.
- **Captured state is private because it is not a property.** `Object.keys` does not show it,
  `"count" in obj` is `false`, and there is no other route in.
- **The binding outlives the call that created it**, and each call to a factory creates a fresh one —
  so two counters do not share state.
- **An object captured by reference can still be changed by the caller.** Copy it inside the factory —
  `const own = [...items]` — if the closure's behaviour must not depend on what the caller does next.
- **Partial application and currying are closures over arguments.** `bind` does the same and also
  fixes `this`, and it removes the bound arguments from `fn.length`.
- **Currying needs a visible arity.** A rest parameter reports `fn.length` of `0`, so a currier cannot
  tell when it has enough arguments.
- **Memoisation is a closure holding a cache**, so every memoisation problem is a cache problem: the
  key, the bound, and the eviction policy.
- **An object used as a cache key misses every time and is never freed.** `Map` holds keys strongly;
  key on a canonical string, or use a `WeakMap` and give up the ability to see the size.
- **A one-time initialiser must commit its flag *after* the call succeeds.** Setting it first turns a
  recoverable failure into a permanent silent `undefined`.
- **Test the flag, not the result.** A function that legitimately returns `undefined` would otherwise
  run on every call.
- **A memoised or wrapped function is a different function.** `wrapped === original` is `false` and
  `wrapped.name` is `"wrapped"`, which matters for identity checks and log lines.

## Practice

- [ ] Write a `makeCounter` factory and prove from outside that its number is not a property. Then
  build two counters and show they do not share state.
- [ ] Write a closure over a `let` and reassign that variable afterwards. Then write the same thing
  with an IIFE and show the value is frozen.
- [ ] Write a closure over an array, mutate the array from outside, and then fix it with a copy taken
  inside the factory.
- [ ] Write `partial` and `curry` yourself. Show which of them works on a function with a rest
  parameter, and explain why.
- [ ] Write a memoised function, print its hit/miss/size stats, then call it with two structurally
  equal objects and explain the miss.
- [ ] Write a `once` that commits its flag too early, reproduce the silent `undefined`, and fix it by
  moving one line.

## Solutions

:::solution Exercise 1
A closure, and the proof that its state is unreachable.

<<BLOCK:sol1>>

`add10` is `outer(10)`, and `add10(5)` is `15` while `add10(1)` is `11` — `x` is still `10` after
`outer` returned. That is the smallest possible closure: one parameter, captured.

The wallet group shows two factories make two bindings. `w1` opens at `100` and takes a `50` deposit,
so `w1 balance 150`; `w2` opens at `0` and is `0`, untouched. The privacy group is the claim from the
chapter made concrete: `Object.keys(w1)` is `["deposit","balance"]`, `'amount' in w1` is `false`, and
`w1.amount` is `undefined`. Note the private binding is named `amount` rather than `balance`, so the
test is not accidentally measuring the *method* of that name.

The last two groups are sharing and lifetime. `pair.inc()` twice leaves `after 2 incs 2`, and then a
*detached* reference — `const detachedInc = pair.inc` — still works, giving `after detached 3`,
because an arrow closure needs no receiver. Finally `tick()` returns `1 2 3` across three calls while a
fresh `counterFrom(100)()` returns `101`: the binding persists between calls, and a second call to the
factory gets its own.
:::

:::solution Exercise 2
What is captured, and when a copy is required.

<<BLOCK:sol2>>

`readMode()` is `light` and then, after `mode = "dark"`, it is `dark`. The closure is reading the
variable. The `snapshot` beside it uses an IIFE to take a copy of the value at creation time, so it
still says `light` while `variable now` is `dark`. Those two lines are the whole chapter's distinction
in eight words each.

The middle groups are the reference case. `sum()` over `[1,2]` is `3`; then the caller pushes and the
two versions diverge — `shared2 6` against `copied 3` — because only one of them copied. The point is
not that sharing is wrong, it is that it must be a decision: a closure that reads a collection the
caller still owns will change behaviour when the caller changes the collection.

The last group is the `const` reminder. `isDebug()` reports `true` after `cfg.debug = true`, because
`const` constrains the binding and not the object the binding points at. Chapter 9 made the same
distinction about `Object.freeze`, and chapter 10 made it about a `const` array.
:::

:::solution Exercise 3
Partial application, currying, and the arity limit.

<<BLOCK:sol3>>

`triple(7)` is `21` from a hand-written partial, and `timesTen(4)` is `40` from the general one. The
general `partial` is a closure over `bound`, an array of the arguments it was given.

The curry group is the same idea one argument at a time. `curriedMul(3)(7)` is `21`, and `arity it saw`
is `2` — read from `mul.length`, which is why `curry` knows when to stop. The next group is where that
stops working: `sumAll.length` is `0` because a rest parameter contributes nothing to the declared
arity, so `curry(sumAll)(1, 2)` returns `3` — a number, because the currier believed it had enough
after the first call. `fn.length` is a property of the declaration, not of the function's intent.

The bind group is the same partial application with `this` handled too. `hi("Ada")` is `hi, Ada`,
`greet.length` is `2`, and `hi.length` is `1` — `bind` removes the bound arguments from the reported
arity. The last group composes two of these into a pipeline: `pipe(inc, double)(3)` is `8` while
`pipe(double, inc)(3)` is `7`, so a pipeline's order is part of its meaning.
:::

:::solution Exercise 4
A cache, its stats, and the two ways the key goes wrong.

<<BLOCK:sol4>>

`fastLen("ab")` runs the underlying function once and reports `calls: 1`; the second call is still
`calls: 1`. A third distinct key raises it to `2`, and the stats read
`{"hits":1,"misses":2,"size":2}` — the same shape as the chapter's example, on a different function.

The object-key group is the failure. `byObj({a:1})` twice leaves `{"hits":0,"misses":2,"size":2}`:
`Map` compares objects by identity, and two literals are two objects. Canonicalising first fixes it —
`byKey(canon)` twice gives `{"hits":1,"misses":1,"size":1}` — because the key is now the string
`{"a":1}` rather than the object.

The last two groups are the parts that matter in production. A hundred distinct keys leave the cache at
`size 100` and nothing evicts anything, which is why a real memoisation needs a bound and a policy. And
`fastLen === slowLen` is `false` while `fastLen.name` is `"wrapped"`: the memoised function is a
different function object, so identity comparisons and log lines see the wrapper.
:::

:::solution Exercise 5
The flag, and where it has to go.

<<BLOCK:sol5>>

The broken version reproduces the scenario exactly: `call 1` throws `Error: refused (attempt 1)`, then
`call 2` and `call 3` return `undefined`, and `attempts made` is `1`. The wrapper had already committed
before the throw, so the retries were never attempted.

The fixed version moves one line. `call 1` and `call 2` both throw — with the attempt number in the
message, so the retry is visible in the transcript — and `call 3` returns
`connected on attempt 3`. `call 4` returns the cached result and `attempts made` is still `3`.

The last group is the part that is easy to get wrong even after fixing the ordering. A function that
legitimately returns `undefined` still runs once: `first undefined ran: 1` and
`second undefined ran: 1`. The flag, not the result, is what marks the call as done — so a
`if (!result)` implementation would re-run this function on every call, which is the same class of bug
as the one the scenario described, arrived at from the other direction.
:::
