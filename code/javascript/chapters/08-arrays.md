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

```js run
// Which array methods change the array and which return a new one.
const sep = (t) => console.log("\n-- " + t);
const show = (label, v) => console.log(label.padEnd(30), JSON.stringify(v));

sep("these change the array they are called on");
const a = [1, 2, 3];
show("push(4) returns", a.push(4));
show("a", a);
show("pop() returns", a.pop());
show("a", a);
show("shift() returns", a.shift());
show("a", a);
show("unshift(0) returns", a.unshift(0));
show("a", a);
show("splice(1, 1, 'x') returns", a.splice(1, 1, "x"));
show("a", a);

const b = [3, 1, 2];
show("b.reverse() returns b", b.reverse());
show("b", b);
show("b.sort() returns b", b.sort());
show("b", b);

sep("these return a new array and leave the original alone");
const c = [3, 1, 2];
show("c", c);
show("c.toSorted()", c.toSorted());
show("c.toReversed()", c.toReversed());
show("c.with(0, 9)", c.with(0, 9));
show("c.slice(0, 2)", c.slice(0, 2));
show("c.concat([4])", c.concat([4]));
show("c.map(x => x * 2)", c.map((x) => x * 2));
show("c", c);

sep("fill and copyWithin do mutate, despite the name looking harmless");
const d = [1, 2, 3, 4];
show("d.fill(0, 2) returns", d.fill(0, 2));
show("d", d);
```

```text

-- these change the array they are called on
push(4) returns                4
a                              [1,2,3,4]
pop() returns                  4
a                              [1,2,3]
shift() returns                1
a                              [2,3]
unshift(0) returns             3
a                              [0,2,3]
splice(1, 1, 'x') returns      [2]
a                              [0,"x",3]
b.reverse() returns b          [2,1,3]
b                              [2,1,3]
b.sort() returns b             [1,2,3]
b                              [1,2,3]

-- these return a new array and leave the original alone
c                              [3,1,2]
c.toSorted()                   [1,2,3]
c.toReversed()                 [2,1,3]
c.with(0, 9)                   [9,1,2]
c.slice(0, 2)                  [3,1]
c.concat([4])                  [3,1,2,4]
c.map(x => x * 2)              [6,2,4]
c                              [3,1,2]

-- fill and copyWithin do mutate, despite the name looking harmless
d.fill(0, 2) returns           [1,2,0,0]
d                              [1,2,0,0]
```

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

```js run
// The four iteration methods, and what each one is for.
const sep = (t) => console.log("\n-- " + t);
const show = (label, v) => console.log(label.padEnd(32), String(v));

const nums = [3, 1, 4, 1, 5];

sep("map: one output per input, same length");
show("nums.map(x => x * 2)", JSON.stringify(nums.map((x) => x * 2)));
show("length unchanged", nums.map((x) => x * 2).length === nums.length);

sep("filter: fewer or equal, never more");
show("nums.filter(x => x > 2)", JSON.stringify(nums.filter((x) => x > 2)));
show("nums.filter(x => false)", JSON.stringify(nums.filter(() => false)));

sep("reduce: many in, one out");
show("with a seed", nums.reduce((acc, n) => acc + n, 0));
show("without a seed", nums.reduce((acc, n) => acc + n));
show("as a max", nums.reduce((best, n) => (n > best ? n : best), -Infinity));
show("as a count", nums.reduce((acc, n) => acc + (n > 2 ? 1 : 0), 0));

sep("forEach returns undefined, and that is the point");
show("nums.forEach(...)", nums.forEach(() => {}));
show("map returns", JSON.stringify([1].map((x) => x)));

sep("reduce on an empty array without a seed throws");
try {
  [].reduce((acc, n) => acc + n);
} catch (err) {
  show("[].reduce(...)", `${err.constructor.name}: ${err.message}`);
}
show("[].reduce(..., 0)", [].reduce((acc, n) => acc + n, 0));

sep("map does not skip holes, but forEach does -- see the pitfall");
show("[1, , 3].map(x => x * 2)", JSON.stringify([1, , 3].map((x) => x * 2)));
show("[1, , 3].filter(x => true)", JSON.stringify([1, , 3].filter(() => true)));
```

