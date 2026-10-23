---
chapter: 8
part: 1
title: Arrays
summary: Learn which array methods mutate and which return a new array, the four iteration methods and what each is for, why sort needs a comparator, how find differs from filter, and the hole that is not undefined.
minutes: 60
tags: [arrays, map, filter, reduce, sort, holes]
---

An array is the data structure everything else is built on, and JavaScript's array methods are
unusually rich — which is the problem. There are two families, and they look identical at the call
site: one changes the array you called it on, and the other returns a new one and leaves the original
alone. Choosing the wrong one is not a style question. It is a bug that appears in a different part of
the program, later, as a value that changed when nobody was looking.

## Which methods change the array

<<BLOCK:mutate>>

The first group is the mutating family, and the pattern in the output is that every one of them
*returns something other than the array*: `push` returns the new length, `pop` and `shift` return the
removed element, `unshift` returns the new length, `splice` returns the array of removed elements.
`reverse` and `sort` are the two that break the pattern — they return the array itself, which is why
`b.reverse() returns b` prints the reversed contents and why the next line shows `b` changed. A method
that returns the array it mutated is the most dangerous kind, because the return value looks like a
fresh copy.

The second group is the non-mutating family, and the last line of it is the one to notice: after
`toSorted`, `toReversed`, `with`, `slice`, `concat` and `map`, `c` is still `[3,1,2]`. `toSorted` is
`sort` without the mutation, `toReversed` is `reverse`, and `with(i, v)` is "the same array but with
index `i` replaced" — the three methods added specifically so that sorting and reversing do not have
to destroy the input.

The third group is a reminder that the name is not the warning. `fill(0, 2)` looks like it returns a
filled array; it returns the array it filled, and `d` is now `[1,2,0,0]`. `copyWithin` is the same.
When in doubt, the test is one line: take a copy of the array before the call and compare it
afterwards, which is exactly what this block does.

## The four iteration methods

<<BLOCK:iterate>>

`map` is one output per input, so the length never changes; `filter` is zero or more outputs, so it
can never grow. `reduce` is many in and one out, and the last two rows of its group are the point:
with a seed it is `14`, and without a seed it is also `14` — but the seed version works on an empty
array and the seedless version does not. `[].reduce(fn)` throws
`TypeError: Reduce of empty array with no initial value`, while `[].reduce(fn, 0)` returns `0`. Pass a
seed whenever the array can be empty, and pass one whenever the accumulator's type differs from the
element's type.

`forEach` returns `undefined`, and the row `map returns [1]` is there to make the contrast explicit.
A `forEach` that accumulates into an outer variable works, but the same code as a `map` is shorter,
returns the value, and can be composed with the next step. Reach for `forEach` when you want the side
effect and nothing else; reach for `map` when you want the result.

The last group is chapter 6's sparse-array problem showing up in the methods: `[1, , 3].map(x => x * 2)`
reports `[2,null,6]` while `[1, , 3].filter(() => true)` reports `[1,3]`. `map` preserves the hole,
`filter` skips it. The pitfall below takes that apart.

## `sort` and its comparator

<<BLOCK:sortcmp>>

The default comparison converts every element to a string and compares them as text, so
`[10, 9, 100, 1]` sorts to `[1,10,100,9]` — `"100"` before `"9"`, because `"1"` is less than `"9"`.
This is the single most common array bug in JavaScript, and it is silent: the array is sorted, just
not the way you meant. `(a, b) => a - b` gives `[1,9,10,100]`, and `(a, b) => b - a` gives the reverse.

Only the *sign* of the comparator's result matters. The second group shows what happens when you
return a constant: `() => 0` claims every pair is equal, so a stable sort leaves the input order
untouched at `[3,1,2]`. `() => -1` claims every element is less than every other, which is not a
consistent ordering at all — the result `[2,1,3]` is whatever the engine's algorithm produced from a
contradictory comparator, and the specification does not define it. A comparator must be a real total
order, or the sort is free to do anything.

