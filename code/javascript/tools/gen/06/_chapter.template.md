---
chapter: 6
part: 1
title: Control Flow
summary: Learn what an if actually tests, why && and || return operands rather than booleans, how switch really falls through, which loop to reach for, and the dispatch table that inherited a key it never defined.
minutes: 55
tags: [control-flow, switch, loops, short-circuit, dispatch]
---

Chapter 5 ended with a comparison. This chapter is about what you *do* with one. Every branch in
JavaScript is a truthiness question, every loop is a condition plus a body, and the interesting
failures are almost never about the condition being hard — they are about the condition testing
something slightly different from what the author had in mind.

## `if`, and the order of the clauses

An `if` chain is read top to bottom and stops at the first true condition. That sounds too obvious to
mention until you move a clause.

<<BLOCK:branch>>

The left column is the same function with one clause moved above another, and the difference is a
single row: `0` reports `zero` on the left and `small` on the right. Both orderings are *correct* —
`0` is not negative, and `0` is less than ten — so no test catches the change. The order is the
specification, and it is not written down anywhere except in the source.

The second half of the block is the shape that removes the question. A guard clause returns early for
the cases that are already decided, so the remaining body is the case you actually care about. Three
lines of output, one branch each, no nesting — and no clause that can be reordered without you
noticing, because there is only ever one clause left.

## `&&` and `||` return an operand, not a boolean

This is the single most useful fact in the chapter, and the one most often half-remembered.

<<BLOCK:shortcircuit>>

`||` returns its **first truthy operand**, or the last operand if there is none. So `0 || "fallback"`
is the string `"fallback"`, `"set" || "fallback"` is `"set"`, and — the row that surprises people —
`"" || "fallback"` is the string `"fallback"` rather than the empty string. `&&` is the mirror: it
returns its **first falsy operand**, or the last operand if there is none, so `"a" && "b"` is `"b"`
and `0 && 1` is `0`.

Neither operator converts its result to a boolean. That is why `const name = input || "anonymous"`
works as a default, and why it is wrong when `0`, `""` or `false` are legitimate values — the default
silently replaces them.

`??` exists for exactly that case. It returns the right-hand side only when the left is `null` or
`undefined`, so `0 ?? "fallback"` is `0` and `false ?? true` is `false`, while `null ?? "fallback"`
is the fallback. If a value is allowed to be zero or empty, `??` is the operator you meant.

Optional chaining is the third member of the family, and it short-circuits the *whole* chain rather
than one link: `user.missing?.deep.value` is `undefined` without evaluating `.deep` at all, and
`user.greet?.()` is `undefined` rather than a `TypeError` when `greet` is absent. Without the `?.`,
the same expression throws on the first missing link — which is the pitfall chapter 9 deals with in
full.

## `switch`

`switch` is a strict comparison against each case, and it is a *jump*, not a chain of `if`/`else`.

<<BLOCK:switcher>>

Three of the four lines in the first group are the normal case: `1` matches `case 1`, `"1"` matches
`case "1"`, and the second `1` matches `case 1` again. The fourth is the point. `true` matches
*neither* case and falls through to `default`, even though `true == 1` is `true` — chapter 5's
strictness rule, applied to a control-flow construct. A `switch` that receives a boolean where it
expected a number takes the branch nobody tested.

The second group is fallthrough. Without a `break`, control runs on into the next case's body, so
`bucket(1)` reports `one,two,three` and `bucket(2)` reports `two,three`. That is sometimes what you
want — the third group shows grouped cases sharing one body, where `sat` and `sun` both fall into the
weekend branch and `mon` does not. The difference between a deliberate grouping and a forgotten
`break` is invisible in the source, which is why a `switch` deserves a second read every time.

## The loops

Four loop forms, and the differences that matter are what each one evaluates and when.

<<BLOCK:loops>>

`for` gives you a counter you control; `squares` is the familiar case. `while` evaluates its
condition *before* the body, so a `while` whose condition is false at the start never runs at all.
The `collatz(27)` row is a useful one to remember: it takes **111** steps to reach 1, and a loop that
stops at a hundred iterations would report success while being wrong — the guard value would be
printed as if it were the answer.