```text

-- map: one output per input, same length
nums.map(x => x * 2)             [6,2,8,2,10]
length unchanged                 true

-- filter: fewer or equal, never more
nums.filter(x => x > 2)          [3,4,5]
nums.filter(x => false)          []

-- reduce: many in, one out
with a seed                      14
without a seed                   14
as a max                         5
as a count                       3

-- forEach returns undefined, and that is the point
nums.forEach(...)                undefined
map returns                      [1]

-- reduce on an empty array without a seed throws
[].reduce(...)                   TypeError: Reduce of empty array with no initial value
[].reduce(..., 0)                0

-- map does not skip holes, but forEach does -- see the pitfall
[1, , 3].map(x => x * 2)         [2,null,6]
[1, , 3].filter(x => true)       [1,3]
```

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

```js run
// sort compares strings by default and is stable, which makes the
// comparator the whole story.
const sep = (t) => console.log("\n-- " + t);
const show = (label, v) => console.log(label.padEnd(32), JSON.stringify(v));

const nums = [10, 9, 100, 1];

sep("the default comparison is on the string form");
show("[10,9,100,1].sort()", [...nums].sort());
show("with (a, b) => a - b", [...nums].sort((a, b) => a - b));
show("with (a, b) => b - a", [...nums].sort((a, b) => b - a));

sep("only the sign of the comparator's result matters");
show("(a, b) => a - b", [3, 1, 2].sort((a, b) => a - b));
show("(a, b) => 0", [3, 1, 2].sort(() => 0));
show("(a, b) => -1", [3, 1, 2].sort(() => -1));

sep("objects need a key extracted, and a total order");
const people = [
  { name: "Ada", age: 36 },
  { name: "Bob", age: 25 },
  { name: "Cid", age: 36 },
];
const byAge = people.slice().sort((a, b) => a.age - b.age);
show("by age", byAge.map((p) => `${p.name}:${p.age}`));
const byName = people.slice().sort((a, b) => a.name.localeCompare(b.name));
show("by name", byName.map((p) => p.name));

sep("sort is stable, so equal keys keep their input order");
show("input order", people.map((p) => p.name));
show("after sorting by age", byAge.map((p) => p.name));
```

```text

-- the default comparison is on the string form
[10,9,100,1].sort()              [1,10,100,9]
with (a, b) => a - b             [1,9,10,100]
with (a, b) => b - a             [100,10,9,1]

-- only the sign of the comparator's result matters
(a, b) => a - b                  [1,2,3]
(a, b) => 0                      [3,1,2]
(a, b) => -1                     [2,1,3]

-- objects need a key extracted, and a total order
by age                           ["Bob:25","Ada:36","Cid:36"]
by name                          ["Ada","Bob","Cid"]

-- sort is stable, so equal keys keep their input order
input order                      ["Ada","Bob","Cid"]
after sorting by age             ["Bob","Ada","Cid"]
```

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

```js run
// Searching: the strict-equality methods and the predicate methods.
const sep = (t) => console.log("\n-- " + t);
const show = (label, v) => console.log(label.padEnd(34), String(v));

const nums = [3, 1, 4, 1, 5, NaN];

sep("by value, with === underneath");
show("indexOf(1)", nums.indexOf(1));
show("lastIndexOf(1)", nums.lastIndexOf(1));
show("indexOf(9)", nums.indexOf(9));
show("indexOf(NaN)", nums.indexOf(NaN));
show("includes(NaN)", nums.includes(NaN));

sep("by predicate, which returns the element or undefined");
show("find(x => x > 3)", nums.find((x) => x > 3));
show("findLast(x => x > 3)", nums.findLast((x) => x > 3));
show("find(x => x > 99)", nums.find((x) => x > 99));
show("findIndex(x => x > 99)", nums.findIndex((x) => x > 99));
show("findLastIndex(x => x > 3)", nums.findLastIndex((x) => x > 3));

sep("the boolean predicates");
show("some(x => x > 4)", nums.some((x) => x > 4));
show("every(x => x > 0)", nums.every((x) => x > 0));
show("some(x => x > 99)", nums.some((x) => x > 99));
show("every(x => x > 99)", nums.every((x) => x > 99));

sep("and the empty-array defaults, which are chosen to be useful");
show("[].some(x => true)", [].some(() => true));
show("[].every(x => false)", [].every(() => false));
show("[].find(x => true)", [].find(() => true));
```

