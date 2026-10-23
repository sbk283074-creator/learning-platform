---
chapter: 2
part: 1
title: Values and Types
summary: The seven primitives, the one structural type, why null and undefined are not the same thing, and the difference between copying a value and sharing an object — the distinction behind most bugs you will meet.
minutes: 50
tags: [types, typeof, null, undefined, references, const]
---

Every value in JavaScript belongs to exactly one type, and there are only nine of them. That is a
smaller number than most languages, and the smallness is a design position rather than an oversight:
JavaScript was built to be embedded in a browser and to be learnable in an afternoon. The cost of that
decision is that several of the nine behave in ways that surprise people who arrive from elsewhere,
and two of them — `null` and `undefined` — look interchangeable until the moment they are not. This
chapter is about getting those facts straight before they cost you an afternoon.

## Seven primitives, and one structural type

A **primitive** is a value that is not an object: it has no properties of its own, it cannot be
mutated, and it is copied wholesale whenever it is assigned. JavaScript has seven of them.

```js run
const primitives = [
  ["string", "text"],
  ["number", 42],
  ["bigint", 42n],
  ["boolean", true],
  ["undefined", undefined],
  ["symbol", Symbol("tag")],
  ["null", null],
];

for (const [name, value] of primitives) {
  console.log(`${name.padEnd(10)} typeof ${typeof value}`);
}
```

```text
string     typeof string
number     typeof number
bigint     typeof bigint
boolean    typeof boolean
undefined  typeof undefined
symbol     typeof symbol
null       typeof object
```

Read the last line again. `typeof null` is `"object"`, and `null` is not an object. This is the bug
from Chapter 1, and it is the reason the table above is worth printing rather than describing: the
language's own reporting function lies about one of its nine types, and you have to remember which.

Everything that is not a primitive is an **object** — including arrays, functions, dates, regular
expressions and maps. There is no `typeof` result for "array", which is why `Array.isArray` exists as a
separate function. `typeof` returns only these strings:

```
"string"  "number"  "bigint"  "boolean"  "undefined"  "symbol"  "object"  "function"
```

Eight possible answers for nine types, because `null` reports `"object"` and functions get their own
result despite being objects. If you find yourself wanting `typeof` to distinguish more finely, the
tool you actually want is `instanceof` or `Array.isArray`, and Chapter 10 explains how those work.

## `null` and `undefined` are different, and the difference is a convention

Both mean "no value here". They are not interchangeable, and the language itself produces them under
different circumstances:

```js run
const declared = undefined;
const assigned = null;

console.log("declared   :", declared);
console.log("assigned   :", assigned);
console.log("loosely    :", declared == assigned);
console.log("strictly   :", declared === assigned);

const bag = { a: 1 };
console.log("missing    :", bag.b);
console.log("has 'b'    :", "b" in bag);
```

```text
declared   : undefined
assigned   : null
loosely    : true
strictly   : false
missing    : undefined
has 'b'    : false
```

`undefined` is the language's own word for absence. It is what you get from a variable that was
declared but never assigned, a function parameter nobody passed, a property that does not exist, and
the return value of a function that does not return anything. You rarely assign `undefined` yourself —
it arrives.

`null` is a value you assign on purpose to mean "deliberately empty". It carries intent that
`undefined` does not: a field set to `null` is saying *I considered this and there is nothing*, while
a missing field is saying *nobody has set this yet*.

Notice the two comparison results. `declared == assigned` is `true` and `declared === assigned` is
`false`. This is the single case where the loose `==` is genuinely useful — it is the idiom for
"is this either null or undefined", and you will see `value == null` in real code for exactly that
reason. Everywhere else, `===` is what you want, and Chapter 5 explains the coercion rules that make
`==` dangerous in the general case.

The last two lines show how to tell "the property is absent" from "the property is present and
undefined". `bag.b` prints `undefined` either way; `"b" in bag` prints `false` only when the property
genuinely does not exist. When the difference matters — and it does when you are merging configuration
— `in` or `Object.hasOwn` is the test to reach for.

## Values copy; objects are shared

