---
chapter: 11
part: 2
title: Scope, Hoisting and the Temporal Dead Zone
summary: Learn where a name is visible and when it becomes readable — the two scopes JavaScript really has, what `var` does that `let` does not, why a `let` is hoisted into a dead zone rather than left alone, and the loop bug all of it exists to explain.
minutes: 55
tags: [scope, hoisting, temporal-dead-zone, shadowing, let, var]
---

Two chapters from now a closure will capture a variable and the example will work. This chapter is
about *which* variable it captured, because that question is behind a surprising number of bugs: a
loop that prints `[3,3,3]` where you expected `[0,1,2]`, a guard that never fires, a name that resolves
to the wrong binding one line before it resolves to the right one.

Everything here is about **bindings** — the link between a name and a value — rather than about values.
A binding is created somewhere, it becomes readable at some point, it may or may not be reassignable,
and it stops existing at the end of some region. `var`, `let` and `const` differ in all four of those
respects, and this chapter measures each difference instead of describing it.

## Two scopes, and the one that leaks

<<BLOCK:scope>>

The first group is the whole of `var`'s reputation. Both names are visible inside the block. Outside
it, `leaked` still holds `"var"` while reading `kept` throws `ReferenceError: kept is not defined`.
There is no "was declared in a block" information attached to a `var`; it belongs to the nearest
function, and the braces were never a boundary.

The second group is the shape this appears in. `check(1)` returns `true`, and `positive` was declared
inside an `if` that has already finished — because `var` put the binding at the top of `check`, not
inside the branch. In a long function this is how a variable appears to have a value from nowhere.

The third and fourth groups are the loop. `let i` is recreated on each pass, so the copy made in the
last pass is `4` when `i` is `2`. `var k` is one binding for the whole loop: `seen` is `[0,1,2]` and
`k` is still readable afterwards with the value `3`. That `3` — the value that failed the test — is
exactly the value a closure would capture, which is the bug the fifth section is about.

The fifth group separates two things people conflate. `const` stops *reassignment*: `arr.push(3)`
works and gives `[1,2,3]`, while `arr = []` throws `TypeError: Assignment to constant variable.` A
`const` binding is not a frozen value, and chapter 9's `Object.freeze` is the tool for that.

The last two groups are the boundaries that surprise people. A `switch` body is **one** block, so two
`case`s cannot each declare their own `let v` — the chapter writes each in braces for exactly that
reason, and `pick(1) pick(2) pick(9)` returns `one two other`. A `catch` parameter is scoped to its own
block too: `err.message` is readable inside and `ReferenceError: err is not defined` outside.

## What hoisting actually does

<<BLOCK:hoist>>

"Hoisting" is a misleading name, and the first group shows why it survives anyway. `declared(2)` is
called above the `function` statement and returns `4`, because a function declaration is lifted whole —
binding and body together.

The second group is the difference that matters. `typeof v` before the line is `undefined`, and after
it `v` is `"assigned"`. The *declaration* moved to the top; the assignment did not. `v` exists and
holds `undefined` for the first part of the function. That is not "not hoisted" — it is hoisted
partially, which is worse, because the name is readable and wrong.

The third group is the same fact one level down. `typeof expressed` is `undefined` before the line, so
`expressed` is not a function yet — a `function` *expression* assigned to `var` hoists only the
variable. Calling it early would throw `TypeError`, not `ReferenceError`, which is a useful
distinction: the binding exists, the value is not callable.

The fourth group is `let`, and it is not "not hoisted" either. `blocked` exists from the top of the
scope, but reading it before its line throws `ReferenceError: Cannot access 'blocked' before
initialization` — a *different* error from `is not defined`, and the difference is the subject of the
next section.

The fifth group is the classic trap and the reason `typeof` is a bad guard. `typeof neverDeclared` is
`undefined` — the safe, never-throws answer everyone remembers. But `typeof blockedBefore` **throws**
`ReferenceError`, because a `let` in its dead zone is not an undeclared name, and `typeof` is not
allowed to read it. The two cases look identical in source and behave differently.

The last two groups round it out. A `class` declaration is in the dead zone like a `let` —
`new Widget()` before the line throws — where a `function` would have worked. And in strict mode a
function declared *inside* a block is block-scoped: `inner()` works inside the braces and throws
`ReferenceError: inner is not defined` outside, because this module opted out of the sloppy-mode
Annex B rule that would have leaked it.