```text

-- by value, with === underneath
indexOf(1)                         1
lastIndexOf(1)                     3
indexOf(9)                         -1
indexOf(NaN)                       -1
includes(NaN)                      true

-- by predicate, which returns the element or undefined
find(x => x > 3)                   4
findLast(x => x > 3)               5
find(x => x > 99)                  undefined
findIndex(x => x > 99)             -1
findLastIndex(x => x > 3)          4

-- the boolean predicates
some(x => x > 4)                   true
every(x => x > 0)                  false
some(x => x > 99)                  false
every(x => x > 99)                 false

-- and the empty-array defaults, which are chosen to be useful
[].some(x => true)                 false
[].every(x => false)               true
[].find(x => true)                 undefined
```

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

```js run
// Building arrays: flat, flatMap, from, of, and the constructors that
// do not do what they look like.
const sep = (t) => console.log("\n-- " + t);
const show = (label, v) => console.log(label.padEnd(38), JSON.stringify(v));

sep("flattening");
show("[[1, 2], [3]].flat()", [[1, 2], [3]].flat());
show("[[[1]], [[2]]].flat()", [[[1]], [[2]]].flat());
show("[[[1]], [[2]]].flat(2)", [[[1]], [[2]]].flat(2));
show("[1, [2, [3, [4]]]].flat(Infinity)", [1, [2, [3, [4]]]].flat(Infinity));

sep("flatMap is map then flat, in one pass");
show("[1, 2].map(x => [x, x])", [1, 2].map((x) => [x, x]));
show("[1, 2].flatMap(x => [x, x])", [1, 2].flatMap((x) => [x, x]));
show("[[1, 2], [3]].flatMap(x => x)", [[1, 2], [3]].flatMap((x) => x));

sep("Array.from builds from anything iterable or array-like");
show("Array.from('abc')", Array.from("abc"));
show("Array.from(new Set([1, 1, 2]))", Array.from(new Set([1, 1, 2])));
show("Array.from({ length: 3 }, (_, i) => i * i)", Array.from({ length: 3 }, (_, i) => i * i));
show("Array.from({ 0: 'a', length: 1 })", Array.from({ 0: "a", length: 1 }));

sep("Array.of takes arguments; new Array takes a length");
show("Array.of(3)", Array.of(3));
show("new Array(3)", new Array(3));
show("new Array(3).fill(0)", new Array(3).fill(0));
show("Array(3) is the same as new Array(3)", Array(3));

sep("at() counts from the end, and works on strings too");
show("[1, 2, 3].at(-1)", [1, 2, 3].at(-1));
show("[1, 2, 3].at(0)", [1, 2, 3].at(0));
show("[1, 2, 3].at(9)", [1, 2, 3].at(9));
```

```text

-- flattening
[[1, 2], [3]].flat()                   [1,2,3]
[[[1]], [[2]]].flat()                  [[1],[2]]
[[[1]], [[2]]].flat(2)                 [1,2]
[1, [2, [3, [4]]]].flat(Infinity)      [1,2,3,4]

-- flatMap is map then flat, in one pass
[1, 2].map(x => [x, x])                [[1,1],[2,2]]
[1, 2].flatMap(x => [x, x])            [1,1,2,2]
[[1, 2], [3]].flatMap(x => x)          [1,2,3]

-- Array.from builds from anything iterable or array-like
Array.from('abc')                      ["a","b","c"]
Array.from(new Set([1, 1, 2]))         [1,2]
Array.from({ length: 3 }, (_, i) => i * i) [0,1,4]
Array.from({ 0: 'a', length: 1 })      ["a"]

-- Array.of takes arguments; new Array takes a length
Array.of(3)                            [3]
new Array(3)                           [null,null,null]
new Array(3).fill(0)                   [0,0,0]
Array(3) is the same as new Array(3)   [null,null,null]

-- at() counts from the end, and works on strings too
[1, 2, 3].at(-1)                       3
[1, 2, 3].at(0)                        1
[1, 2, 3].at(9)                        undefined
```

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