`do..while` is the loop that runs its body at least once, which is what you want for "try, then
decide whether to try again"; `tries` is 3 because the body ran before the first test.

`break` leaves the loop entirely and `continue` skips to the next iteration, and the last group is
the mistake both of them invite. The same intent — "add the numbers from 0 up to but not including
n" — gives 10 when the condition is `i < 5` and 15 when it is `i <= 5`. The off-by-one is not a
typo; it is a decision, and the only way to know which one you made is to write the boundary down.

## `break`, `continue`, and labels

When you have two nested loops, `break` is ambiguous in the way that matters: it leaves the inner one
and the outer one keeps going.

<<BLOCK:labels>>

The first group stops at 5 and then continues from 7 — because `break` only left the inner loop, and
the outer loop moved to its next iteration. The second group is the same search with a label on the
outer loop: `break outer` leaves both, so the sequence stops at 5 and there is nothing after it.

A label is not a `goto`. It names a loop, and the only statements you can attach to it are `break` and
`continue` — `continue outer` skips the rest of the outer body and starts its next iteration, which is
how the last row produces two rows out of three. Reach for a label when the search is genuinely over
and running the remaining iterations would be wasted work, and otherwise prefer extracting the inner
loop into a function so `return` can do the job.

## Where `for..in` is the wrong tool

This is the trap that turns a loop into a source of inherited keys.

<<BLOCK:forin>>

`for..in` enumerates **keys**, and it walks the prototype chain, so it is not a way to iterate an
array's values and it is not a way to enumerate an object's own properties either. The first group
shows the array case: the keys come back as the *strings* `"0"`, `"1"`, `"2"`, not as numbers. The
third group is the real problem — an inherited `extra` shows up in `for..in` and is absent from
`Object.keys`, and `Object.hasOwn` is the only one of the three that answers the question you meant.

`for..of` enumerates values and requires an iterable, which is why it gives `a b c` where `for..in`
gave indices. Use `for..of` for arrays, strings, `Map`, `Set` and anything else with a
`Symbol.iterator`; use `Object.keys`, `Object.values` or `Object.entries` for an object's own
properties.

The last group is the one to keep. A sparse array has a `length` of 3, a hole at index 1 that
compares equal to `undefined`, and yet `1 in sparse` is `false` — the hole is a missing property, not
a property holding `undefined`. So `for..in` reports two keys where the array has three slots,
`for..of` reports three values with the hole filled in as `undefined`, and `JSON.stringify` writes
`[1,null,3]`, which is neither. Three views of one array, three answers. Chapter 8 takes the whole
question apart.

## A dispatcher that inherited a command

:::scenario The command that was never defined

A small command runner keeps its handlers in a plain object and looks them up by name. The lookup is
one line, and it looks exactly like every other one-line lookup in the codebase.

<<BLOCK:dispatch>>

Four commands work and `nope` is reported as unknown, so the function passes any test you would think
to write. The bug is in the `remove` row: it prints `removed y | listed`, because that case has no
`break` and falls through into `list` — the fallthrough from the previous section, in a real handler.
A `remove` that also lists is annoying but visible.

The invisible half is what the table does with a name it never defined.

:::solution

The lookup `COMMANDS[key]` does not ask "does this object have a key called `key`". It asks "what does
this object, or anything it inherits from, have at this key" — and every object inherits from
`Object.prototype`.

<<BLOCK:dispatch_fix>>

Read the middle group. `nope` really is absent: the lookup is `undefined` and `hasOwn` is `false`, so
the guard catches it. But `constructor`, `toString` and `hasOwnProperty` are all **functions** found
by the lookup, and `hasOwn` is `false` for every one of them — they are inherited, not defined. So
`COMMANDS["constructor"]` is truthy, the guard `if (!fn)` passes it through, and the call that follows
reaches `Object`'s constructor rather than a command. Nothing crashes; a command runs that should have
been rejected.