This is the most consequential fact in the chapter, and the one that produces the most bugs.

```js run
// A primitive copies its value.
let a = 1;
let b = a;
b = 2;
console.log("primitives:", a, b);

// An object copies the reference.
const first = { count: 1 };
const second = first;
second.count = 2;
console.log("objects   :", first.count, second.count);

// Arrays behave the same way.
const xs = [1, 2, 3];
const ys = xs;
ys.push(4);
console.log("arrays    :", xs.length, ys.length);
```

```text
primitives: 1 2
objects   : 2 2
arrays    : 4 4
```

The first pair is what you expect. `b = a` copied the number, and changing `b` left `a` alone.

The second pair is not. `second = first` did **not** copy the object. It copied the *reference* — the
address of the object — so `first` and `second` are two names for one thing. Writing through either
name is visible through both, which is why both lines print `2`.

The third pair is the same fact in a different costume. Arrays are objects, so `ys = xs` gives you two
names for one array, and pushing through one is visible through the other. `4 4`, not `3 4`.

:::note What "reference" means here
The variable holds a value, and for an object that value is a reference — a pointer to where the
object lives. Assigning it copies the pointer, not the object. This is the same model as Java objects
and Python's mutable types, and it is *different* from C++'s value semantics, where `Widget b = a;`
copies the whole thing unless you asked for a reference. If you are arriving from C++, this is the
paragraph to re-read.
:::

## `const` does not make an object immutable

The keyword `const` prevents *reassignment of the binding*. It says nothing about the contents.

```js run
const config = { retries: 3 };
config.retries = 5;
console.log("retries:", config.retries);

const numbers = [1, 2];
numbers.push(3);
console.log("length :", numbers.length);
```

```text
retries: 5
length : 3
```

Both mutations succeeded. `config` still refers to the same object it always did — `const` kept that
promise — but the object itself was never frozen, so writing a property into it is allowed. The same
holds for the array: `push` changes the array's contents, not the binding.

If you want the contents frozen too, that is a different tool with a different cost:

```js run
const config = Object.freeze({ retries: 3, tags: ["a"] });

config.retries = 5;
config.tags.push("b");

console.log("retries:", config.retries);
console.log("tags   :", config.tags.join(", "));
console.log("frozen :", Object.isFrozen(config), Object.isFrozen(config.tags));
```

```text
retries: 3
tags   : a, b
frozen : true false
```

The scalar write was silently ignored — `retries` is still `3`. The `push` succeeded, because
`Object.freeze` freezes the object you hand it and nothing inside it. And the last line is the whole
lesson in two booleans: the object is frozen, the array it holds is not.

:::warning Silent in one mode, fatal in another
That ignored write is a *sloppy-mode* behaviour. The same statement inside an ES module — or in any
file that begins with `"use strict"` — throws a `TypeError` instead. Chapter 14 explains why modules
are always strict. It is a good example of a general rule: when you are unsure how JavaScript will
behave, check whether you are in strict mode, because the answer often differs.
:::

Deep freezing requires walking the structure yourself. Most code does not bother; the discipline of not
mutating shared objects is usually cheaper than enforcing it.

## What the language refuses, and what it does not

Here is a program that reassigns a `const`, which JavaScript does refuse:

```js bad
const limit = 10;

limit = 20;

console.log(limit);
```

```text
TypeError: Assignment to constant variable.
```

`TypeError: Assignment to constant variable.` — and note *when* that was discovered. The program
parsed, started, and failed on the line where the assignment executed. Node never looked at the rest
of the file in advance.

That is the shape of nearly every JavaScript error you will meet: correct until the moment it is not,
at runtime, in front of whoever is using it. The type system cannot help because there is no type
system yet. In Part IV you will write the same program in TypeScript and watch the compiler refuse it
before the program is ever started — and this is the specific frustration TypeScript was invented to
answer.

:::scenario The configuration object that grew a field
A service reads its defaults from one object and hands each caller a configured copy. The first
version looks like this: `function configure(overrides) { Object.assign(DEFAULTS, overrides); return
DEFAULTS; }`. It works, every test passes, and it ships.