```js run
// A sales report built by chaining array methods.  The chain is correct;
// one method in it is not the one the author thought.
const sep = (t) => console.log("\n-- " + t);
const show = (label, v) => console.log(label.padEnd(30), v);

const rows = [
  { region: "north", units: 12, price: 4.5 },
  { region: "south", units: 0, price: 9 },
  { region: "north", units: 3, price: 4.5 },
  { region: "east", units: 7, price: 2 },
];

const revenue = (r) => r.units * r.price;

sep("the chain, read left to right");
const total = rows
  .filter((r) => r.units > 0)
  .map(revenue)
  .reduce((acc, r) => acc + r, 0);
show("total revenue", total.toFixed(2));

sep("grouped by region");
const byRegion = {};
for (const row of rows) {
  byRegion[row.region] = (byRegion[row.region] ?? 0) + revenue(row);
}
show("byRegion", JSON.stringify(byRegion));

sep("now sort the rows for the report");
const sorted = rows.sort((a, b) => revenue(b) - revenue(a));
show("sorted === rows", sorted === rows);
show("sorted order", sorted.map((r) => r.region).join(" "));
show("rows order now", rows.map((r) => r.region).join(" "));

sep("and the grouping above was computed before the sort");
const regrouped = {};
for (const row of rows) {
  regrouped[row.region] = (regrouped[row.region] ?? 0) + revenue(row);
}
show("regrouped", JSON.stringify(regrouped));
show("byRegion is unaffected", JSON.stringify(byRegion));
```

```text

-- the chain, read left to right
total revenue                  81.50

-- grouped by region
byRegion                       {"north":67.5,"south":0,"east":14}

-- now sort the rows for the report
sorted === rows                true
sorted order                   north east north south
rows order now                 north east north south

-- and the grouping above was computed before the sort
regrouped                      {"north":67.5,"east":14,"south":0}
byRegion is unaffected         {"north":67.5,"south":0,"east":14}
```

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

```js run
// The fix: toSorted instead of sort, and one pass instead of three.
const sep = (t) => console.log("\n-- " + t);
const show = (label, v) => console.log(label.padEnd(30), v);

const rows = [
  { region: "north", units: 12, price: 4.5 },
  { region: "south", units: 0, price: 9 },
  { region: "north", units: 3, price: 4.5 },
  { region: "east", units: 7, price: 2 },
];

const revenue = (r) => r.units * r.price;

sep("one pass builds the total and the grouping together");
const { total, byRegion, skipped } = rows.reduce(
  (acc, row) => {
    const r = revenue(row);
    acc.total += r;
    acc.byRegion[row.region] = (acc.byRegion[row.region] ?? 0) + r;
    if (row.units === 0) acc.skipped += 1;
    return acc;
  },
  { total: 0, byRegion: {}, skipped: 0 }
);
show("total revenue", total.toFixed(2));
show("byRegion", JSON.stringify(byRegion));
show("zero-unit rows", skipped);

sep("toSorted leaves the input alone");
const sorted = rows.toSorted((a, b) => revenue(b) - revenue(a));
show("sorted[0].region", sorted[0].region);
show("rows[0].region", rows[0].region);
show("sorted === rows", sorted === rows);

sep("and the original order is still there for anything that needs it");
show("rows in input order", rows.map((r) => r.region).join(" "));
show("sorted order", sorted.map((r) => r.region).join(" "));
```

```text

-- one pass builds the total and the grouping together
total revenue                  81.50
byRegion                       {"north":67.5,"south":0,"east":14}
zero-unit rows                 1

-- toSorted leaves the input alone
sorted[0].region               north
rows[0].region                 north
sorted === rows                false

-- and the original order is still there for anything that needs it
rows in input order            north south north east
sorted order                   north east north south
```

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