The fix is `Object.hasOwn`, which is the question the guard meant to ask, and the third group shows it
working: `add` still runs, and `constructor` and `toString` are now reported as unknown.

The last two lines are the version that cannot have this bug at all. A `Map` has no prototype chain to
inherit from, so `TABLE.get("constructor")` is `undefined` because nothing was ever put there. When a
table is a lookup from untrusted strings to behaviour, `Map` is the data structure that matches the
intent — and it is the one to reach for before you need the guard.
:::

## What the checker knows about exhaustiveness

TypeScript's contribution to control flow is that it can prove you have handled every case.

<<BLOCK:typed_exhaustive>>

The union has three members and the `switch` handles two. The checker rejects the function not with
"you missed `triangle`" but with the consequence: `TS2366`, the function lacks an ending `return`
statement, because the only path it can see after the switch is the one where the discriminant was
something it did not recognise. The message names the symptom; the cause is the missing case.

Adding the third case removes the error, and the block below is the same function with every branch
supplied.

<<BLOCK:typed_narrow>>

Now every path returns, the checker is satisfied, and the runtime output is what you would expect:
three shapes, three areas. The interesting part is not that it compiles — it is *why* it compiles.
The `switch` narrowed `shape.kind` to a single literal in each branch, which is what makes
`shape.radius` legal inside `case "circle"` and a type error anywhere else. The narrowing is the
mechanism, and exhaustiveness is what you get for free once every literal is covered.

That is the division of labour again. The checker can prove you handled all three shapes today, and
it will tell you the moment a fourth is added to the union — but it has no opinion at all about whether
the order of your `if` clauses is the one you intended.

:::pitfall The default that runs instead of the case you meant

A `switch` with a `default` has no way to tell "none of my cases matched" from "the value was not the
kind I expected". In the block above, `true` is not a number and not a string, so it lands in
`default` alongside `9`. If `default` is an error path, a caller passing a boolean gets a confusing
message about an unsupported value; if `default` is a sensible fallback, the bug is silent.

The same shape appears in the loops: a `while` with a step limit exits normally when the limit is
hit, so the value it leaves behind looks like an answer. `collatz(27)` needs 111 steps, and the loop
above allows 200. Change that bound to 100 and the same loop reports `100` steps and a final value
that is not 1 — a wrong answer with no error attached to it.

Both have the same fix. Make the impossible case *impossible to represent* — a union type instead of a
loose value — or make it loud: `throw` from `default`, and after a bounded loop, check whether the
bound was reached before using the result.
:::

## Key takeaways

- **An `if` chain is ordered, and the order is the specification.** `0` is both "not negative" and
  "less than ten"; which branch it takes is decided by which clause you wrote first.
- **`&&` and `||` return operands, not booleans.** `||` gives the first truthy operand, `&&` the first
  falsy one, and neither converts the result.
- **`??` is `||` for values that may legitimately be `0`, `""` or `false`.** It fires only on `null`
  and `undefined`.
- **`switch` compares with `===` and falls through by default.** `true` does not match `case 1`, and a
  missing `break` runs the next case's body.
- **`for..in` walks the prototype chain and gives string keys.** Use `for..of` for values,
  `Object.keys` for own properties, and `Object.hasOwn` to ask whether a key is really there.
- **`break` leaves one loop; a label leaves the one you name.** `break outer` is how you stop a nested
  search for real.
- **A plain object used as a lookup inherits keys.** `COMMANDS["constructor"]` is a function, so
  `if (!fn)` cannot be an existence test; `Object.hasOwn` or a `Map` can.
- **A loop with a step limit exits successfully when it hits the limit.** `collatz(27)` takes 111
  steps, so a cap of 100 prints a wrong answer that looks like a right one.
- **TypeScript can prove a `switch` is exhaustive** — and says nothing about the order of your `if`
  clauses, which is where the bugs actually are.

## Practice