Three weeks later a caller passes `{ verbose: true }` to get more logging. Now every other caller is
verbose too, and the change persists for the lifetime of the process, because they were all handed
*the same object* — the module-level `DEFAULTS` — and one of them wrote into it. The symptom appears
in a different part of the system from the cause, which is what makes this class of bug expensive.

:::solution
The fix is to build a new object per call instead of writing into the shared one:

```js run
function withDefaults(options) {
  return { retries: 3, ...options };
}

const base = { host: "localhost" };
const a = withDefaults(base);
const b = withDefaults({ ...base, retries: 5 });

console.log("base:", JSON.stringify(base));
console.log("a   :", JSON.stringify(a));
console.log("b   :", JSON.stringify(b));
```

```text
base: {"host":"localhost"}
a   : {"retries":3,"host":"localhost"}
b   : {"retries":5,"host":"localhost"}
```

`base` is untouched, and each caller gets its own object. The spread (`...`) creates a new object and
copies the properties into it; putting `...options` second means a caller's value wins over the
default, which is the order you almost always want. Note that this is a *shallow* copy — the pitfall
below is what that means in practice.
:::

:::pitfall Believing a spread copy is a deep copy
`{ ...original }` copies the top level. A nested object is still shared, because the spread copies the
*reference* to it:

```js run
const defaults = { retries: 3, headers: { accept: "json" } };
const mine = { ...defaults };

mine.retries = 5;
mine.headers.accept = "text";

console.log("mine.retries     :", mine.retries);
console.log("defaults.retries :", defaults.retries);
console.log("defaults.headers :", JSON.stringify(defaults.headers));
```

```text
mine.retries     : 5
defaults.retries : 3
defaults.headers : {"accept":"text"}
```

`mine.retries = 5` did not affect `defaults`, because `retries` is a number and the copy received its
own copy of that value. But `mine.headers.accept = "text"` changed `defaults.headers` too — both
objects hold the same nested object, so there was only ever one of them to change.

If you need a genuine deep copy and your data is plain JSON-shaped values, `structuredClone(value)` is
built into Node and does the job correctly, including cycles that `JSON.parse(JSON.stringify(x))`
cannot handle. It cannot copy functions or class instances, which is usually the right limitation.
:::

## Key takeaways

- **Seven primitives** — string, number, bigint, boolean, undefined, symbol, null — and everything
  else is an object.
- **`typeof null` is `"object"`**, a bug from 1995 that cannot be fixed. `typeof` has only eight
  possible results, so it cannot distinguish an array from an object.
- **`undefined` is the language's absence** and arrives on its own; **`null` is deliberate emptiness**
  and is assigned on purpose.
- **`value == null` is the one useful loose comparison** — it is true for both `null` and `undefined`
  and false for everything else.
- **Assigning an object copies the reference, not the object.** Two names, one object; writing through
  either is visible through both. This is the single largest source of surprise in the language.
- **`const` prevents reassignment of the binding, not mutation of the contents.** `Object.freeze` does
  the second, and only one level deep.
- **A spread copy is shallow.** Nested objects and arrays are still shared; `structuredClone` is the
  built-in deep copy.
- **JavaScript finds these mistakes at runtime**, on the line that executes — which is exactly the gap
  TypeScript closes in Part IV.

## Practice

- [ ] Predict the `typeof` result for each of these before running anything: `0`, `"0"`, `false`,
  `[]`, `{}`, `null`, `undefined`, `NaN`. Then check which predictions were wrong.
- [ ] Create two objects with identical contents and show that `===` reports them different, while
  comparing their `JSON.stringify` output reports them the same. Explain the difference.
- [ ] Make a shallow copy of an object that contains an array. Change the copy's scalar property and
  push to the copy's array, and show which changes reached the original.
- [ ] Write a function that takes an options object and returns a new one with a default applied,
  without mutating the argument. Prove the argument is unchanged.
- [ ] Given `const settings = { theme: "dark" }`, list three things that are legal and one that is
  not. Explain what `const` actually constrains.
- [ ] Explain in two sentences why `bag.b` and `"b" in bag` can disagree.

## Solutions