Objects need a key extracted, and a *total* order. `byAge` uses `a.age - b.age`, which gives
`["Bob:25","Ada:36","Cid:36"]` — Bob first, then Ada and Cid, both 36. The last group shows why that
tie matters: `sort` is required to be stable, so equal keys keep their input order, and the input
order was Ada, Bob, Cid. Ada and Cid are both 36, so they stay in that relative order. Stability is
the property that makes a two-key sort expressible: sort by the *secondary* key first, then by the
primary one, and the ties come out in the order you want.

## Searching

<<BLOCK:find>>

The first group searches by value, with `===` underneath — chapter 5's rule. `indexOf(1)` is `1` and
`lastIndexOf(1)` is `3`, so the value appears twice. The last two lines are the consequence of using
`===`: `indexOf(NaN)` is `-1`, because `NaN === NaN` is false, while `includes(NaN)` is `true`,
because `includes` uses the other comparison. If you might be searching for a `NaN`, `indexOf` is the
wrong method.

The second group searches by predicate and returns the *element* or `undefined`, which is a different
contract from `indexOf`'s `-1`. `find(x => x > 3)` is `4` — the first match — and `findLast` gives `5`,
the last. `find` and `findIndex` are a matched pair, and which one you want depends on whether you need
the position or the thing.

The third group is the boolean predicates, and the fourth is the empty-array defaults, which are
chosen to be the useful answer rather than the consistent one. `[].some(f)` is `false` and `[].every(f)`
is `true` — so "does every element satisfy this" is vacuously true for an empty array, which is what
you want from a validation loop and occasionally a surprise in an authorization check.

## Building and flattening

<<BLOCK:flatten>>

`flat()` defaults to a depth of one, so `[[1,2],[3]].flat()` is `[1,2,3]` but `[[[1]],[[2]]].flat()` is
still `[[1],[2]]` — one level came off and there is another left. `flat(Infinity)` is the "I do not
care how deep it is" version.

`flatMap` is `map` followed by a one-level `flat`, in a single pass, and the middle group shows the
difference clearly: `[1,2].map(x => [x, x])` gives `[[1,1],[2,2]]`, and the `flatMap` version gives
`[1,1,2,2]`. That makes `flatMap` the right method for "each input produces zero or more outputs", and
`[[1,2],[3]].flatMap(x => x)` is the identity flattening.

`Array.from` builds an array from anything iterable *or* array-like, which is why it takes a string, a
`Set` and a plain object with a `length` — the last of those is not iterable at all, but `Array.from`
accepts it. The optional second argument is a mapping function, so
`Array.from({length: 3}, (_, i) => i * i)` gives `[0,1,4]` without an intermediate array.

The next group is a trap with a memorable name. `Array.of(3)` is the array `[3]`; `new Array(3)` is an
array of length 3 with three holes, which `JSON.stringify` renders as `[null,null,null]` — the `null`s
are the JSON encoding of holes, not elements holding `null`. And `at()` is the last group: it counts
from the end when negative, so `at(-1)` is `3`, and it returns `undefined` rather than the empty-string
coercion that `arr[arr.length - 1]` would give you on a string.

## A report that changed under itself

:::scenario The report that reordered its own input

A sales report filters, maps and reduces a list of rows, then groups them by region, then sorts the
rows for display. Every step is correct on its own.

<<BLOCK:pipeline>>

The total is right — `81.50` — and the grouping is right. Then `sorted === rows` is `true`, which is
the bug: `sort` returned the same array it was called on, so `rows` was reordered in place. The line
that follows is the consequence, and it is the kind of consequence that is easy to miss:
`regrouped` reports the regions in a different order from `byRegion`, because the grouping loop ran
again over an array that had been reordered underneath it.

`byRegion` itself is unchanged, because objects were built by then. The damage is that any code which
runs *after* the sort and expects the original order now sees a different one — and the original order
is gone, with no copy left to recover it from.

