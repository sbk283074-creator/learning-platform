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

```js run
// The complete list of falsy values.  There are exactly eight, and no
// object is among them -- not even an empty one.
const falsy = [
  ["false", false],
  ["0", 0],
  ["-0", -0],
  ["0n", 0n],
  ['""', ""],
  ["null", null],
  ["undefined", undefined],
  ["NaN", NaN],
];

for (const [label, value] of falsy) {
  console.log(`Boolean(${label})`.padEnd(20), Boolean(value));
}
console.log("how many".padEnd(20), falsy.length);
```

```text
Boolean(false)       false
Boolean(0)           false
Boolean(-0)          false
Boolean(0n)          false
Boolean("")          false
Boolean(null)        false
Boolean(undefined)   false
Boolean(NaN)         false
how many             8
```

Eight values. It is short enough to memorise, and it is the whole rule: `false`, `0`, `-0`, `0n`, `""`,
`null`, `undefined`, `NaN`. Everything else in the language is truthy — which is why the next block is
longer than this one.

## Everything else is truthy

```js run
// Everything not on the previous list is truthy, including values people
// expect to be false.
const truthy = [
  ["[]", []],
  ["{}", {}],
  ['"0"', "0"],
  ['" "', " "],
  ['"false"', "false"],
  ["-1", -1],
  ["Infinity", Infinity],
  ["new Boolean(false)", new Boolean(false)],
  ["() => {}", () => {}],
  ['Symbol("x")', Symbol("x")],
];

for (const [label, value] of truthy) {
  console.log(`Boolean(${label})`.padEnd(28), Boolean(value));
}
```

```text
Boolean([])                  true
Boolean({})                  true
Boolean("0")                 true
Boolean(" ")                 true
Boolean("false")             true
Boolean(-1)                  true
Boolean(Infinity)            true
Boolean(new Boolean(false))  true
Boolean(() => {})            true
Boolean(Symbol("x"))         true
```

Two of these facts bite hardest. An empty array and an empty object are truthy, so `if (items)` is
`true` for `[]` — the correct emptiness test is `items.length === 0`. And `"0"` and `" "` are truthy, so
text is truthy whenever it is non-empty, whatever it says. Every value from a form, a query string, a
file or an environment variable is text, and all of it is truthy except `""`.

`new Boolean(false)` is an *object* wrapping `false`, and every object is truthy — so the wrapper is
truthy even though the value it wraps is not, which is a good reason never to construct one.

## Abstract equality

`==` is not "equals". It is "equals after coercion", where the coercion is a specification algorithm
with its own order of operations. The table is the shortest honest way to know it.

```js run
// The abstract equality algorithm, exercised.  Every row is a real
// comparison, not a description of one.
const rows = [
  ["null == undefined", null == undefined],
  ["null == 0", null == 0],
  ["undefined == 0", undefined == 0],
  ["null == false", null == false],
  ['0 == ""', 0 == ""],
  ['0 == "0"', 0 == "0"],
  ['"" == "0"', "" == "0"],
  ['false == "0"', false == "0"],
  ['false == "false"', false == "false"],
  ['"1" == 1', "1" == 1],
  ['" 1 " == 1', " 1 " == 1],
  ['"1e2" == 100', "1e2" == 100],
  ['"abc" == 0', "abc" == 0],
  ["[] == false", [] == false],
  ["[1] == 1", [1] == 1],
  ["[null] == 0", [null] == 0],
  ["[] == ![]", [] == ![]],
  ["NaN == NaN", NaN == NaN],
];

for (const [label, value] of rows) {
  console.log(label.padEnd(20), value);
}
```

```text
null == undefined    true
null == 0            false
undefined == 0       false
null == false        false
0 == ""              true
0 == "0"             true
"" == "0"            false
false == "0"         true
false == "false"     false
"1" == 1             true
" 1 " == 1           true
"1e2" == 100         true
"abc" == 0           false
[] == false          true
[1] == 1             true
[null] == 0          true
[] == ![]            true
NaN == NaN           false
```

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