```js run
// A hole in an array is not the same as an element holding undefined,
// and the difference shows up in map, forEach and JSON.
const sep = (t) => console.log("\n-- " + t);
const show = (label, v) => console.log(label.padEnd(34), String(v));

const sparse = [1, , 3];

sep("a hole has a length but no element");
show("sparse.length", sparse.length);
show("1 in sparse", 1 in sparse);
show("sparse[1]", sparse[1]);
show("sparse[1] === undefined", sparse[1] === undefined);

sep("the methods disagree about holes");
show("sparse.map(x => x * 2)", JSON.stringify(sparse.map((x) => x * 2)));
show("sparse.filter(() => true)", JSON.stringify(sparse.filter(() => true)));
show("Array.from(sparse)", JSON.stringify(Array.from(sparse)));
show("[...sparse]", JSON.stringify([...sparse]));
show("sparse.flat()", JSON.stringify(sparse.flat()));

sep("delete makes a hole; splice removes the element");
const a = [1, 2, 3];
delete a[1];
show("after delete a[1]", JSON.stringify(a));
show("a.length", a.length);
show("1 in a", 1 in a);

const b = [1, 2, 3];
b.splice(1, 1);
show("after splice(1, 1)", JSON.stringify(b));
show("b.length", b.length);

sep("and an explicit undefined is a real element");
const filled = [1, undefined, 3];
show("1 in filled", 1 in filled);
show("filled.map(x => x * 2)", JSON.stringify(filled.map((x) => x * 2)));
show("filled.filter(() => true)", JSON.stringify(filled.filter(() => true)));

sep("JSON shows null for NaN and for undefined alike, so it is a poor probe");
const text = (arr) => arr.map((v) => String(v)).join(" ");
show("sparse.map(x => x * 2) as text", text(Array.from(sparse.map((x) => x * 2))));
show("filled.map(x => x * 2) as text", text(filled.map((x) => x * 2)));
show("Array.from(sparse) as text", text(Array.from(sparse)));
show("Array.from(filled) as text", text(Array.from(filled)));
```

```text

-- a hole has a length but no element
sparse.length                      3
1 in sparse                        false
sparse[1]                          undefined
sparse[1] === undefined            true

-- the methods disagree about holes
sparse.map(x => x * 2)             [2,null,6]
sparse.filter(() => true)          [1,3]
Array.from(sparse)                 [1,null,3]
[...sparse]                        [1,null,3]
sparse.flat()                      [1,3]

-- delete makes a hole; splice removes the element
after delete a[1]                  [1,null,3]
a.length                           3
1 in a                             false
after splice(1, 1)                 [1,3]
b.length                           2

-- and an explicit undefined is a real element
1 in filled                        true
filled.map(x => x * 2)             [2,null,6]
filled.filter(() => true)          [1,null,3]

-- JSON shows null for NaN and for undefined alike, so it is a poor probe
sparse.map(x => x * 2) as text     2 undefined 6
filled.map(x => x * 2) as text     2 NaN 6
Array.from(sparse) as text         1 undefined 3
Array.from(filled) as text         1 undefined 3
```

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

```ts bad
// A parameter typed `readonly number[]` will accept a mutable array, but the
// body is not allowed to mutate it. The checker rejects the call itself, so
// the mistake is caught at the function, not at some later caller.
function total(values: readonly number[]): number {
  return values.reduce((sum, n) => sum + n, 0);
}

const nums: number[] = [1, 2, 3];
console.log("total(nums)", total(nums));

function broken(values: readonly number[]): void {
  values.push(4);
}
```

```text
Main.ts(12,10): error TS2339: Property 'push' does not exist on type 'readonly number[]'.
```

The parameter is `readonly number[]`, and the body calls `values.push(4)`. The checker rejects the
call with `TS2339`, "Property 'push' does not exist on type `readonly number[]`" — not "you are not
allowed to mutate this" but "this method does not exist here", because a readonly array genuinely has
no mutating methods in its type.

The important detail is what still works: `total(nums)` on the line above compiles and prints `6`. A
mutable array is assignable to a `readonly` parameter, and not the reverse, so marking a parameter
`readonly` costs the caller nothing and buys the function a guarantee. Every function that only reads
an array should say so in its signature.

```ts run
// readonly arrays, and why a function should usually take one.
function total(rows: readonly number[]): number {
  return rows.reduce((acc, n) => acc + n, 0);
}

const plain: number[] = [1, 2, 3];
const frozen: readonly number[] = Object.freeze([4, 5, 6]);

console.log("total(plain)", total(plain));
console.log("total(frozen)", total(frozen));

// A mutable array is assignable to a readonly parameter, and not the reverse.
const doubled = plain.map((n): number => n * 2);
console.log("doubled", doubled.join(" "));

// A tuple has a fixed length, which an array does not.
type Point = [number, number];
function distance([x1, y1]: Point, [x2, y2]: Point): number {
  return Math.hypot(x2 - x1, y2 - y1);
}
console.log("distance", distance([0, 0], [3, 4]));

// And the checker knows the element type of a reduce accumulator.
const words = ["a", "bb", "ccc"];
const lengths = words.map((w): number => w.length);
console.log("lengths", lengths.join(" "));
```