:::solution

Two fixes, and they are independent. The sort should not mutate, and the three passes should be one.

<<BLOCK:pipeline_fix>>

`toSorted` returns a new array, so `sorted === rows` is now `false` and the original order survives:
`rows in input order` is `north south north east` while `sorted order` is `north east north south`.
Both orders are available, which is what the report actually needs.

The second change is the one-pass `reduce`, which builds the total, the grouping and the count of
zero-unit rows in a single traversal with an explicit accumulator object. That is not an optimisation;
it is a correctness improvement. Three separate passes over the same array are three chances for the
array to change between them, and the `skipped` count is now guaranteed to describe the same data the
total does.

The shape generalises: **derive everything you need from one pass, and never let a display concern
mutate the data it displays.** If a sort has to happen, `toSorted` is the version that leaves the
input usable.
:::

:::pitfall A hole is not `undefined`

An array can have a `length` without having an element at every index, and the two are not
interchangeable.

<<BLOCK:holes>>

`sparse` is written `[1, , 3]`. Its `length` is 3, `sparse[1]` reads as `undefined`, and
`sparse[1] === undefined` is `true` — so the obvious test says the element is there. But `1 in sparse`
is `false`. There is no property at index 1 at all; the read produces `undefined` because every
missing property read does.

The methods then disagree with each other. `map` preserves the hole, so `sparse.map(x => x * 2)` is
`[2,<hole>,6]`. `filter` skips holes, so `sparse.filter(() => true)` is `[1,3]`. `Array.from` and the
spread operator *materialise* the hole as a real `undefined`, giving `[1,undefined,3]`. And `flat`
drops it, giving `[1,3]`. Five methods, four different answers about the same array.

`delete a[1]` makes a hole where `splice(1, 1)` removes the element and closes the gap: after the
`delete`, `a.length` is still 3 and `1 in a` is `false`; after the `splice`, `b.length` is 2.

The last group is the part that makes this genuinely dangerous. An explicit `undefined` **is** a real
element, so `1 in filled` is `true` — and yet `filled.map(x => x * 2)` and `filled.filter(() => true)`
produce the same `[2,null,6]` and `[1,null,3]` that the sparse versions did. The reason is that
`JSON.stringify` writes `null` for both `NaN` and `undefined`, so JSON is not a probe: the text form
below shows the real values, `2 undefined 6` for the hole-preserving `map` and `2 NaN 6` for the array
holding a real `undefined`. `NaN` came from `undefined * 2`.

The practical rules are short. Use `Array.from` or spread if you need holes turned into elements. Use
`1 in arr` or `Object.hasOwn(arr, 1)` to ask whether an element exists. And never build a sparse array
on purpose — `new Array(3)` gives one, and `new Array(3).fill(0)` is what you meant.
:::

## What the checker knows about array types

TypeScript knows the element type, and it can mark an array as one the function must not mutate.

<<BLOCK:typed_readonly>>

The parameter is `readonly number[]`, and the body calls `values.push(4)`. The checker rejects the
call with `TS2339`, "Property 'push' does not exist on type `readonly number[]`" — not "you are not
allowed to mutate this" but "this method does not exist here", because a readonly array genuinely has
no mutating methods in its type.

The important detail is what still works: `total(nums)` on the line above compiles and prints `6`. A
mutable array is assignable to a `readonly` parameter, and not the reverse, so marking a parameter
`readonly` costs the caller nothing and buys the function a guarantee. Every function that only reads
an array should say so in its signature.

<<BLOCK:typed_run>>

The passing version shows the rest of the type layer. `total` accepts both a mutable and a frozen
array, so `total(plain)` is `6` and `total(frozen)` is `15`. A tuple type, `[number, number]`, is what
lets `distance` destructure two coordinates and get a `number` rather than `number | undefined` —
`[1,2,3].at(0)` would be `number | undefined` under `noUncheckedIndexedAccess`, and a tuple is how you
say "there are exactly two". And `lengths` is `1 2 3`, the string lengths, with `map`'s element type
inferred from the callback's annotation.

