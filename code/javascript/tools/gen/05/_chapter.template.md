---
chapter: 5
part: 1
title: Truthiness, Equality and ==
summary: Learn the eight falsy values, the coercion table behind ==, why === is the default, when Object.is is the only correct answer, and the single comparison == gets right.
minutes: 55
tags: [truthiness, equality, coercion, object-is, strict-equality]
---

Chapter 4 ended on a bug that is really this chapter's subject: `if (path.indexOf("/admin"))` runs when
the substring is *missing*, because `-1` is truthy. Every `if` in JavaScript asks one question — "is
this value truthy?" — and the answer is not the one most languages give. This chapter is about that
question, and about its twin: "are these two values equal?", which JavaScript answers two different
ways, neither of them `Object.is` unless you ask for it by name.

## The eight falsy values

`if (x)` converts `x` to a boolean. There is no hook, no `valueOf`, no per-class truthiness: the rule
is a fixed list, and everything not on it is true.

<<BLOCK:falsy>>

Eight values. It is short enough to memorise, and it is the whole rule: `false`, `0`, `-0`, `0n`, `""`,
`null`, `undefined`, `NaN`. Everything else in the language is truthy — which is why the next block is
longer than this one.

## Everything else is truthy

<<BLOCK:truthy>>

Two of these facts bite hardest. An empty array and an empty object are truthy, so `if (items)` is
`true` for `[]` — the correct emptiness test is `items.length === 0`. And `"0"` and `" "` are truthy, so
text is truthy whenever it is non-empty, whatever it says. Every value from a form, a query string, a
file or an environment variable is text, and all of it is truthy except `""`.

`new Boolean(false)` is an *object* wrapping `false`, and every object is truthy — so the wrapper is
truthy even though the value it wraps is not, which is a good reason never to construct one.

## Abstract equality

`==` is not "equals". It is "equals after coercion", where the coercion is a specification algorithm
with its own order of operations. The table is the shortest honest way to know it.

<<BLOCK:coerce>>

Read it in three groups rather than as a list.

**`null` and `undefined`.** They are equal to each other and to nothing else: not to `0`, not to `""`,
not to `false`. That is a deliberate carve-out in the algorithm, and it is what makes `x == null` a
reliable test for "absent".

**String against number.** When the types differ and one side is a number, the other is converted with
`Number()`. So `"1" == 1` is `true`, `" 1 " == 1` is `true` because `Number` trims, and `"1e2" == 100`
is `true` because scientific notation is a number. `"abc" == 0` is `false` — `Number("abc")` is `NaN`,
and `NaN` equals nothing.

But `"" == "0"` is `false`, and that is the row people get wrong. Both sides are strings, so the
algorithm compares them *as strings* and converts nothing; the conversion rule fires only when the types
differ. It is also why `false == "0"` is `true` while `false == "false"` is `false`: the first turns
both sides into `0`, the second turns `"false"` into `NaN`.

**Objects.** An object compared to a primitive is converted to a primitive first — `valueOf` if it
returns one, `toString` otherwise. An array's `valueOf` returns the array itself, so `toString` wins and
joins the elements with commas; a plain object gives `"[object Object]"`. So `[]` becomes `""` and then
`0`, which is why `[] == false` is `true`. `[1] == 1` is `true` because `String([1])` is `"1"`, and
`[null] == 0` is `true` because `String([null])` is `""` — a `null` inside an array stringifies to
nothing, not to `"null"`.

That is also the answer to the party trick. `[] == ![]` is `true`: `![]` is `false` because an array is
truthy, so the comparison is `[] == false`, which is `0 == 0`. Three coercions in a row, not a paradox —
and a fair illustration of why this table should be read rather than recalled.

## Strict equality, and `Object.is`

`===` compares without converting, so it has almost no surprises. It has exactly two.

<<BLOCK:strict>>

`NaN === NaN` is `false`. Chapter 3 met the reason: `NaN` is the one value not equal to itself, and
that is required by IEEE 754 rather than chosen. The practical consequence is that `===` cannot be used
to *search* for a `NaN`. `0 === -0` is `true`, so `===` cannot tell the two zeros apart either — and the
last two lines show the only way to see which one you hold, since `1 / -0` is `-Infinity`.

`Object.is` is `===` except for those two cases, and they are the entire difference: it reports `true`
for two `NaN`s and `false` for `0` against `-0`. Reach for it when "the same value" has to include
which zero and which `NaN`.

Nor do the language's own searching APIs agree with each other. `switch` and `Array.prototype.indexOf`
use `===`; `Map`, `Set` and `Array.prototype.includes` use a variant that treats `-0` and `0` as one
value but keeps `NaN` findable. The difference shows the moment you search for a `NaN`:

<<BLOCK:collections>>

`indexOf` uses `===`, so it cannot find the `NaN` and returns `-1`; `includes` uses the other rule and
finds it. Same array, same argument, two answers — and the only way to know which you get is to know
which method you called. The last rows show the `-0` half of the same rule.

## The one comparison `==` gets right

Given the table above, the sensible rule is "use `===`, except here".

<<BLOCK:nullish>>

`value == null` is `true` for `null` and for `undefined` and for nothing else — not for `0`, not for
`""`, not for `NaN`, not for `false`. That makes it the idiomatic test for "the caller did not supply
this", and it is shorter and harder to get wrong than `value === null || value === undefined`. The
final two lines show why the obvious alternative fails: `null === undefined` is `false`, so a test
written as `=== undefined` silently misses `null`, and a function with an omitted argument passes
`undefined` while a function with an explicit `null` passes `null`. `== null` catches both.

Use it deliberately, and put the comment beside it saying why. It is the one place `==` earns its keep.

## Where strictness hides: `switch`

`switch` looks like it might use `==`, because it feels like a chain of `if`. It uses `===`.

<<BLOCK:switchy>>

Three of the four lines are the normal case: `1` matches `case 1`, `"1"` matches `case "1"`, and `1.0`
is the same value as `1`. The fourth is the point. `true` matches *neither* case, and falls through to
`default`, even though `true == 1` is `true`. A `switch` that receives a boolean where it expected a
number will not coerce; it takes the branch nobody tested.

The last pair states the rule once: `true == 1` is `true` and `true === 1` is `false`. Where `==` and
`===` disagree, the difference is a coercion — and a coercion is where intent and behaviour part
company.

## A falsy value in a cache

Truthiness shows up outside `if` too, wherever a value doubles as a signal.

<<BLOCK:memo>>

The logic is one line: if the cache has an answer, return it. The first call computes `2` and caches
it; the second caches `0`; the third hits the cache and returns without recomputing, so `computed` stays
at `2`. The fourth asks for `"   "` again and `computed` goes to `3` — the cached `0` was falsy, so a
real answer was treated as a miss.

The fix is `cache.has(text)` instead of `cache.get(text)`, because "is there an entry" and "is the entry
truthy" are different questions. Anywhere a `Map` or object stores a value that can be `0`, `""`,
`false` or `NaN`, `get` cannot be an existence test. The same mistake appears as `if (results[key])` on
an object; there the fix is `Object.hasOwn(results, key)`.

## The `-1` problem, again

<<BLOCK:indexof>>

This is chapter 4's bug with its cause attached. `indexOf` returns `-1` for "not found", and `-1` is a
number, and the only falsy number is zero. So `if (path.indexOf("admin"))` is `true` precisely when the
path does *not* contain `admin`. The last line of output is the admin branch running on a path that has
no admin in it.

Two correct spellings, and either is fine: `path.includes("admin")`, which reads best, or
`path.indexOf("admin") >= 0` when you want the position anyway. What is never fine is letting a
sentinel value decide a branch.

## The conversions underneath

The `==` table is not magic; it is `Number` and `String` applied in a defined order. Seeing those two
functions on their own explains most of the rows.

<<BLOCK:convert>>

`Number("")` and `Number(" ")` are both `0`, which is why an empty string and a space compare equal to
zero. `Number("12px")` is `NaN`, which is why a string that is *almost* a number compares equal to
nothing. And `Number(null)` is `0` while `Number(undefined)` is `NaN` — an asymmetry that is in the
specification, and one more reason to prefer `== null` over coercing.

The object rows are the table's third group. `Number([])` is `0` because `String([])` is `""`;
`Number([7])` is `7` because `String([7])` is `"7"`; `Number([1,2])` is `NaN` because `"1,2"` is not a
number. `String({})` is `"[object Object]"`, the default behind that string in every log you have read.

The practical rule: convert at the boundary, once, with `Number()` and an explicit check. A conversion
you wrote is a conversion you can see.

## What the checker knows about a comparison

TypeScript's rule for comparisons is about *overlap*, not about `===`.

<<BLOCK:typed_overlap>>

`raw` is a `string`, because input is always text, and the checker refuses to compare it to a `number`:
`TS2367`, "the types 'string' and 'number' have no overlap". It reports this for **both** operators,
`===` and `==`, with the identical message. The checker is not enforcing `===`; it is enforcing that
the two sides *could* be equal, and in its model a `string` and a `number` cannot be.