- [ ] Predict the branch for `0`, `-0`, `NaN`, `""`, `"0"`, `" "`, `[]`, `{}`, `null`, `undefined` and
  `false` under a bare `if (x)`, then check each one. Write down the two you got wrong.
- [ ] Rewrite the fallthrough `switch` from the second group so each case returns directly, and
  confirm the four outputs are unchanged. Then say what the original would do for an input of `2.0`.
- [ ] Write `fizzbuzz(n)` for 1 to n, returning `Fizz` for multiples of 3, `Buzz` for 5 and `FizzBuzz`
  for both. Then move the `% 15` test to the bottom and explain the output.
- [ ] Given a 3×3 grid of strings, write a search that returns `{row, col}` for a target and `null`
  otherwise — stopping the moment it is found, without a flag variable.
- [ ] Rewrite the scenario's dispatch table using a `Map`, and show that `constructor` and
  `__proto__` are rejected without any guard. Then explain why the object version needed one.
- [ ] Take the `while` loop from the loops section and change its bound from 200 to 100. Say what the
  program now reports, and what a caller would conclude from it.

## Solutions

:::solution Exercise 1
Three of the eleven are wrong for most people.

<<BLOCK:sol1>>

`[]` and `{}` are objects, and every object is truthy, empty or not. `"0"` and `" "` are non-empty
strings. The row people forget is `0` against `-0`: both are falsy, and both stringify to `"0"`, which
is why the labels here are written as the source text rather than the value.

The two worth pausing on are the ones that look like they should be falsy and are not. An empty array
is a *container* that happens to be empty; the emptiness test is `items.length === 0`, never
`if (items)`.
:::

:::solution Exercise 2
One case per return, so fallthrough cannot happen.

<<BLOCK:sol2>>

The four rows are unchanged, which is the point: replacing fallthrough with early returns is a
behaviour-preserving refactor here, and it removes the possibility of a forgotten `break` later.

The `2.0` question is the interesting half. `2.0` and `2` are the same number — chapter 3's point —
so `case 2` matches and the answer is `two,three`, identical to `bucket(2)`. A `switch` cannot
distinguish `2` from `2.0` because there is nothing to distinguish.

The `table.size` line is the other exercise's answer arriving early: three entries, and `toString` and
`__proto__` are simply not among them.
:::

:::solution Exercise 3
The order of the tests is the whole exercise.

<<BLOCK:sol3>>

`15` is divisible by both 3 and 5, so its test has to come first. Moving `i % 15 === 0` to the bottom
means it is never reached — every multiple of 15 has already matched `i % 3 === 0` and been pushed as
`Fizz`. The output would be `FizzBuzz`-free, and the function would still look correct to anyone
reading the branches rather than the order.

This is the same lesson as the `if` chain at the top of the chapter, in a form where the mistake is
easy to make and hard to see. The specific case must be tested before the general one.
:::

:::solution Exercise 4
A label is what makes the outer loop stop.

<<BLOCK:sol4>>

`search:` names the outer `for`, and `break search` leaves it. Without the label, `break` would exit
only the inner loop, the outer loop would advance, and the search would keep scanning after it had
already found the target — the `a` case would continue into rows 2 and 3 and find nothing, leaving
`at` set from the first hit but the loop still running.

The `z` row is the other half: when nothing matches, `at` stays `null` rather than becoming
`undefined`, so the caller can tell "not found" from "found at row 0, column 0" — a distinction
chapter 9 will show is easy to lose.
:::

:::solution Exercise 5
The same four outputs, without the fallthrough.

<<BLOCK:sol5>>

Each case returns, so the three inputs that used to fall through now stop where they land, and the
strings are produced directly rather than by accumulating a list. `9` reaches `default` and reports
`many`.

Worth noticing: this function cannot distinguish "the input was 9" from "the input was not a number at
all". A `default` that returns a value is a `default` that hides a wrong type, which is the pitfall
above. If the caller is supposed to pass 1, 2 or 3, the honest version throws from `default` — or takes
a union type, and lets the checker prove the fourth case can never arrive.
:::