What the checker still cannot see is whether a function mutates an array it was *given* as `number[]`
rather than `readonly number[]`. That is a signature decision, and it is the author's job.

## Key takeaways

- **Half the array methods mutate.** `push`, `pop`, `shift`, `unshift`, `splice`, `sort`, `reverse`,
  `fill` and `copyWithin` change the array; `toSorted`, `toReversed`, `with`, `slice`, `concat`, `map`,
  `filter`, `flat` and `flatMap` return a new one.
- **`sort` and `reverse` return the array they mutated**, which makes their return value look like a
  copy. Use `toSorted` and `toReversed` when the input has to survive.
- **`sort`'s default comparison is on the string form**, so `[10,9,100,1].sort()` is
  `[1,10,100,9]`. Always pass a comparator for numbers.
- **Only the sign of a comparator matters, and it must be a real total order.** `() => 0` leaves the
  array untouched; `() => -1` produces an undefined order.
- **`sort` is stable**, so equal keys keep their input order — which is how a two-key sort is
  expressed.
- **`reduce` needs a seed when the array can be empty.** `[].reduce(fn)` throws; `[].reduce(fn, 0)`
  returns `0`.
- **`indexOf` uses `===`, so it cannot find a `NaN`; `includes` can.** `find` returns the element or
  `undefined`; `filter` returns an array, possibly empty.
- **`[].some(f)` is `false` and `[].every(f)` is `true`** — "every element passes" is vacuously true
  for an empty array.
- **A hole is not an `undefined` element.** `map` keeps holes, `filter` and `flat` drop them,
  `Array.from` and spread materialise them, and `JSON.stringify` writes `null` for both a hole and a
  `NaN`.
- **`new Array(3)` makes three holes; `Array.of(3)` makes `[3]`.** `Array.from` accepts anything
  iterable *or* array-like.
- **Mark a parameter `readonly T[]` if you only read it.** A mutable array is assignable to it, and
  the checker then rejects any `push` inside the function.

## Practice

- [ ] Sort the methods you know into mutating and non-mutating from memory, then check each one by
  taking a copy before the call and comparing afterwards. Report the two you got wrong.
- [ ] Write one `reduce` that groups rows by a key, one that finds a maximum, and one that counts
  matches. Then say which of the three needs an explicit seed and why.
- [ ] Sort an array of numbers, then an array of strings, then an array of records with two keys.
  Show that the two-key sort needs a tie-break, and say what the order of equals is without one.
- [ ] Given an array of users, write a lookup that returns the first match and throws when there is
  none. Then write the version that returns `undefined` and say which you would put in a library.
- [ ] Flatten `[1, [2, [3, [4, 4]]], [[2]], 1]` and dedupe it. Then dedupe an array of records by
  `id`, and say why the result depends on which duplicate wins.
- [ ] Take the scenario's report and add a step *after* the sort that needs the original order. Show
  that it is wrong with `sort` and correct with `toSorted`.

## Solutions

:::solution Exercise 1
The classification, checked rather than remembered.

<<BLOCK:sol1>>

`push`, `sort`, `reverse` and `splice` all report `MUTATED`; `toSorted`, `toReversed`, `with` and
`slice` all report `unchanged`. The two lists are nine names each, and the ones people get wrong are
`sort` — because a sorted array *looks* like a new array — and `splice`, which both removes and
inserts and returns the removed elements rather than the array.

`fill` and `copyWithin` are in the mutating list and were not in this test; the name is the only
warning they give. The reliable test is the one this program uses: copy, call, compare.
:::

:::solution Exercise 2
Three jobs, one method.

<<BLOCK:sol2>>