```js run
// === and Object.is agree on everything except NaN and -0.  Those two
// exceptions are the entire difference between them.
const rows = [
  ["NaN === NaN", NaN === NaN],
  ["Object.is(NaN, NaN)", Object.is(NaN, NaN)],
  ["0 === -0", 0 === -0],
  ["Object.is(0, -0)", Object.is(0, -0)],
  ["1 / 0", 1 / 0],
  ["1 / -0", 1 / -0],
];

for (const [label, value] of rows) {
  console.log(label.padEnd(22), String(value));
}
```

```text
NaN === NaN            false
Object.is(NaN, NaN)    true
0 === -0               true
Object.is(0, -0)       false
1 / 0                  Infinity
1 / -0                 -Infinity
```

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

```js run
// === and the rule that Map, Set and includes use are not the same rule.
// The difference is visible only for NaN and for -0.
const rows = [
  ["[NaN].indexOf(NaN)", [NaN].indexOf(NaN)],
  ["[NaN].includes(NaN)", [NaN].includes(NaN)],
  ["new Set([NaN]).has(NaN)", new Set([NaN]).has(NaN)],
  ["new Map([[NaN, 1]]).get(NaN)", new Map([[NaN, 1]]).get(NaN)],
  ["new Set([-0]).has(0)", new Set([-0]).has(0)],
  ["[0].indexOf(-0)", [0].indexOf(-0)],
];

for (const [label, value] of rows) {
  console.log(label.padEnd(30), value);
}
```

```text
[NaN].indexOf(NaN)             -1
[NaN].includes(NaN)            true
new Set([NaN]).has(NaN)        true
new Map([[NaN, 1]]).get(NaN)   1
new Set([-0]).has(0)           true
[0].indexOf(-0)                0
```

`indexOf` uses `===`, so it cannot find the `NaN` and returns `-1`; `includes` uses the other rule and
finds it. Same array, same argument, two answers — and the only way to know which you get is to know
which method you called. The last rows show the `-0` half of the same rule.

## The one comparison `==` gets right

Given the table above, the sensible rule is "use `===`, except here".

```js run
// The one comparison where == is the right tool: it is true for exactly
// null and undefined, and for nothing else -- not even for 0 or "".
function describe(value) {
  if (value == null) return "absent";
  if (typeof value === "string") return `text, length ${value.length}`;
  return `present: ${String(value)}`;
}

const cases = [
  ["null", null],
  ["undefined", undefined],
  ['""', ""],
  ["0", 0],
  ["NaN", NaN],
  ["false", false],
];

for (const [label, value] of cases) {
  console.log(label.padEnd(14), "->", describe(value));
}
console.log("(no argument)".padEnd(14), "->", describe());

console.log("null === undefined".padEnd(24), null === undefined);
console.log("null == undefined".padEnd(24), null == undefined);
```

```text
null           -> absent
undefined      -> absent
""             -> text, length 0
0              -> present: 0
NaN            -> present: NaN
false          -> present: false
(no argument)  -> absent
null === undefined       false
null == undefined        true
```

`value == null` is `true` for `null` and for `undefined` and for nothing else — not for `0`, not for
`""`, not for `NaN`, not for `false`. That makes it the idiomatic test for "the caller did not supply
this", and it is shorter and harder to get wrong than `value === null || value === undefined`. The
final two lines show why the obvious alternative fails: `null === undefined` is `false`, so a test
written as `=== undefined` silently misses `null`, and a function with an omitted argument passes
`undefined` while a function with an explicit `null` passes `null`. `== null` catches both.

Use it deliberately, and put the comment beside it saying why. It is the one place `==` earns its keep.

## Where strictness hides: `switch`

`switch` looks like it might use `==`, because it feels like a chain of `if`. It uses `===`.

```js run
// switch compares its cases with ===, not with ==.  That difference is
// visible in exactly one place here: `true`.
function kind(value) {
  switch (value) {
    case 1:
      return "number 1";
    case "1":
      return "string 1";
    default:
      return "neither";
  }
}

for (const value of [1, "1", true, 1.0]) {
  console.log(JSON.stringify(value).padEnd(10), "->", kind(value));
}
console.log("true == 1".padEnd(10), "->", true == 1);
console.log("true === 1".padEnd(10), "->", true === 1);
```