## The temporal dead zone

<<BLOCK:tdz>>

The dead zone is the region from the start of a scope to the line where a `let` or `const` is
initialised. Inside it the binding exists and cannot be read. The first group shows the zone is
measured in **blocks and source order**, not in lines: `typeof inner` inside a helper function called
before `let inner = 1` throws `ReferenceError`, while `outer()` still returns `1`.

The second group is the trap that catches experienced people. `shadowed()` reads `total` and gets
`ReferenceError: Cannot access 'total' before initialization` — even though a module-level
`const total = 10` is alive and readable. The inner `let total = 20` shadows the outer binding for the
*whole* function body, so the read on the earlier line reaches the shadow, not the outer value. After
its line the same function sees `20`, and the module-level `total` is still `10`.

The third and fourth groups are about parameters, which have their own dead zone. In
`withDefault(a = b, b = 2)` the default for `a` is evaluated before `b` exists, so calling it with no
arguments throws `ReferenceError: Cannot access 'b' before initialization`, while `withDefault(1)`
gives `[1,2]`. Writing the list the other way round — `ok(a = 1, b = a + 1)` — works and returns
`[1,2]`, because `a` is already bound when `b`'s default is evaluated. Order in a parameter list is
execution order.

The last group confirms the zone is per block, so a nested block gets a fresh one: `flag` before the
inner `let` is a `ReferenceError`, the inner `flag` is `"inner"` after its line, and the outer binding
is untouched at `"outer"`.

## Shadowing

<<BLOCK:shadow>>

Shadowing is what the previous section kept bumping into. `readsOuter()` returns `"module"` because
nothing local is named `level`; `readsInner()` returns `"function"` because a `let level` shadows the
module binding for that function body; and the module-level `level` is still `"module"` afterwards.
The rule is lexical: the nearest enclosing declaration wins, decided by where the code is written.

The second group shows a parameter shadowing in the same way — `greet("Ada")` is `hello Ada` while the
module-level `who` is untouched. A parameter is a local declaration like any other.

The third and fourth groups are the useful part. A block shadows only inside the block, so `level` is
`"block"` inside the braces and `"module"` immediately after. And two *sibling* blocks that each
declare `shared` are two independent bindings: `block one` prints `first` and `block two` prints
`second`. Shadowing is not about the name; it is about nesting.

The fifth group is the connection to closures. `reader()` returns `"captured"` although `value` is
declared inside `makeReader` and `makeReader` has returned — the binding outlives the call. From
outside, `typeof value` is `undefined` (not in scope) while `typeof reader` is `function`. That is
chapter 12's subject, and this is where the name resolution that makes it possible is decided.

The last group is the redeclaration rule, which is stricter than shadowing. `var twice = 1; var twice
= 2;` is legal and gives `2`. A second `let` of the same name in the same scope is
`SyntaxError: Identifier 'twice' has already been declared` — a *parse* error, so the file never
loads. And mixing them, `let x` followed by `var x` in one scope, is the same error rather than a
shadow. Those two lines are comments in the program above for that reason.

## The loop-variable question

<<BLOCK:loops>>

This is the bug all of the above exists to explain. The first group builds three closures in a `for
(var i ...)` loop and calls them: `varFns()` is `[3,3,3]`. All three closures captured the *same*
binding, and by the time they ran it held the value that ended the loop. `i after loop` is `3`, which
is that value.

The second group changes one word. With `let j`, `letFns()` is `[0,1,2]` — three bindings, one per
iteration, each holding the value it had. And `j` is not visible after the loop at all: reading it
throws `ReferenceError`, because a `let` in a `for` header is scoped to the loop.

The third group proves the bindings are genuinely separate rather than snapshots. Each closure does
`++k`, and calling them twice gives `first pass [1,2,3]` then `second pass [2,3,4]`. Each closure has
its own counter, and it persists between calls. If `let` had merely copied a value the second pass
would repeat the first.

The fourth group is the modern default. `for (const item of [...])` and `for (const key in obj)` also
create a fresh binding per iteration, so `ofFns()` is `["a","b","c"]` and `inFns()` is `["a","b"]`.
Iterating with `const` is correct precisely because each iteration is a new binding — there is nothing
to reassign.