```text
total(plain) 6
total(frozen) 15
doubled 2 4 6
distance 5
lengths 1 2 3
```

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

```js run
// Exercise 1: which methods change the array, and which return a new one.
const sep = (t) => console.log("\n-- " + t);

const MUTATING = ["push", "pop", "shift", "unshift", "splice", "sort", "reverse", "fill", "copyWithin"];
const COPYING = ["toSorted", "toReversed", "with", "slice", "concat", "map", "filter", "flat", "flatMap"];

sep("the same call, observed on the original");
for (const name of ["push", "sort", "reverse", "splice", "toSorted", "toReversed", "with", "slice"]) {
  const a = [3, 1, 2];
  const before = JSON.stringify(a);
  if (name === "push") a.push(9);
  else if (name === "sort") a.sort();
  else if (name === "reverse") a.reverse();
  else if (name === "splice") a.splice(1, 1);
  else if (name === "toSorted") a.toSorted();
  else if (name === "toReversed") a.toReversed();
  else if (name === "with") a.with(0, 9);
  else if (name === "slice") a.slice(0, 2);
  const after = JSON.stringify(a);
  console.log(name.padEnd(12), before, "->", after, before === after ? "unchanged" : "MUTATED");
}

sep("so the classification can be checked rather than remembered");
console.log("mutating list", MUTATING.length, "names");
console.log("copying list ", COPYING.length, "names");
console.log("every copying name is read-only here:", COPYING.every((n) => typeof Array.prototype[n] === "function"));
```

```text

-- the same call, observed on the original
push         [3,1,2] -> [3,1,2,9] MUTATED
sort         [3,1,2] -> [1,2,3] MUTATED
reverse      [3,1,2] -> [2,1,3] MUTATED
splice       [3,1,2] -> [3,2] MUTATED
toSorted     [3,1,2] -> [3,1,2] unchanged
toReversed   [3,1,2] -> [3,1,2] unchanged
with         [3,1,2] -> [3,1,2] unchanged
slice        [3,1,2] -> [3,1,2] unchanged

-- so the classification can be checked rather than remembered
mutating list 9 names
copying list  9 names
every copying name is read-only here: true
```

`push`, `sort`, `reverse` and `splice` all report `MUTATED`; `toSorted`, `toReversed`, `with` and
`slice` all report `unchanged`. The two lists are nine names each, and the ones people get wrong are
`sort` — because a sorted array *looks* like a new array — and `splice`, which both removes and
inserts and returns the removed elements rather than the array.

`fill` and `copyWithin` are in the mutating list and were not in this test; the name is the only
warning they give. The reliable test is the one this program uses: copy, call, compare.
:::

:::solution Exercise 2
Three jobs, one method.

```js run
// Exercise 2: reduce is not just a sum.  The same method builds a
// grouping, a maximum and a count.
const sep = (t) => console.log("\n-- " + t);

const rows = [
  { region: "north", units: 12 },
  { region: "south", units: 0 },
  { region: "north", units: 3 },
  { region: "east", units: 7 },
];

sep("group by a key");
const byRegion = rows.reduce((acc, r) => {
  (acc[r.region] ??= []).push(r.units);
  return acc;
}, {});
console.log("byRegion   ", JSON.stringify(byRegion));

sep("sum into the grouping in the same pass");
const totals = rows.reduce((acc, r) => {
  acc[r.region] = (acc[r.region] ?? 0) + r.units;
  return acc;
}, {});
console.log("totals     ", JSON.stringify(totals));

sep("a maximum needs an explicit seed, or the empty case throws");
const max = rows.reduce((best, r) => (r.units > best ? r.units : best), -Infinity);
console.log("max        ", max);
console.log("max of []  ", [].reduce((b, n) => (n > b ? n : b), -Infinity));
try {
  [].reduce((b, n) => (n > b ? n : b));
} catch (err) {
  console.log("without a seed", `${err.constructor.name}: ${err.message}`);
}

sep("and a count is a reduce with a predicate");
const zero = rows.reduce((n, r) => n + (r.units === 0 ? 1 : 0), 0);
console.log("zero rows  ", zero);

sep("the shape to avoid: reduce that mutates its accumulator argument");
const bad = rows.reduce((acc, r) => {
  acc.push(r.units);
  return acc;
}, []);
console.log("a fresh seed is safe", JSON.stringify(bad));
```