```text
1          -> number 1
"1"        -> string 1
true       -> neither
1          -> number 1
true == 1  -> true
true === 1 -> false
```

Three of the four lines are the normal case: `1` matches `case 1`, `"1"` matches `case "1"`, and `1.0`
is the same value as `1`. The fourth is the point. `true` matches *neither* case, and falls through to
`default`, even though `true == 1` is `true`. A `switch` that receives a boolean where it expected a
number will not coerce; it takes the branch nobody tested.

The last pair states the rule once: `true == 1` is `true` and `true === 1` is `false`. Where `==` and
`===` disagree, the difference is a coercion — and a coercion is where intent and behaviour part
company.

## A falsy value in a cache

Truthiness shows up outside `if` too, wherever a value doubles as a signal.

```js run
// A memo that caches a falsy result.  The bug is invisible until the
// cached value is 0, and then the cache silently stops working for it.
const cache = new Map();
let computed = 0;

function wordCount(text) {
  if (cache.get(text)) {
    return cache.get(text);
  }
  computed += 1;
  const n = text.trim().split(/\s+/).filter(Boolean).length;
  cache.set(text, n);
  return n;
}

for (const text of ["one two", "   ", "one two", "   "]) {
  console.log(JSON.stringify(text).padEnd(12), "->", wordCount(text),
              "  computed so far:", computed);
}
console.log("entries in cache".padEnd(26), cache.size);
console.log("cache.get('   ')".padEnd(26), cache.get("   "));
console.log("cache.has('   ')".padEnd(26), cache.has("   "));
```

```text
"one two"    -> 2   computed so far: 1
"   "        -> 0   computed so far: 2
"one two"    -> 2   computed so far: 2
"   "        -> 0   computed so far: 3
entries in cache           2
cache.get('   ')           0
cache.has('   ')           true
```

The logic is one line: if the cache has an answer, return it. The first call computes `2` and caches
it; the second caches `0`; the third hits the cache and returns without recomputing, so `computed` stays
at `2`. The fourth asks for `"   "` again and `computed` goes to `3` — the cached `0` was falsy, so a
real answer was treated as a miss.

The fix is `cache.has(text)` instead of `cache.get(text)`, because "is there an entry" and "is the entry
truthy" are different questions. Anywhere a `Map` or object stores a value that can be `0`, `""`,
`false` or `NaN`, `get` cannot be an existence test. The same mistake appears as `if (results[key])` on
an object; there the fix is `Object.hasOwn(results, key)`.

## The `-1` problem, again

```js run
// Chapter 4 met this bug.  Here is the reason it happens: -1 is not a
// missing value, it is a number, and every number except zero is truthy.
const path = "/api/v1/users/42";
const at = path.indexOf("admin");

console.log("indexOf".padEnd(22), at);
console.log("Boolean(at)".padEnd(22), Boolean(at));
console.log("includes".padEnd(22), path.includes("admin"));

if (at) {
  console.log("the admin branch runs");
}
```

```text
indexOf                -1
Boolean(at)            true
includes               false
the admin branch runs
```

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

```js run
// The conversions that the == table is built out of.  Number() on an
// object goes through its string form first, which is why [] behaves
// like "" and [7] behaves like "7".
const rows = [
  ['Number("")', Number("")],
  ['Number(" ")', Number(" ")],
  ['Number("0x10")', Number("0x10")],
  ['Number("12px")', Number("12px")],
  ["Number(null)", Number(null)],
  ["Number(undefined)", Number(undefined)],
  ["Number([])", Number([])],
  ["Number([7])", Number([7])],
  ["Number([1,2])", Number([1, 2])],
  ["String([])", JSON.stringify(String([]))],
  ["String([1,2])", JSON.stringify(String([1, 2]))],
  ["String({})", JSON.stringify(String({}))],
];

for (const [label, value] of rows) {
  console.log(label.padEnd(20), String(value));
}
```