The last two groups are the workaround and its retirement. Before `let`, the fix was a wrapper call:
`((n) => () => n)(m)` runs a function per iteration, so each closure captures that call's parameter,
giving `wrapped() [0,1,2]`. The same loop written with `let n` gives `direct() [0,1,2]` and needs no
wrapper at all. The IIFE is still worth recognising — you will meet it in older code — but writing it
today is a sign the loop variable should have been `let`.

## A limit check that never fired

:::scenario The guard that compared against nothing

A function checks a number against a limit. The limit is spelled with the wrong case, and the
declaration that would have caught it is a `var` on the line below the check.

<<BLOCK:hoist_bug>>

`check(50)`, `check(1000)` and `check(1e9)` all return `ok`. A billion is not under a limit of a
hundred, and the function says it is. There is no error to find, because nothing threw.

The third group is the mechanism, and it is worth reading twice. `var limit` is hoisted to the top of
`check`, so the guard compares against `undefined` rather than against `LIMIT`. And `1000 > undefined`
is `false` — not because `1000` is small, but because `undefined` converts to `NaN` in a numeric
comparison and every comparison with `NaN` is false. `1000 > Number(undefined)` is `false` too, and
`NaN > 0` and `NaN > -1e9` are both `false`. The guard is not "off by one"; it is incapable of firing.

The author expected a `ReferenceError` on the misspelled name and got a wrong answer instead. That
trade — a crash replaced by a plausible value — is the single most expensive thing `var` does.

:::solution

The fix is to make the typo fail loudly, and `let` does that with no extra work.

<<BLOCK:hoist_fix>>

`checkLet(1000)` now throws `ReferenceError: Cannot access 'limit' before initialization`. The misspelled
name is still misspelled; the difference is that `let` puts it in a dead zone rather than giving it
the value `undefined`. The read is still wrong, and now it stops.

The second and third groups are the correct versions. `checkRight` compares against `LIMIT` and gives
`ok` for `50` and `too big` for `1000`. `checkOrdered` declares `const limit = LIMIT` above the guard
it feeds and behaves identically. Both are right; the second is the habit worth forming, because it
removes the question entirely — a declaration above its use has no dead zone to fall into and no
hoisted `undefined` to be compared with.

The last line is the general lesson. A linter's `no-undef` rule flags `limit` as an undeclared global
reference *without running anything*, which catches the original bug and the correct version's typo
alike. The runtime only catches the `let` version. Static analysis and the dead zone are different
tools with different reach, and the dead zone is the one that costs nothing to have.
:::

## A `let` in one case, in scope for all of them

:::pitfall The `switch` that could not see its own outer variable

<<BLOCK:switch_tdz>>

`pick(1)` throws `ReferenceError: Cannot access 'label' before initialization`, and `pick(2)` returns
`case 2 sees inner`. The module-level `label` is `"outer"` the whole time.

The reason is that the `switch` body is a single block, so the `let label` written under `case 2` is
hoisted to the top of that block — above `case 1`. When `case 1` runs, `label` is in its dead zone, so
the read throws instead of finding the outer binding. The declaration is *below* the code that trips
over it, which is why this is hard to see: nothing in `case 1` mentions `case 2`.

Braces per case is the fix, and it is worth using unconditionally rather than only when a diagnostic
demands it. With each `case` in its own block, `pickFixed(1)` returns `case 1 sees outer` and
`pickFixed(2)` returns `case 2 sees inner` — two scopes, no dead zone, and the outer binding reachable
again.

This is the general shape of every dead-zone bug: the error names a line you did not write, in a
branch you were not thinking about, and the fix is to shrink the scope until the two cannot see each
other.
:::

## What the checker adds

<<BLOCK:nominal>>

The same typo, in TypeScript, is refused before anything runs:
`Main.ts(6,11): error TS2552: Cannot find name 'limit'. Did you mean 'LIMIT'?` — and the message names
the actual declaration, with its location.

This is a *compile-time* check on a name that never exists at runtime. There is no `let` to put in a
dead zone and no value to compare against, because the program is rejected as a program. It is
strictly stronger than the `let` fix from the scenario: that one turned a wrong answer into a crash at
the moment the line ran, and this one turns it into an error before the line can run at all.

<<BLOCK:typed>>