```text

-- group by a key
byRegion    {"north":[12,3],"south":[0],"east":[7]}

-- sum into the grouping in the same pass
totals      {"north":15,"south":0,"east":7}

-- a maximum needs an explicit seed, or the empty case throws
max         12
max of []   -Infinity
without a seed TypeError: Reduce of empty array with no initial value

-- and a count is a reduce with a predicate
zero rows   1

-- the shape to avoid: reduce that mutates its accumulator argument
a fresh seed is safe [12,0,3,7]
```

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

```js run
// Exercise 3: a comparator for numbers, one for strings, and one for a
// record with two keys where the tie-break is the point.
const sep = (t) => console.log("\n-- " + t);

const nums = [10, 9, 100, 1, 9];

sep("the default comparison is on the string form");
console.log("default      ", [...nums].sort().join(" "));
console.log("numeric      ", [...nums].sort((a, b) => a - b).join(" "));
console.log("descending   ", [...nums].sort((a, b) => b - a).join(" "));

sep("localeCompare is the comparator for text");
const words = ["b", "A", "a", "B", "ä"];
console.log("default      ", [...words].sort().join(" "));
console.log("localeCompare", [...words].sort((a, b) => a.localeCompare(b)).join(" "));
console.log("so use a key extractor when the case should not matter");
console.log("by lowercased", [...words].sort((a, b) => a.toLowerCase().localeCompare(b.toLowerCase())).join(" "));

sep("a two-key comparator, and the tie-break is why it exists");
const people = [
  { name: "Cid", age: 36 },
  { name: "Ada", age: 36 },
  { name: "Bob", age: 25 },
];
const byAgeThenName = (a, b) => a.age - b.age || a.name.localeCompare(b.name);
console.log("age, then name", people.map((p) => `${p.name}:${p.age}`).sort().join(" "));
const sorted = [...people].sort(byAgeThenName);
console.log("byAgeThenName ", sorted.map((p) => `${p.name}:${p.age}`).join(" "));
console.log("without a tie-break, the order of equals is whatever the engine did");
console.log("age only      ", [...people].sort((a, b) => a.age - b.age).map((p) => p.name).join(" "));
```

```text

-- the default comparison is on the string form
default       1 10 100 9 9
numeric       1 9 9 10 100
descending    100 10 9 9 1

-- localeCompare is the comparator for text
default       A B a b ä
localeCompare a A ä b B
so use a key extractor when the case should not matter
by lowercased A a ä b B

-- a two-key comparator, and the tie-break is why it exists
age, then name Ada:36 Bob:25 Cid:36
byAgeThenName  Bob:25 Ada:36 Cid:36
without a tie-break, the order of equals is whatever the engine did
age only       Bob Cid Ada
```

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

```js run
// Exercise 4: find returns the element or undefined, and the caller has
// to decide what "not found" means.
const sep = (t) => console.log("\n-- " + t);

const users = [
  { id: 1, name: "Ada", active: true },
  { id: 2, name: "Bob", active: false },
  { id: 3, name: "Cid", active: true },
];

sep("find gives the element, findIndex gives the position");
console.log("find active      ", JSON.stringify(users.find((u) => u.active)));
console.log("findIndex active ", users.findIndex((u) => u.active));
console.log("find inactive    ", JSON.stringify(users.find((u) => !u.active)));
console.log("find missing     ", String(users.find((u) => u.id === 99)));

sep("the not-found value is undefined, which is also a legal absence");
const found = users.find((u) => u.id === 99);
console.log("typeof found     ", typeof found);
console.log("found?.name      ", String(found?.name));
console.log("the caller must decide: throw, default, or propagate");
function requireUser(id) {
  const u = users.find((x) => x.id === id);
  if (u === undefined) throw new Error(`no user ${id}`);
  return u;
}
try {
  requireUser(99);
} catch (err) {
  console.log("requireUser(99)  ", `${err.constructor.name}: ${err.message}`);
}
console.log("requireUser(1)   ", requireUser(1).name);

sep("filter is the version that returns all of them, including none");
console.log("filter active    ", users.filter((u) => u.active).map((u) => u.name).join(" "));
console.log("filter none      ", JSON.stringify(users.filter((u) => u.id === 99)));

sep("and the boolean predicates answer a different question");
console.log("some active      ", users.some((u) => u.active));
console.log("every active     ", users.every((u) => u.active));
console.log("some on []       ", [].some(() => true));
console.log("every on []      ", [].every(() => false));
```