```text
Number("")           0
Number(" ")          0
Number("0x10")       16
Number("12px")       NaN
Number(null)         0
Number(undefined)    NaN
Number([])           0
Number([7])          7
Number([1,2])        NaN
String([])           ""
String([1,2])        "1,2"
String({})           "[object Object]"
```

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

```ts bad
// `raw` is text, because input is always text.  The checker refuses to
// compare it to a number -- and it refuses the same way whether the
// operator is === or ==.
const raw: string = process.argv[2] ?? "1";

console.log(raw === 1);
console.log(raw == 1);
```

```text
Main.ts(6,13): error TS2367: This comparison appears to be unintentional because the types 'string' and 'number' have no overlap.
Main.ts(7,13): error TS2367: This comparison appears to be unintentional because the types 'string' and 'number' have no overlap.
```

`raw` is a `string`, because input is always text, and the checker refuses to compare it to a `number`:
`TS2367`, "the types 'string' and 'number' have no overlap". It reports this for **both** operators,
`===` and `==`, with the identical message. The checker is not enforcing `===`; it is enforcing that
the two sides *could* be equal, and in its model a `string` and a `number` cannot be.

That model is narrower than the runtime's. `"1" == 1` is `true` at runtime, as the table above shows,
and the checker rejects the comparison anyway — refusing code that would have worked, in order to catch
the mistake that is almost always there: a missing `Number(raw)`.

What it cannot do is the other half.

```ts run
// The same truthiness bug, in TypeScript, with every strict flag on.
// The checker has nothing to say about it.
const env = {
  FEATURE_NEW_UI: "false",
  DEBUG: "false",
};

console.log("newUi", Boolean(env.FEATURE_NEW_UI));
console.log("debug", Boolean(env.DEBUG));
```

```text
newUi true
debug true
```

This is the scenario's bug, in TypeScript, with every strict flag on. It compiles, it runs, and it
prints `true` twice — a non-empty string is a perfectly valid condition as far as the type system is
concerned. `string` is the right type for `"false"`; the mistake is about the *value*, not the type.

The division of labour is familiar by now. Types catch the wrong kind of value, and they are excellent
at it; they say nothing about the wrong value of the right kind.

:::scenario The flag that was off and turned itself on
A service reads its configuration from a `.env` file. Every value in that file is text — there are no
booleans and no numbers in an environment, only their spellings. The obvious loader keeps the strings
and tests them directly.

```js run
// A .env file read into strings.  Every value is text -- including the
// ones that look like booleans and the one that looks like a number.
const raw = {
  FEATURE_NEW_UI: "false",
  FEATURE_BETA: "true",
  DEBUG: "false",
  MAX_UPLOAD_MB: "25",
};

// The obvious loader: keep the values as they are and test them directly.
function report(label, actual, wanted) {
  const mark = actual === wanted ? "ok   " : "WRONG";
  console.log(mark, label.padEnd(16), String(actual).padEnd(6), "wanted " + wanted);
}

report("new UI", Boolean(raw.FEATURE_NEW_UI), false);
report("beta", Boolean(raw.FEATURE_BETA), true);
report("debug", Boolean(raw.DEBUG), false);
report("cap is 25 MB", raw.MAX_UPLOAD_MB === 25, true);
report("cap over 10 MB", raw.MAX_UPLOAD_MB > 10, true);
```

```text
WRONG new UI           true   wanted false
ok    beta             true   wanted true
WRONG debug            true   wanted false
WRONG cap is 25 MB     false  wanted true
ok    cap over 10 MB   true   wanted true
```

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