:::solution Exercise 1
Four answers surprise most readers: `[]` and `{}` are both `"object"`, `null` is `"object"` too, and
`NaN` is `"number"` — it is a value *of* the number type meaning "not a number", not a type of its own.

```js run
const samples = [
  ["0", 0],
  ["'0'", "0"],
  ["false", false],
  ["[]", []],
  ["{}", {}],
  ["null", null],
  ["undefined", undefined],
  ["NaN", NaN],
];

for (const [label, value] of samples) {
  console.log(`${label.padEnd(10)} -> ${typeof value}`);
}
```

```text
0          -> number
'0'        -> string
false      -> boolean
[]         -> object
{}         -> object
null       -> object
undefined  -> undefined
NaN        -> number
```

The lesson generalises: `typeof` answers a narrow question about the runtime representation of a value.
It is not a type checker and was never meant to be one.
:::

:::solution Exercise 2
`===` compares identity for objects, and two separately-created objects are never the same object even
when they hold the same data.

```js run
const a = { id: 1 };
const b = { id: 1 };

console.log("same contents:", a.id === b.id);
console.log("same object  :", a === b);
console.log("same JSON    :", JSON.stringify(a) === JSON.stringify(b));
```

```text
same contents: true
same object  : false
same JSON    : true
```

`a.id === b.id` is `true` because `id` is a number and numbers compare by value. `a === b` is `false`
because the two references point at different objects. The `JSON.stringify` comparison is `true`
because it compares the *contents* — which is a useful trick for a quick check and a dangerous one in
general, since it depends on key order and fails outright on cycles.
:::

:::solution Exercise 3
The scalar is copied; the array is shared.

```js run
const original = { name: "Ada", tags: ["math"] };
const copy = { ...original };

copy.name = "Grace";
copy.tags.push("physics");

console.log("original.name:", original.name);
console.log("original.tags:", original.tags.join(", "));
console.log("copy.name    :", copy.name);
```

```text
original.name: Ada
original.tags: math, physics
copy.name    : Grace
```

This is the pitfall from earlier in the chapter, made concrete. `original.name` is still `Ada` because
strings are primitives and the copy received its own value. `original.tags` gained `physics` because
the spread copied the *reference* to the array, and there is only one array.
:::

:::solution Exercise 4
Build a new object rather than writing into the argument, and put the overrides second so the caller
wins.

```js run
const DEFAULTS = { retries: 3, verbose: false };

function configure(overrides) {
  return { ...DEFAULTS, ...overrides };
}

const first = configure({ verbose: true });
const second = configure({});

console.log("defaults:", JSON.stringify(DEFAULTS));
console.log("first   :", JSON.stringify(first));
console.log("second  :", JSON.stringify(second));
```

```text
defaults: {"retries":3,"verbose":false}
first   : {"retries":3,"verbose":true}
second  : {"retries":3,"verbose":false}
```

`DEFAULTS` is unchanged after both calls, which is the property that matters: a module-level constant
that any caller can mutate is not a constant in any useful sense. Chapter 9 takes the spread operator
apart properly, including what happens when the same key appears on both sides.
:::

:::solution Exercise 5
Legal: `settings.theme = "light"`, `settings.locale = "en"`, and `delete settings.theme`. Illegal:
`settings = {}` — reassigning the binding.

`const` constrains the *name*, not the value the name refers to. It is a statement about which
variable slot the identifier is bound to, which is why the contents of an object bound with `const`
remain as mutable as any other object's. The one thing `const` buys you is the guarantee that the
identifier will still refer to the same object later in the function, which is enough to make code
easier to reason about — but it is not immutability.
:::

:::solution Exercise 6
They disagree because they answer different questions. `bag.b` reads the value of a property, and
reading a property that does not exist yields `undefined` rather than throwing. `"b" in bag` asks
whether the key is present at all.

The two only differ when a property exists *and* holds `undefined`, as in `{ b: undefined }`. Then
`bag.b` is `undefined` and `"b" in bag` is `true`. That distinction matters when you merge
configuration, because "not specified" and "specified as nothing" often need different handling.
:::