The grouping is `{"north":[12,3],"south":[0],"east":[7]}` — the `??=` initialises the bucket on first
use, so no key needs to be set up in advance. The totals are `{"north":15,"south":0,"east":7}`, the
maximum is `12`, and the count of zero-unit rows is `1`.

The maximum is the one that needs an explicit seed, and the output says why twice: with `-Infinity` as
the seed, an empty array gives `-Infinity` rather than throwing, and without a seed `[].reduce` throws
`TypeError: Reduce of empty array with no initial value`. `-Infinity` is the correct seed for a maximum
because it is less than every number — the identity element for the operation.

The last group is the other seed question. Pushing into an array literal that you create *inside* the
call, `reduce(fn, [])`, is safe; pushing into an array from outside the call is not, because the
accumulator then outlives the reduce and the next call appends to the previous result.
:::

:::solution Exercise 3
Three comparators, and the tie-break is the third one.

<<BLOCK:sol3>>

The default sort gives `1 10 100 9 9` — text order — and the numeric comparator gives `1 9 9 10 100`.
The descending version is the same comparator with the subtraction reversed.

For text, `localeCompare` is the comparator that knows about letters: the default sort gives
`A B a b ä` (code-unit order, where every capital precedes every lowercase), and `localeCompare` gives
`a A ä b B`. If case should not matter, sort on a lowercased key — `A a ä b B` — which is the same
"extract a key" idea as the record sort below.

The record sort is where the tie-break earns its place. `byAgeThenName` gives
`Bob:25 Ada:36 Cid:36`, and `age only` gives `Bob Cid Ada` — Cid before Ada. Both are valid stable
sorts of an inconsistent comparator, but only one of them is the order you asked for. A two-key
comparator is `a.age - b.age || a.name.localeCompare(b.name)`: the `||` falls through to the
secondary key exactly when the primary one says "equal".
:::

:::solution Exercise 4
Two contracts, and the caller has to pick one.

<<BLOCK:sol4>>

`find` returns the element — `{"id":1,"name":"Ada","active":true}` — and `findIndex` returns `0`.
`find` on a missing id returns `undefined`, and `typeof found` confirms it, which is the ambiguity: a
value of `undefined` is also what a successful lookup of a stored `undefined` would give.

`requireUser` resolves that by throwing, so `requireUser(99)` gives `Error: no user 99` and
`requireUser(1)` gives `Ada`. That is the right contract for a library function: it cannot know what
the caller wants to do about absence, so it makes absence impossible to ignore.

`filter` is the version that returns all matches, including none: `filter active` gives `Ada Cid` and
`filter none` gives `[]`. And the last group is the empty-array defaults — `some on []` is `false` and
`every on []` is `true`. The `every` case is the one that surprises people in authorization code: an
empty list of permissions passes every permission check.
:::

:::solution Exercise 5
Flatten, dedupe, and then decide what "the same element" means.

<<BLOCK:sol5>>

`flat()` takes one level off, giving `[1,2,[3,[4,4]],[2],1]`; `flat(2)` gives `[1,2,3,[4,4],2,1]`; and
`flat(Infinity)` gives the fully flat `[1,2,3,4,4,2,1]`. A `Set` dedupes that to `[1,2,3,4]` — seven
elements to four.

The edge cases are the interesting part, because `Set` uses SameValueZero. Two `NaN`s are one value,
so the size is `1`; `0` and `-0` are one value, so the size is `1`; and two arrays with the same
contents are two different objects, so the size is `2`. Chapter 5's comparison rules, applied to a
collection.

That last case is why deduping records needs a key. Mapping to `[id, record]` pairs and building a
`Map` keeps the **last** duplicate; the explicit `seen` loop keeps the **first**. Neither is more
correct — but they give different answers, so it is a decision, not an implementation detail. The
`flatMap` rows close the loop: returning `[]` from the callback drops an element, which is how
`flatMap` doubles as a filter.
:::