```js run
// The fix: convert once, at the boundary, and refuse anything you do not
// understand.  Past this function the rest of the program never sees text.
function parseBool(name, value) {
  if (value === "true") return true;
  if (value === "false") return false;
  throw new Error(`${name}: expected "true" or "false", got ${JSON.stringify(value)}`);
}

function parseNumber(name, value, min, max) {
  if (value.trim() === "") throw new Error(`${name}: empty`);
  const n = Number(value);
  if (!Number.isFinite(n)) throw new Error(`${name}: not a number: ${JSON.stringify(value)}`);
  if (n < min || n > max) throw new Error(`${name}: ${n} is outside ${min}..${max}`);
  return n;
}

const raw = {
  FEATURE_NEW_UI: "false",
  FEATURE_BETA: "true",
  DEBUG: "false",
  MAX_UPLOAD_MB: "25",
};

const config = {
  newUi: parseBool("FEATURE_NEW_UI", raw.FEATURE_NEW_UI),
  beta: parseBool("FEATURE_BETA", raw.FEATURE_BETA),
  debug: parseBool("DEBUG", raw.DEBUG),
  maxUploadMb: parseNumber("MAX_UPLOAD_MB", raw.MAX_UPLOAD_MB, 1, 500),
};

console.log("newUi".padEnd(14), config.newUi);
console.log("beta".padEnd(14), config.beta);
console.log("debug".padEnd(14), config.debug);
console.log("maxUploadMb".padEnd(14), config.maxUploadMb);

// And the boundary now rejects the values the old code accepted in silence.
for (const bad of ["0", "yes", ""]) {
  try {
    parseBool("DEBUG", bad);
  } catch (err) {
    console.log("rejected".padEnd(14), err.message);
  }
}
```

```text
newUi          false
beta           true
debug          false
maxUploadMb    25
rejected       DEBUG: expected "true" or "false", got "0"
rejected       DEBUG: expected "true" or "false", got "yes"
rejected       DEBUG: expected "true" or "false", got ""
```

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

```js run
// An id from a query string or a path segment is always text, and a
// missing one is the empty string rather than undefined.
function findUser(id) {
  if (id == 0) {
    return { name: "root", role: "admin" };
  }
  return { name: `user ${id}`, role: "member" };
}

const label = (v) => JSON.stringify(v) ?? "undefined";
for (const id of ["", "0", "42", null, undefined]) {
  const user = findUser(id);
  console.log(label(id).padEnd(12), "->", user.name, `(${user.role})`);
}
```

```text
""           -> root (admin)
"0"          -> root (admin)
"42"         -> user 42 (member)
null         -> user null (member)
undefined    -> user undefined (member)
```

`findUser("")` returns the admin record. The test was `id == 0`, and `"" == 0` is `true` — the table's
third group, applied to the one input an attacker controls most easily. Dropping the `?id=` parameter
is enough to request record zero, which in a great many schemas is the first user or the system account.

Note which inputs are safe, because it is not the ones you would guess: `null == 0` and `undefined == 0`
are both `false`, so an id that is genuinely absent is handled correctly. It is the empty *string* — the
value a URL parser actually produces — that walks through the door.

The fix is to stop comparing text to a number. Parse the id, check that the parse succeeded, and
compare the result:

```js run
// The fix for the pitfall: parse the id, then compare two numbers.
function findUser(id) {
  if (typeof id !== "string") {
    throw new Error(`invalid id: ${JSON.stringify(id) ?? "undefined"}`);
  }
  const n = Number(id);
  if (id.trim() === "" || !Number.isSafeInteger(n)) {
    throw new Error(`invalid id: ${JSON.stringify(id)}`);
  }
  if (n === 0) return { name: "root", role: "admin" };
  return { name: `user ${n}`, role: "member" };
}

const label = (v) => JSON.stringify(v) ?? "undefined";
for (const id of ["", "0", "42", "12px", null, undefined]) {
  try {
    const user = findUser(id);
    console.log(label(id).padEnd(12), "->", user.name, `(${user.role})`);
  } catch (err) {
    console.log(label(id).padEnd(12), "-> rejected:", err.message);
  }
}
```

```text
""           -> rejected: invalid id: ""
"0"          -> root (admin)
"42"         -> user 42 (member)
"12px"       -> rejected: invalid id: "12px"
null         -> rejected: invalid id: null
undefined    -> rejected: invalid id: undefined
```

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

```js run
// Exercise 1: check the predictions rather than trusting them.
function check(label, value, expected) {
  const actual = Boolean(value);
  console.log(actual === expected ? "ok   " : "WRONG", label.padEnd(10), actual);
}

check("0", 0, false);
check("-0", -0, false);
check("0n", 0n, false);
check('""', "", false);
check("NaN", NaN, false);
check("null", null, false);
check('"0"', "0", true);
check('" "', " ", true);
check("[]", [], true);
check("{}", {}, true);
```