That model is narrower than the runtime's. `"1" == 1` is `true` at runtime, as the table above shows,
and the checker rejects the comparison anyway — refusing code that would have worked, in order to catch
the mistake that is almost always there: a missing `Number(raw)`.

What it cannot do is the other half.

<<BLOCK:typed_silent>>

This is the scenario's bug, in TypeScript, with every strict flag on. It compiles, it runs, and it
prints `true` twice — a non-empty string is a perfectly valid condition as far as the type system is
concerned. `string` is the right type for `"false"`; the mistake is about the *value*, not the type.

The division of labour is familiar by now. Types catch the wrong kind of value, and they are excellent
at it; they say nothing about the wrong value of the right kind.

:::scenario The flag that was off and turned itself on
A service reads its configuration from a `.env` file. Every value in that file is text — there are no
booleans and no numbers in an environment, only their spellings. The obvious loader keeps the strings
and tests them directly.

<<BLOCK:env>>

Three of the five checks are wrong, and the two that are right are right by accident. `FEATURE_NEW_UI`
is `"false"`, a non-empty string, so `Boolean("false")` is `true` and the new UI ships to production.
`DEBUG` is the same story. And `MAX_UPLOAD_MB === 25` is `false` because `"25"` is a string — though
`"25" > 10` is `true`, because `>` coerces and `Boolean` does not.

That last pair is why the bug survives testing: the numeric check passes because `>` coerces, the flag
spelled `"true"` passes by luck, and the two broken flags look exactly like it — until someone turns a
feature off and watches it stay on.

:::solution
Convert once, at the boundary, and refuse anything you do not understand. After this function the rest
of the program never sees a string.

<<BLOCK:parse>>

Every flag is now a real boolean and the number a real number. The last three lines matter more than
the fix: `"0"`, `"yes"` and `""` are rejected with a message naming the setting, where the old code
accepted all three silently — `"0"` and `"yes"` as `true`, `""` as `false`. A value that cannot be
understood is a deployment mistake, and it should stop the process at startup rather than become a flag
that is on when it says off.

The shape is worth copying: parse into a typed object once, at the edge, and let everything downstream
assume the types are right. It is the discipline that makes the `==` table something you read about
rather than something you rely on.
:::

:::pitfall An empty id is not id zero
An id that arrives from a query string or a path segment is always text, and a *missing* one is the
empty string rather than `undefined`.

<<BLOCK:guard>>

`findUser("")` returns the admin record. The test was `id == 0`, and `"" == 0` is `true` — the table's
third group, applied to the one input an attacker controls most easily. Dropping the `?id=` parameter
is enough to request record zero, which in a great many schemas is the first user or the system account.

Note which inputs are safe, because it is not the ones you would guess: `null == 0` and `undefined == 0`
are both `false`, so an id that is genuinely absent is handled correctly. It is the empty *string* — the
value a URL parser actually produces — that walks through the door.

The fix is to stop comparing text to a number. Parse the id, check that the parse succeeded, and
compare the result:

<<BLOCK:guard_fix>>

`""` is now rejected rather than escalated, and so is `"12px"`. `Number.isSafeInteger` is chapter 3's
guard and rejects `"12px"`, `NaN` and `Infinity` in one line; the explicit empty-string check is there
because `Number("")` is `0` and would otherwise slip through as a valid zero. `===` then compares two
numbers, where `===` and `==` finally agree.

Two details for the next lookup you write. A `null` or `undefined` id is rejected by the type check
rather than crashing on `.trim()` — the difference between a 400 and a 500. And if zero should never be
a valid id, that is a schema rule, not a branch: it belongs in the validation layer.
:::

## Key takeaways

- **There are exactly eight falsy values:** `false`, `0`, `-0`, `0n`, `""`, `null`, `undefined`, `NaN`.
  Everything else — including `[]`, `{}`, `"0"`, `" "` and `"false"` — is truthy.
- **`Boolean("false")` is `true`.** Text is truthy whenever it is non-empty, so an environment variable
  or a form field is never a boolean until you parse it.
- **`==` converts; `===` does not.** When the types differ, the algorithm converts with `Number()` or
  `toString()`; when they are the same, it does not convert at all, which is why `"" == "0"` is `false`.
- **`x == null` is the one `==` worth keeping.** It is `true` for exactly `null` and `undefined`, which
  is what `=== undefined` fails to do.
- **`Object.is` differs from `===` in exactly two cases:** `NaN` and `-0`. `Map`, `Set` and `includes`
  use a third rule, which is why `includes` finds a `NaN` that `indexOf` cannot.
- **`switch` compares with `===`.** `true` does not match `case 1`, even though `true == 1` is `true`.
- **Never use a value's truthiness as an existence test.** `if (cache.get(k))` treats a cached `0` as a
  miss; use `cache.has(k)` or `Object.hasOwn(obj, k)`.