The passing version shows how scope and the type checker interact, which is not obvious at first.
`levels` is `["debug","info","warn"] as const`, a readonly tuple of three literal types rather than
`string[]`, so `levels.map(describe)` type-checks and prints `debug: verbose | info: normal | warn:
attention` — the `switch` in `describe` is exhaustive, and the checker can tell.

The second group is the closure rule from the previous section, with a type on it. `reader` captures
`current`, so after `current = "warn"` the call reports `warn` — a closure keeps the *binding*, not a
copy of its value. The annotation `(): Level` constrains what the closure may return, not what it
captures.

The third group is `let` widening where `const` does not. `let widened = "debug"` has type `string`, so
`takes(widened)` is rejected and the call goes through the `isLevel` type predicate, printing
`widened needs a check: DEBUG`. `const kept = "debug"` keeps the literal type, so it is assignable
directly and `kept is assignable directly: DEBUG` needs no guard. The word `const` is doing two jobs
at once here — one at runtime, one in the checker.

The last groups close the loop with the first section. A block is its own scope for narrowing too, so
`inside the block: DEBUG` is checked inside `{ }` and nothing leaks out. And `noUnusedLocals` is the
checker's version of the linter rule: an unused local is a compile *error*, which is why the final
line of the program exists to read a variable the file would otherwise leave dead.

## Key takeaways

- **`var` is function-scoped; `let` and `const` are block-scoped.** Only `var` leaks out of an `if`,
  a `for` or a bare block, and a `catch` parameter is block-scoped like a `let`.
- **`const` prevents reassignment, not mutation.** `arr.push(3)` works; `arr = []` throws
  `TypeError: Assignment to constant variable.`
- **Hoisting is partial, and that is the problem.** A `var` binding is created and holds `undefined`
  until its assignment runs — a readable, wrong value rather than an error.
- **A `let`/`const` is hoisted into a dead zone, not left alone.** Reading it early throws
  `ReferenceError: Cannot access 'x' before initialization`, which is a *different* error from
  `x is not defined`.
- **`typeof` does not protect you from the dead zone.** It returns `undefined` for a name that was
  never declared and throws for a `let` in its zone. `class` declarations are in the zone too.
- **A shadowing declaration shadows for the whole enclosing scope**, not from its line onward — which
  is why reading the outer variable earlier in the same function can throw.
- **A `switch` body is one block**, so a `let` under one `case` is in the dead zone for every earlier
  `case`. Put braces around each `case`.
- **A `for (let ...)` loop creates one binding per iteration; `for (var ...)` creates one for the
  whole loop.** That is the entire difference between `[0,1,2]` and `[3,3,3]`.
- **The IIFE wrapper is the pre-`let` fix for the loop bug.** It works, and writing it today is a sign
  the loop variable should have been `let`.
- **A closure captures the binding, not the value.** A later reassignment is visible to it — which is
  why the loop bug is about bindings rather than about copying.
- **A static checker catches a misspelled name before the program runs.** The dead zone only catches
  it when the line executes, and `no-undef` catches it without executing anything.

## Practice

- [ ] Write one `var` and one `let` inside an `if` block, and read both after the block. Explain the
  two different failures you get.
- [ ] Predict the output of a `for (var i ...)` loop that pushes `() => i` three times, then change
  `var` to `let` and predict again. Run both.
- [ ] Write a function with an inner `let` that shadows a module-level `const`, and read the outer name
  *above* the inner declaration. Explain the error.
- [ ] Write `withDefault(a = b, b = 2)` and `ok(a = 1, b = a + 1)`. Call each with no arguments and
  explain why one throws.
- [ ] Write a `switch` whose first `case` reads a name declared with `let` in a later `case`, with an
  outer binding of the same name. Then fix it with braces.
- [ ] Reproduce the misspelled-limit bug with `var`, then with `let`, then in TypeScript. Compare the
  three ways the mistake surfaces.

## Solutions

:::solution Exercise 1
Two failures, and they are not the same failure.

<<BLOCK:sol1>>

Inside the function both names are reachable — `inside a function  string / undefined` is `typeof`
applied to each, so the `var` reports `string` and the block-scoped `let` reports `undefined`, because
the `typeof` runs outside the `if` block that declared it. Then
`outside the block  ReferenceError` is what reading that same `let` directly gives you.