```text
ok    0          false
ok    -0         false
ok    0n         false
ok    ""         false
ok    NaN        false
ok    null       false
ok    "0"        true
ok    " "        true
ok    []         true
ok    {}         true
```

`[]` and `{}` are objects, and every object is truthy, empty or not. `"0"` and `" "` are non-empty
strings. `-1` is a number, and the only falsy numbers are `0`, `-0` and `NaN`. The `0n` row is the one
people forget.
:::

:::solution Exercise 2
`indexOf` returns `-1` for "not found", and `-1` is truthy, so the branch runs exactly when the test
should fail.

```js run
// Exercise 2: two correct spellings, and the bug for contrast.
const path = "/api/v1/users/42";

console.log("indexOf".padEnd(12), path.indexOf("/admin"));
console.log("form A".padEnd(12), path.indexOf("/admin") >= 0);
console.log("form B".padEnd(12), path.includes("/admin"));
console.log("the bug".padEnd(12), Boolean(path.indexOf("/admin")));
```

```text
indexOf      -1
form A       false
form B       false
the bug      true
```

Both correct forms print `false` here, because the path really does not contain `/admin` — which is
precisely the case the buggy version gets wrong. `includes` reads better and is the one to write;
`indexOf(...) >= 0` is what you use when you need the position anyway. The rule generalises to every
sentinel-returning API: compare against the sentinel explicitly, or use the boolean-returning variant.
:::

:::solution Exercise 3
One test for both absent values.

```js run
// Exercise 3: one test for both absent values.
const isPresent = (x) => x != null;

const cases = [
  ["null", null],
  ["undefined", undefined],
  ["0", 0],
  ['""', ""],
  ["false", false],
  ["NaN", NaN],
];

for (const [label, value] of cases) {
  console.log(label.padEnd(12), isPresent(value));
}

console.log("null === undefined".padEnd(22), null === undefined);
console.log("null === null".padEnd(22), null === null);
```

```text
null         false
undefined    false
0            true
""           true
false        true
NaN          true
null === undefined     false
null === null          true
```

`isPresent` is `false` for `null` and `undefined` and `true` for everything else — including `0`, `""`,
`false` and `NaN`, which is what "present" should mean. The last two lines are why the exercise exists:
`null === undefined` is `false`, so a helper written with `=== undefined` would report `null` as
present.
:::

:::solution Exercise 4
Follow the coercions in order.

```js run
// Exercise 4: [] == ![] unwound one step at a time.
console.log("![]".padEnd(16), ![]);
console.log("[] == false".padEnd(16), [] == false);
console.log("String([])".padEnd(16), JSON.stringify(String([])));
console.log("Number([])".padEnd(16), Number([]));
console.log("Number(false)".padEnd(16), Number(false));
console.log("[] == 0".padEnd(16), [] == 0);
console.log("[] == ![]".padEnd(16), [] == ![]);
```

```text
![]              false
[] == false      true
String([])       ""
Number([])       0
Number(false)    0
[] == 0          true
[] == ![]        true
```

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

```js run
// Exercise 5: a flag parser that refuses anything it does not recognise.
function parseFlag(name, value) {
  if (value === "true") return true;
  if (value === "false") return false;
  throw new Error(`${name}: expected "true" or "false", got ${JSON.stringify(value)}`);
}

for (const value of ["true", "false", "0", "1", ""]) {
  try {
    console.log(JSON.stringify(value).padEnd(10), "->", parseFlag("DEBUG", value));
  } catch (err) {
    console.log(JSON.stringify(value).padEnd(10), "-> rejected:", err.message);
  }
}
```

```text
"true"     -> true
"false"    -> false
"0"        -> rejected: DEBUG: expected "true" or "false", got "0"
"1"        -> rejected: DEBUG: expected "true" or "false", got "1"
""         -> rejected: DEBUG: expected "true" or "false", got ""
```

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