- **TypeScript checks type overlap, not `===`.** It rejects `raw == 1` and `raw === 1` with the same
  `TS2367` — and says nothing at all about `Boolean("false")`.

## Practice

- [ ] Write down the eight falsy values from memory, then list five values you expected to be falsy and
  check each with `Boolean(...)`. Predict `[]`, `{}`, `"0"`, `" "` and `-1` before running anything.
- [ ] Chapter 4 showed that `if (str.indexOf(x))` is always wrong. Explain why in one sentence, then
  write the same test correctly in two ways and say which you would put in a code review.
- [ ] Write `isPresent(x)`, true for everything except `null` and `undefined`. Show that
  `x === undefined` is not equivalent, and say which value it misses.
- [ ] Unwind `[] == ![]` one coercion at a time, printing each intermediate value. Then explain why
  `[] == false` is `true` while `[] == "false"` is `false`.
- [ ] Write `parseFlag(name, value)` that accepts only `"true"` and `"false"` and throws for anything
  else. Show it rejecting `"0"`, `"1"` and `""`, and say what the old `Boolean(value)` code did with
  each.
- [ ] Take the scenario's `report` function and add a third column: the value each setting *should*
  have. Then rewrite the loader so the table is correct, and confirm every row reads `ok`.

## Solutions

:::solution Exercise 1
The list is `false`, `0`, `-0`, `0n`, `""`, `null`, `undefined`, `NaN` — and of the five predictions,
three are wrong.

<<BLOCK:sol1>>

`[]` and `{}` are objects, and every object is truthy, empty or not. `"0"` and `" "` are non-empty
strings. `-1` is a number, and the only falsy numbers are `0`, `-0` and `NaN`. The `0n` row is the one
people forget.
:::

:::solution Exercise 2
`indexOf` returns `-1` for "not found", and `-1` is truthy, so the branch runs exactly when the test
should fail.

<<BLOCK:sol2>>

Both correct forms print `false` here, because the path really does not contain `/admin` — which is
precisely the case the buggy version gets wrong. `includes` reads better and is the one to write;
`indexOf(...) >= 0` is what you use when you need the position anyway. The rule generalises to every
sentinel-returning API: compare against the sentinel explicitly, or use the boolean-returning variant.
:::

:::solution Exercise 3
One test for both absent values.

<<BLOCK:sol3>>

`isPresent` is `false` for `null` and `undefined` and `true` for everything else — including `0`, `""`,
`false` and `NaN`, which is what "present" should mean. The last two lines are why the exercise exists:
`null === undefined` is `false`, so a helper written with `=== undefined` would report `null` as
present.
:::

:::solution Exercise 4
Follow the coercions in order.

<<BLOCK:sol4>>

`![]` is `false`, because an empty array is truthy. So the comparison is `[] == false`, which sends the
object down the `toString` path: `String([])` is `""`, and `Number("")` is `0`. `Number(false)` is `0`
as well. `0 == 0`, so the answer is `true`.

The second question falls out of the same table. `[] == false` converts *both* sides to numbers, so it
is `0 == 0`. `[] == "false"` converts only the object — the string is already a primitive — giving
`"" == "false"`, and now both sides are strings, so nothing further converts and the comparison is
`false`. Same left-hand side, two right-hand types, two rules.
:::

:::solution Exercise 5
A parser that refuses what it does not recognise.

<<BLOCK:sol5>>

The first two rows convert. The last three throw, and each is a value the old code accepted in silence:
`Boolean("0")` and `Boolean("1")` were `true`, and `Boolean("")` was `false`. So the old behaviour was
not merely wrong but wrong *inconsistently* — a typo turned a flag on, a missing value turned a
different flag off, and neither produced a message. Throwing at startup turns a silent misconfiguration
into a failed deploy, which is the cheapest place to find it.
:::

:::solution Exercise 6
The scenario's `report` already takes a `wanted` argument, so the third column is free — and the table
prints `WRONG` three times. The fix is the boundary parse from the scenario's solution: `parseBool` for
the flags and `parseNumber` for the cap, each rejecting what it cannot convert.

Two details are worth keeping. `parseNumber` checks `value.trim() === ""` before `Number(value)`,
because `Number("")` is `0` and a blank setting would otherwise become a valid zero. And the range check
is where `MAX_UPLOAD_MB: "99999"` gets caught — a value that parses perfectly well and is still wrong.
Parsing proves the *type*; only a range proves the *value*. Chapter 6 turns to control flow, where
these branches get a chapter of their own.
:::