The rest of the program is the same distinction in four more places. A bare block leaks the `var` —
`var escaped        var` — and not the `let`, which reports `ReferenceError` again. `const arr`
accepts `arr.push` and shows `[1,2]`, then refuses `arr = [3]` with
`TypeError: Assignment to constant variable.` And a loop leaves `var i` readable afterwards at
`3 iterations: 3`, while `let j` reports `undefined iterations: 3` — `undefined` because the program
asks with `typeof`, which is the one way to mention a `let` you are not sure exists.
:::

:::solution Exercise 2
What is lifted, and what is only declared.

<<BLOCK:sol2>>

`declared()` is called above its own line and returns `the whole function` — a function declaration is
hoisted with its body. The expression form is not: `typeof expressed before` is `undefined`, so calling
it early throws `TypeError`, and after its line `expressed() after` gives `the value`. The binding
existed the whole time; only the function did not.

The `let` group is the different error. `typeof later` throws
`ReferenceError: Cannot access 'later' before initialization`, and `later after its line` is `1`. Then
`new Widget()` before the class declaration throws the same kind of error, so a `class` behaves like a
`let` and not like a `function`.

The last two groups are the boundaries. In strict mode a function declared inside a block is
block-scoped — `inside the block` gives `block only`, and `outside the block` throws
`ReferenceError: inner is not defined`. And `typeof v before` is `undefined` for a `var`, which is the
whole difference in one line: a `var` is hoisted to `undefined`, and a `let` is hoisted to a dead zone.
:::

:::solution Exercise 3
The dead zone, in three shapes.

<<BLOCK:sol3>>

`typeof` is not a probe: `typeof a let in its zone` throws `ReferenceError: Cannot access 'notYet'
before initialization`, while `typeof an undeclared name` is the familiar `undefined`. The two
expressions differ only in whether a declaration exists somewhere ahead.

The second group reads a `let` before its own line — here from a helper, so the label is
`let x = x (via a helper)` — and it reports `ReferenceError`. The `var` spelling of the same thing is
`var x = x                 undefined`, which is the `var` behaviour from the previous section rather
than a different rule. The third group is parameter defaults: `ordered()` is `[1,2]` because `a` is
bound before `b` needs it, and `reversed()` throws because it is not.

The last two groups show the zone is per block and ends at the declaration. The nested block reads its
own `inner` as `block` and the outer one as `module`, and `after its line` gives `2 2` — the binding is
readable from its declaration onward, not from the end of the block.
:::

:::solution Exercise 4
One word changes the answer from wrong to right.

<<BLOCK:sol4>>

`varFns()` is `[3,3,3]` and `i afterwards` is `3`: three closures, one binding, and the value that
ended the loop. `letFns()` is `[0,1,2]` and `typeof j after` is `undefined` — not an error, because
`typeof` is safe for a name that is out of scope, and only unsafe inside a dead zone.

The workaround group is the pre-`let` idiom, still worth reading. `wrapped()` is `[0,1,2]` because the
IIFE creates a parameter per iteration, so each returned closure captures that call's own `n`.
`arrowed()` gets the same result with an arrow wrapper. And `ofFns()` is `["a","b","c"]` from
`for (const item of ...)`, which needs no wrapper because the binding is already fresh per iteration.

The last group is why the bug is rare now and still worth recognising: `first pass [1,2,3]` and
`second pass [2,3,4]` show the per-iteration bindings are independent *and* mutable, which is what a
closure over a loop counter is supposed to do.
:::

:::solution Exercise 5
Shadowing is about nesting, not about names.

<<BLOCK:sol5>>

`readsOuter()` returns `module` and `readsInner()` returns `function`, and the module-level `level` is
`module` throughout. A parameter shadows the same way: `greet('Ada')` is `hello Ada` while the module's
`who` is untouched.

A block shadows only inside the block — `inside the block block`, `outside it module` — and two
sibling blocks that declare the same name are two bindings, `block one first` and `block two second`.
That is the point: shadowing is decided by nesting, so a name is not something to be careful with, it
is something whose meaning depends on where you are standing.

The last two groups are the boundaries. `reader()` returns `captured` although `value` was declared
inside a function that has already returned, and from outside `typeof value here` is
`undefined (not in scope)` while `typeof reader` is `function`. Then the redeclaration rule: `var twice`
gives `2`, and the program can only *print* the second case, because `let twice = 1; let twice = 2;` is
a `SyntaxError` — a parse error, so the file would never load and no `try`/`catch` could see it.
:::