```text

-- find gives the element, findIndex gives the position
find active       {"id":1,"name":"Ada","active":true}
findIndex active  0
find inactive     {"id":2,"name":"Bob","active":false}
find missing      undefined

-- the not-found value is undefined, which is also a legal absence
typeof found      undefined
found?.name       undefined
the caller must decide: throw, default, or propagate
requireUser(99)   Error: no user 99
requireUser(1)    Ada

-- filter is the version that returns all of them, including none
filter active     Ada Cid
filter none       []

-- and the boolean predicates answer a different question
some active       true
every active      false
some on []        false
every on []       true
```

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

```js run
// Exercise 5: flatten a nested structure, then dedupe it, then decide
// what "the same element" means.
const sep = (t) => console.log("\n-- " + t);

const nested = [1, [2, [3, [4, 4]]], [[2]], 1];

sep("flat with a depth, and flat with no limit");
console.log("flat()        ", JSON.stringify(nested.flat()));
console.log("flat(2)       ", JSON.stringify(nested.flat(2)));
console.log("flat(Infinity)", JSON.stringify(nested.flat(Infinity)));

sep("dedupe with a Set, which is the one-liner");
const flat = nested.flat(Infinity);
console.log("flat          ", JSON.stringify(flat));
console.log("[...new Set]  ", JSON.stringify([...new Set(flat)]));
console.log("lengths       ", flat.length, "->", new Set(flat).size);

sep("a Set uses SameValueZero, so the edge cases are the interesting ones");
console.log("new Set([NaN, NaN]).size", new Set([NaN, NaN]).size, "(NaN is one value)");
console.log("new Set([0, -0]).size   ", new Set([0, -0]).size, "(0 and -0 are one value)");
console.log("new Set([[1], [1]]).size", new Set([[1], [1]]).size, "(two different arrays)");

sep("so deduping objects needs a key, and the key is a design decision");
const records = [{ id: 1, n: "a" }, { id: 1, n: "b" }, { id: 2, n: "c" }];
const byId = [...new Map(records.map((r) => [r.id, r])).values()];
console.log("by id, last wins ", JSON.stringify(byId));
const firstWins = [];
const seen = new Set();
for (const r of records) {
  if (seen.has(r.id)) continue;
  seen.add(r.id);
  firstWins.push(r);
}
console.log("by id, first wins", JSON.stringify(firstWins));

sep("and flatMap is map plus a one-level flat, in a single pass");
console.log("[1,2].flatMap(x => [x, x])", JSON.stringify([1, 2].flatMap((x) => [x, x])));
console.log("with an empty array it drops the element", JSON.stringify([1, 2, 3].flatMap((x) => (x === 2 ? [] : [x]))));
```

```text

-- flat with a depth, and flat with no limit
flat()         [1,2,[3,[4,4]],[2],1]
flat(2)        [1,2,3,[4,4],2,1]
flat(Infinity) [1,2,3,4,4,2,1]

-- dedupe with a Set, which is the one-liner
flat           [1,2,3,4,4,2,1]
[...new Set]   [1,2,3,4]
lengths        7 -> 4

-- a Set uses SameValueZero, so the edge cases are the interesting ones
new Set([NaN, NaN]).size 1 (NaN is one value)
new Set([0, -0]).size    1 (0 and -0 are one value)
new Set([[1], [1]]).size 2 (two different arrays)

-- so deduping objects needs a key, and the key is a design decision
by id, last wins  [{"id":1,"n":"b"},{"id":2,"n":"c"}]
by id, first wins [{"id":1,"n":"a"},{"id":2,"n":"c"}]

-- and flatMap is map plus a one-level flat, in a single pass
[1,2].flatMap(x => [x, x]) [1,1,2,2]
with an empty array it drops the element [1,3]
```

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
