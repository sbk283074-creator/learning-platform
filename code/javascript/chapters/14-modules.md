---
chapter: 14
part: 2
title: Modules
summary: Learn what a module boundary actually does — an export list, live bindings rather than copies, a graph that is linked before anything runs, and the two things that make a module system surprising: circular imports and imports that fail before your code starts.
minutes: 65
tags: [modules, esm, commonjs, live-bindings, circular-imports]
---

A module is a file with a list of what it exports. Everything else in it is private, the imports are
resolved before any of the code runs, and the names that cross the boundary are *live bindings* rather
than copies. Those three facts explain almost everything about the module system, including its two
genuinely surprising behaviours: an import that does not exist stops the program before a single
statement executes, and a cycle between two modules is either completely fine or a dead-zone error
depending on where you read the binding.

This chapter is about the boundary rather than the syntax. `import` and `export` are easy to type; what
is worth knowing is when the code on the other side actually runs, what it sees, and which mistakes are
caught before you can test for them.

## A module is a file with an export list

```js run-files
// ===== Main.js =====
// Imports are resolved before any of this runs, and they are hoisted,
// so the order of these lines does not matter.
import { add, area, PI } from "./math.js";
import { add as plus } from "./math.js";
import * as math from "./math.js";

console.log("add(2, 3)        ", add(2, 3));
console.log("plus(2, 3)       ", plus(2, 3));
console.log("add === plus     ", add === plus);
console.log("PI               ", PI);
console.log("area(1)          ", area(1).toFixed(2));

console.log("namespace keys   ", JSON.stringify(Object.keys(math).sort()));
console.log("math.version     ", math.version);
console.log("math.helper()    ", math.helper());
console.log("'internal' in it ", "internal" in math);

// The namespace object is a strange object.  It has no prototype, it
// reports as sealed, and it refuses every write -- but Object.isFrozen
// is false, because the property descriptors claim `writable: true`.
console.log("getPrototypeOf   ", Object.getPrototypeOf(math));
console.log("isSealed         ", Object.isSealed(math));
console.log("isFrozen         ", Object.isFrozen(math));
console.log("descriptor of PI ", JSON.stringify(Object.getOwnPropertyDescriptor(math, "PI")));
try {
  math.PI = 0;
} catch (err) {
  console.log("writing PI       ", `${err.constructor.name}: ${err.message}`);
}
try {
  math.extra = 1;
} catch (err) {
  console.log("adding a key     ", `${err.constructor.name}: ${err.message}`);
}
console.log("PI is still      ", math.PI);

// ===== math.js =====
// A module decides what it exports.  Everything else is private.
const internal = "not exported";

export const PI = 3.14159;

export function add(a, b) {
  return a + b;
}

export function area(r) {
  return PI * r * r;
}

// A second way to export: collect the names at the end.
const version = "1.0.0";
function helper() {
  return internal;
}
export { version, helper };

// ===== package.json =====
{
  "type": "module"
}
```

```text
add(2, 3)         5
plus(2, 3)        5
add === plus      true
PI                3.14159
area(1)           3.14
namespace keys    ["PI","add","area","helper","version"]
math.version      1.0.0
math.helper()     not exported
'internal' in it  false
getPrototypeOf    null
isSealed          true
isFrozen          false
descriptor of PI  {"value":3.14159,"writable":true,"enumerable":true,"configurable":false}
writing PI        TypeError: Cannot assign to read only property 'PI' of object '[object Module]'
adding a key      TypeError: Cannot add property extra, object is not extensible
PI is still       3.14159
```

`math.js` exports four names and keeps one to itself. The first group shows the import side: `add(2, 3)`
is `5`, `plus(2, 3)` is `5` from the same function under a different local name, and `add === plus` is
`true` — an alias is the same binding, not a copy of it. `PI` is `3.14159` and `area(1)` is `3.14`,
which is `PI * 1 * 1` rounded by `toFixed(2)`.

The second group is the namespace import. `Object.keys(math)` is
`["PI","add","area","helper","version"]` — five names, and `version` and `helper` are there because
`math.js` collects them at the end with `export { version, helper }`. The other two lines are the
privacy guarantee: `math.helper()` returns `"not exported"`, the private const's value, while
`"internal" in math` is `false`. A module can export a function that reads a private variable, and the
variable itself stays unreachable — the same shape as chapter 12's closure, one level up.

The third group is the oddity worth slowing down for. A namespace object reports
`Object.getPrototypeOf(math)` as `null`, `Object.isSealed(math)` as `true` and `Object.isFrozen(math)`
as **`false`**. Its `PI` descriptor claims `"writable": true`. And yet `math.PI = 0` throws
`TypeError: Cannot assign to read only property 'PI' of object '[object Module]'`, while adding a key
throws `TypeError: Cannot add property extra, object is not extensible`. Every write fails even though
the descriptors say it should succeed.

That is not a bug to memorise so much as a fact to respect: a namespace object is not an ordinary
object, and `Object.isFrozen` is not a reliable way to ask whether you may write to one. `PI is still
3.14159` afterwards. The practical rule is that a namespace import is read-only, always, and the
descriptor-based APIs do not describe it accurately.

## Exported bindings are live

```js run-files
// ===== Main.js =====
import { count, inc, reset, peek } from "./counter.js";

console.log("initial          ", count);
inc();
inc();
console.log("after two incs   ", count);
console.log("peek() agrees    ", peek());
reset();
console.log("after reset      ", count);

// The binding is live, but it is read-only from this side.
try {
  count = 99;
} catch (err) {
  console.log("count = 99       ", `${err.constructor.name}: ${err.message}`);
}

// And a destructured copy is a snapshot, which is the way to opt out.
const snapshot = { count };
inc();
console.log("the binding now  ", count);
console.log("the snapshot     ", snapshot.count, "(taken before the inc)");

// ===== counter.js =====
// An exported binding is live.  When the exporting module reassigns it,
// the importer sees the new value -- not a copy taken at import time.
export let count = 0;

export function inc() {
  count += 1;
  return count;
}

export function reset() {
  count = 0;
}

export function peek() {
  return count;
}

// ===== package.json =====
{
  "type": "module"
}
```

```text
initial           0
after two incs    2
peek() agrees     2
after reset       0
count = 99        TypeError: Assignment to constant variable.
the binding now   1
the snapshot      0 (taken before the inc)
```

`counter.js` exports `let count = 0` and three functions that change it. The first group is the whole
of liveness: `initial` is `0`, two `inc()` calls make the imported `count` read `2`, `peek()` agrees at
`2`, and `reset()` puts it back to `0`. The importer's `count` is not a number that was copied at
import time — it is a *view* of the exporting module's variable, and it changes when that variable
changes.

That is a real difference from CommonJS, and it is the reason `export let` is worth avoiding unless
you mean it. A live binding is a shared mutable variable with the module graph as its scope.

The second group is the other half of the rule. `count = 99` from the importing side throws
`TypeError: Assignment to constant variable.` — an odd message for a `let`, but an accurate one: from
*here* the binding is read-only, because only the exporting module may assign to it. Importers can read
a live binding; they cannot write it.

The third group is how you opt out. `const snapshot = { count }` copies the value at that moment, so
after another `inc()` the binding reads `1` while `snapshot.count` is still `0`. That is the standard
technique for capturing a value from a module that might change it later, and it is exactly the
distinction chapter 12 drew between capturing a binding and capturing a value.

## The same counter in CommonJS

```js run-files
// ===== Main.js =====
const counter = require("./counter.js");

console.log("initial          ", counter.count);
counter.inc();
counter.inc();
console.log("after two incs   ", counter.count, "<- the exported copy never moved");
console.log("the getter knows ", counter.peek());
console.log("so the object and its own field disagree");

// Re-requiring returns the same cached object, so it is the same snapshot.
const again = require("./counter.js");
console.log("require twice    ", again === counter);
console.log("and still        ", again.count);

// ===== counter.js =====
// The same counter written for CommonJS.  There is no live binding here:
// module.exports is a value, and it is snapshotted when the module runs.
let count = 0;

function inc() {
  count += 1;
  return count;
}

function peek() {
  return count;
}

module.exports = { count, inc, peek };
```

```text
initial           0
after two incs    0 <- the exported copy never moved
the getter knows  2
so the object and its own field disagree
require twice     true
and still         0
```

`counter.js` here is CommonJS: it keeps a local `count`, and ends with
`module.exports = { count, inc, peek }`. The output is the clearest possible statement of the
difference. `initial` is `0`. Then two `inc()` calls, and `after two incs 0 <- the exported copy never
moved`. But `the getter knows 2` — `peek()`, a closure over the same variable, reports the real value.

So the object and its own field disagree. `module.exports` is a plain object built *once*, at the
moment the module finishes evaluating; `count` was read into it at that moment and is a copy. The
functions, being closures, still see the live variable. That is why the idiomatic CommonJS export for
mutable state is a function rather than a property.

The last group is the caching rule. `require("./counter.js")` twice returns the same object —
`require twice true` — so the module body ran once. Requiring is not loading; it is looking up a
resolved path in a cache and returning what is there.

## What CommonJS actually gives you

```js run
// A bare `.js` file with no `"type": "module"` nearby is CommonJS.  The
// runtime wraps it in a function, and hands it these five names.
const path = require("node:path");

console.log("typeof require    ", typeof require);
console.log("typeof module     ", typeof module);
console.log("typeof exports    ", typeof exports);
console.log("exports === module.exports", exports === module.exports);
console.log("typeof __filename ", typeof __filename);
console.log("typeof __dirname  ", typeof __dirname);
console.log("__filename is absolute ", path.isAbsolute(__filename));
console.log("its basename ends in .js", path.basename(__filename).endsWith(".js"));

console.log("exports starts empty", JSON.stringify(module.exports));
console.log("proto of exports  ", Object.getPrototypeOf(module.exports) === Object.prototype);

// The module body runs once, and the result is cached by resolved path --
// which is why the entry is already there while the body is still running.
console.log("require.cache has this file", Boolean(require.cache[__filename]));
```

```text
typeof require     function
typeof module      object
typeof exports     object
exports === module.exports true
typeof __filename  string
typeof __dirname   string
__filename is absolute  true
its basename ends in .js true
exports starts empty {}
proto of exports   true
require.cache has this file true
```

A `.js` file with no `"type": "module"` near it is CommonJS, and the runtime wraps it in a function
that supplies five names. The first six lines are the inventory: `require`, `module` and `exports` are
a function, an object and an object, and `exports === module.exports` is `true` — `exports` is a
convenience reference to the same object, and reassigning `exports` alone is the classic way to break
your exports.

`__filename` and `__dirname` are both strings, and the next two lines pin down what they are:
`__filename` is absolute, and its basename ends in `.js`. The exact path is deliberately not printed —
it changes with the directory the program runs in, and a transcript that contained one would only be
true on the machine that produced it.

The last three groups are the module object itself. `module.exports` starts as an empty object whose
prototype is `Object.prototype`, which is why `exports.add = ...` works before anything is returned.
And `require.cache` already has an entry for this file *while the body is still running* — the cache
entry is installed before evaluation, not after, which is what makes a circular `require` return a
partially-built object rather than looping forever.

## The cycle that threw

:::scenario The two modules that each read the other too early

`a.js` imports a value from `b.js`, and `b.js` imports a value from `a.js`. Both read the other's value
at the top level, in a template literal, during their own evaluation.

```js bad-files
// ===== Main.js =====
import { aSummary } from "./a.js";

console.log(aSummary);

// ===== a.js =====
import { bValue } from "./b.js";

export const aValue = "a";

// This reads bValue at the top level, which is fine: b.js finished before
// a.js's body continued.
export const aSummary = `a.js evaluated with bValue=${bValue}`;

// ===== b.js =====
import { aValue } from "./a.js";

export const bValue = "b";

// a.js has not reached its own `aValue` line yet, so this binding is in
// its dead zone.  Reading it here is a ReferenceError.
export const bSummary = `b.js evaluated with aValue=${aValue}`;

// ===== package.json =====
{
  "type": "module"
}
```

```text
ReferenceError: Cannot access 'aValue' before initialization
```

The error is `ReferenceError: Cannot access 'aValue' before initialization` — a dead-zone error from
chapter 11, reported in `b.js` at the line that builds `bSummary`.

The mechanism is the link order. Node starts at `Main.js`, sees the import of `a.js` and evaluates
`a.js` first. `a.js` immediately imports `b.js`, so `b.js` is evaluated next — before `a.js` has reached
its own `const aValue = "a"` line. When `b.js` reads `aValue`, the binding exists but has not been
initialised, so it is in its dead zone and the read throws.

Nothing here is a mistake in either file considered alone. The bug is in the *order*, and the order is
decided by the graph rather than by the source.

:::solution

The fix is a rule rather than a patch: **a circular import is safe as long as nothing reads a
cross-module binding during evaluation.**

```js run-files
// ===== Main.js =====
// a.js imports b.js, and b.js imports a.js.  This works, because every
// cross-reference is inside a function body, so nothing is read until
// both modules have finished evaluating.
import { fromA, askB } from "./a.js";
import { fromB } from "./b.js";

console.log("fromA()  ", fromA());
console.log("fromB()  ", fromB());
console.log("askB()   ", askB());

// ===== a.js =====
import { bValue, fromB } from "./b.js";

export const aValue = "a";

export function fromA() {
  return `fromA sees aValue=${aValue} bValue=${bValue}`;
}

export function askB() {
  return fromB();
}

// ===== b.js =====
import { aValue } from "./a.js";

export const bValue = "b";

export function fromB() {
  return `fromB sees aValue=${aValue} bValue=${bValue}`;
}

// ===== package.json =====
{
  "type": "module"
}
```

```text
fromA()   fromA sees aValue=a bValue=b
fromB()   fromB sees aValue=a bValue=b
askB()    fromB sees aValue=a bValue=b
```

Both modules still import each other, and both still read the other's value — but only inside a
function body. `fromA()` and `fromB()` each return a string built from both bindings, and `askB()`
calls across the cycle a second time. All three calls agree:
`fromA sees aValue=a bValue=b`, `fromB sees aValue=a bValue=b`, and `askB()` returns the same thing
`fromB()` does.

The reason it works is that a function body runs *later* — after both modules have finished
evaluating. By then every binding in the cycle is initialised, so there is no dead zone to fall into.
The import itself was never the problem; reading across the boundary too early was.

The habit this earns is to treat a top-level read of an imported binding as something that must be
justified. A `const` computed from an import at module scope runs at link time, inside whatever order
the graph happens to produce. The same expression inside a function runs when you call it, which is
almost always what you meant.
:::

## The import that fails before your code runs

:::pitfall The error you cannot catch

```js bad-files
// ===== Main.js =====
// `nope` is not exported by lib.js.  This is not a runtime `undefined`:
// the module graph is linked before anything runs, so the whole program
// fails to start.
import { nope } from "./lib.js";

console.log("this line never runs", nope);

// ===== lib.js =====
export function add(a, b) {
  return a + b;
}

export const PI = 3.14159;

// ===== package.json =====
{
  "type": "module"
}
```

```text
SyntaxError: The requested module './lib.js' does not provide an export named 'nope'
```

`Main.js` imports `nope` from `lib.js`, which exports `add` and `PI` but nothing called `nope`. The
result is `SyntaxError: The requested module './lib.js' does not provide an export named 'nope'`.

It is a **`SyntaxError`**, and that word is the point. The module graph is *linked* before anything is
evaluated: every import is resolved against the exporting module's export list, and a name that is not
there is an error at that stage. Nothing in `Main.js` has run, so `this line never runs` is never
printed — and no `try`/`catch` inside the file could have caught it, because the file never started.

The contrast with the previous section is worth holding on to. A *circular* import is a runtime problem
that you can fix by moving a read; a *missing* export is a link-time problem that no amount of runtime
code can reach. The same applies to a misspelled specifier: a path that does not resolve fails before
your first statement, which is why a typo in an import is so often reported as a stack trace in the
loader rather than a line in your own code.

The practical defence is a checker. The last section of this chapter shows the same mistake being
caught by TypeScript with a message that names the module and the missing member, before the program is
allowed to run at all.
:::

## Dynamic import

```js run-files
// ===== Main.js =====
// A static import is resolved and evaluated before this file runs at all.
// A dynamic import is a function call, so it happens when you reach it.
console.log("before the dynamic import");

const mod = await import("./lazy.js");

console.log("after the dynamic import");
console.log("mod.name   ", mod.name);
console.log("mod.greet()", mod.greet());

// The module registry caches by specifier, so the second call is free and
// returns the very same namespace object.
const again = await import("./lazy.js");
console.log("same object", again === mod);

// A failed import rejects, so it is catchable -- unlike a static import,
// which fails before any of your code has a chance to run.
try {
  await import("./missing.js");
} catch (err) {
  console.log("missing    ", `${err.constructor.name}: ${err.code}`);
}

// ===== lazy.js =====
console.log("  lazy.js body is running");

export const name = "lazy";

export function greet() {
  return "hello from the lazily loaded module";
}

// ===== package.json =====
{
  "type": "module"
}
```

```text
before the dynamic import
  lazy.js body is running
after the dynamic import
mod.name    lazy
mod.greet() hello from the lazily loaded module
same object true
missing     Error: ERR_MODULE_NOT_FOUND
```

A static `import` is resolved and evaluated before the file runs; a dynamic `import()` is a function
call, so it happens when you reach it. The output shows the order plainly: `before the dynamic import`,
then `lazy.js body is running` as the module is evaluated at that moment, then
`after the dynamic import`. The body of `lazy.js` did not run at startup.

`mod.name` is `"lazy"` and `mod.greet()` returns `hello from the lazily loaded module`, so the
namespace object is a normal one. The next line is the caching rule from earlier in the chapter:
`same object true`. The registry keys on the resolved specifier, so a second `import()` of the same
path returns the very same namespace rather than re-evaluating the module. Dynamic import is lazy, but
it is not *repeated*.

The last group is the part that makes dynamic import genuinely useful. `await import("./missing.js")`
**rejects** rather than failing to link the program, so the `catch` runs and prints
`missing Error: ERR_MODULE_NOT_FOUND`. A specifier that does not exist is a runtime error here, and can
be handled. That is the opposite of the previous section, and it is the reason a plugin loader or a
feature-flagged dependency uses `import()` rather than a static import: it turns a link-time failure
into a catchable one.

## Types across a module boundary

```ts run-files
// ===== Main.ts =====
import { add, format, ZERO, type Money } from "./money";

const price: Money = { amount: 12.5, currency: "GBP" };
const shipping: Money = { amount: 3, currency: "GBP" };

const total = add(add(ZERO, price), shipping);
console.log("total", format(total));

// The exported interface is usable as a type without a second import.
function isZero(m: Money): boolean {
  return m.amount === 0;
}
console.log("isZero(ZERO)", isZero(ZERO));

// The union in the type is enforced at the boundary, not just at the
// definition site.
const usd: Money = { amount: 1, currency: "USD" };
try {
  add(price, usd);
} catch (err) {
  console.log("mixed currencies", `${(err as Error).constructor.name}: ${(err as Error).message}`);
}

// ===== money.ts =====
// A typed module: the exported names carry their types across the
// boundary, so the importer gets inference without importing the types.
export interface Money {
  readonly amount: number;
  readonly currency: "GBP" | "USD";
}

export const ZERO: Money = { amount: 0, currency: "GBP" };

export function add(a: Money, b: Money): Money {
  if (a.currency !== b.currency) {
    throw new TypeError(`cannot add ${a.currency} to ${b.currency}`);
  }
  return { amount: a.amount + b.amount, currency: a.currency };
}

export function format(m: Money): string {
  const symbol = m.currency === "GBP" ? "£" : "$";
  return `${symbol}${m.amount.toFixed(2)}`;
}
```

```text
total £15.50
isZero(ZERO) true
mixed currencies TypeError: cannot add GBP to USD
```

`money.ts` exports an interface, a constant and two functions. The importer uses all of them with one
line — `import { add, format, ZERO, type Money } from "./money"` — and the `type` keyword marks the
interface as an import that exists only for the checker. Nothing about `Money` survives into the
emitted JavaScript.

The first group is the result: `total £15.50` from `add(add(ZERO, price), shipping)`, which is
`0 + 12.5 + 3`. The second group is the exported type being usable as a type in the importing module —
`function isZero(m: Money)` needs no second import — and `isZero(ZERO)` is `true`.

The third group is where the module boundary earns its keep. `Money.currency` is the union
`"GBP" | "USD"`, and the check is enforced *at the boundary* rather than only at the definition site:
`add(price, usd)` throws `TypeError: cannot add GBP to USD` from the guard inside `add`. The type
system cannot stop you writing that call — `usd` is a perfectly valid `Money` — so the runtime check is
still required. What the type buys is that `format` cannot be handed a currency it does not know how to
symbolise.

```ts bad-files
// ===== Main.ts =====
// TypeScript checks the export list, so a misspelled name is caught
// before the module graph is ever linked.
import { subtract } from "./math";

console.log(subtract(5, 2));

// ===== math.ts =====
export function add(a: number, b: number): number {
  return a + b;
}

export const PI: number = 3.14159;
```

```text
Main.ts(3,10): error TS2305: Module '"./math"' has no exported member 'subtract'.
```

The same mistake as the pitfall, in TypeScript:
`Main.ts(3,10): error TS2305: Module '"./math"' has no exported member 'subtract'.` The message names
the module and the member, and it is produced without running anything.

This is the checker doing exactly what the pitfall said a checker should do. `subtract` is not in
`math.ts`'s export list, so the import fails — but it fails at compile time, with a line number and a
readable message, instead of as a loader stack trace. And because TypeScript resolves the module graph
itself, the check is available in the editor before the program is ever run.

## Key takeaways

- **A module is a file with an export list.** Everything not exported is private, and a namespace
  import cannot reach it.
- **An alias is the same binding.** `import { add as plus }` gives you `add`; `add === plus` is `true`.
- **Exported bindings are live.** A reassignment inside the exporting module is visible to every
  importer, and a snapshot object is how you opt out.
- **A live binding is read-only from outside.** Assigning to an imported `let` throws
  `TypeError: Assignment to constant variable.`
- **A namespace object is not an ordinary object.** It has a `null` prototype, reports as sealed but
  *not* frozen, and refuses every write regardless of what its descriptors claim.
- **CommonJS snapshots its exports.** `module.exports` is built once, so an exported number never
  updates while a closure over the same variable still sees the real value.
- **`require` caches by resolved path.** A second `require` returns the same object and does not
  re-run the module.
- **CommonJS supplies `require`, `module`, `exports`, `__filename` and `__dirname`.** None of them
  exists in an ES module, where `import.meta.url` replaces the last two.
- **A circular import is safe if nothing reads across the boundary during evaluation.** Move the read
  into a function body and the dead zone disappears.
- **A missing export is a link-time `SyntaxError`.** Nothing in the file runs, so no `try`/`catch` can
  reach it; a checker is the only defence.
- **Dynamic `import()` is lazy and cacheable.** It runs when you reach it, returns the same namespace
  on a second call, and *rejects* on a bad specifier instead of failing to link.
- **A module boundary carries types as well as values.** An exported interface is usable as a type in
  the importer, and a union type can be enforced at the boundary — but a runtime guard is still needed
  for values that satisfy the type and are still wrong.

## Practice

- [ ] Write a module that exports one constant, one function and one default. Import all three, and
  show that a default export appears as `default` on the namespace object.
- [ ] Write a module with an `export let` and a function that changes it. Show the importer sees the
  new value, and that the importer cannot assign to it.
- [ ] Write the same counter in CommonJS. Show that the exported number never moves while a function
  over the same variable reports the truth.
- [ ] Write two modules that import each other and read a cross-module binding at the top level.
  Reproduce the dead-zone error, then fix it by moving the read into a function.
- [ ] Write a module with a misspelled import and show that nothing in the file runs. Then show the
  same mistake being caught by a checker.
- [ ] Write a module loaded with `import()` and show that its body does not run until the call. Then
  show that a second call returns the same namespace object.
- [ ] Write a typed module that exports an interface and a function. Import the type, use it in the
  importing module, and show that the interface leaves no trace at runtime.

## Solutions

:::solution Exercise 1
Named, default, and a barrel file.

```js run-files
// ===== Main.js =====
import greetDefault, { VERSION, shout, peek } from "./mod.js";
import * as ns from "./mod.js";
import { greet as greetAgain } from "./barrel.js";

console.log("default          ", greetDefault("Ada"));
console.log("named VERSION    ", VERSION);
console.log("shout            ", shout("hi"));
console.log("peek             ", peek());

console.log("typeof ns.default", typeof ns.default);
console.log("namespace keys   ", JSON.stringify(Object.keys(ns).sort()));

console.log("re-exported      ", greetAgain("Ada"));
console.log("same function    ", greetAgain === greetDefault);
console.log("private stays    ", "hidden" in ns);

// ===== mod.js =====
// A module decides what it exports.  Everything else stays private.
export default function greet(name) {
  return `hello ${name}`;
}

export const VERSION = "2.0";

export function shout(s) {
  return s.toUpperCase();
}

const hidden = "not exported";
export function peek() {
  return hidden;
}

// ===== barrel.js =====
// A barrel file re-exports names from another module.  The default export
// has no name to re-export, so it has to be given one.
export { default as greet, VERSION, shout } from "./mod.js";

// ===== package.json =====
{"type":"module"}
```

```text
default           hello Ada
named VERSION     2.0
shout             HI
peek              not exported
typeof ns.default function
namespace keys    ["VERSION","default","peek","shout"]
re-exported       hello Ada
same function     true
private stays     false
```

`greetDefault("Ada")` is `hello Ada` from the default export, `VERSION` is `2.0` and `shout("hi")` is
`HI`. `peek()` returns `not exported` — the private const's value, reached only through an exported
function — and `"hidden" in ns` is `false`, so the name itself never crosses.

The namespace group is the useful detail. `typeof ns.default` is `function`, and
`Object.keys(ns).sort()` is `["VERSION","default","peek","shout"]` — a default export is just a member
called `default`, with no special status on the namespace object.

The last group is the barrel file. `barrel.js` re-exports with
`export { default as greet, VERSION, shout } from "./mod.js"`, and the default has to be *given a name*
to be re-exported, because `default` is not an identifier you can import under. The result is
`re-exported hello Ada`, and `same function true` — a re-export passes the binding through rather than
copying it, so the name you get from the barrel is the original function.
:::

:::solution Exercise 2
Live bindings, snapshots, and a mutable const.

```js run-files
// ===== Main.js =====
import { status, history, start, stop } from "./state.js";

console.log("initial        ", status);
start();
console.log("after start    ", status, "history:", JSON.stringify(history));
stop();
console.log("after stop     ", status, "history:", JSON.stringify(history));

// A snapshot opts out of liveness, which is how you keep an old value.
const snap = { status };
start();
console.log("the binding now", status);
console.log("the snapshot   ", snap.status, "(taken before the start)");

// The binding is live but read-only from this side.
try {
  status = "nope";
} catch (err) {
  console.log("write refused  ", `${err.constructor.name}: ${err.message}`);
}

// A const array is live *and* mutable -- the binding cannot be replaced,
// but the array it points at can still be pushed to.
console.log("history length ", history.length);
console.log("same array     ", history === (await import("./state.js")).history);

// ===== state.js =====
// Exported bindings are live: reassigning one here is visible to every
// importer, and a `const` array can still be mutated.
export let status = "idle";
export const history = [];

export function start() {
  status = "running";
  history.push("start");
}

export function stop() {
  status = "idle";
  history.push("stop");
}

// ===== package.json =====
{"type":"module"}
```

```text
initial         idle
after start     running history: ["start"]
after stop      idle history: ["start","stop"]
the binding now running
the snapshot    idle (taken before the start)
write refused   TypeError: Assignment to constant variable.
history length  3
same array      true
```

`initial` is `idle`; `start()` makes the imported `status` read `running` with `history ["start"]`; and
`stop()` returns it to `idle` with `history ["start","stop"]`. Both the `let` and the array update in
the importer's view, because both are live bindings.

The snapshot group is the opt-out: `const snap = { status }` copies at that moment, so after another
`start()` the binding reads `running` while `snap.status` is still `idle`. And the write is refused —
`TypeError: Assignment to constant variable.` — because a live binding is read-only from the importing
side even though it is a `let` where it was declared.

The last two groups separate two things people conflate. `history.length` is `3`, and
`history === (await import("./state.js")).history` is `true`: the exported array is *both* live and
mutable, so the binding cannot be replaced but the array it points at can be pushed to. A `const`
export of a mutable object is the one combination that lets an importer change shared state without
being able to reassign the name.
:::

:::solution Exercise 3
The CommonJS snapshot, and why a function is the fix.

```js run-files
// ===== Main.js =====
const store = require("./store.js");

console.log("add            ", store.add("a"), store.add("b"));
console.log("list           ", JSON.stringify(store.list()));
console.log("count          ", store.count, "(a snapshot, never updated)");
console.log("list again     ", JSON.stringify(store.list()));

// require caches by resolved path, so the second call returns the very
// same object rather than re-running the module body.
const again = require("./store.js");
console.log("require twice  ", again === store);
console.log("and still      ", again.count);
console.log("but the closure sees the real list", JSON.stringify(again.list()));

// The fix for a live count is a function, not a property.
console.log("so expose a function instead", again.list().length);

// ===== store.js =====
// The same store written for CommonJS.  `module.exports` is a value, and
// it is snapshotted the moment the module finishes evaluating.
let items = [];

exports.add = function (v) {
  items.push(v);
  return items.length;
};

exports.list = function () {
  return items.slice();
};

// A number cannot be live through an object property, so this is a copy.
exports.count = items.length;
```

```text
add             1 2
list            ["a","b"]
count           0 (a snapshot, never updated)
list again      ["a","b"]
require twice   true
and still       0
but the closure sees the real list ["a","b"]
so expose a function instead 2
```

`store.add("a")` and `store.add("b")` return `1` and `2`, and `store.list()` is `["a","b"]` — the
closures see the real array. Then `count` is `0` with the label `a snapshot, never updated`, because
`exports.count = items.length` was evaluated once, when the array was empty.

`require twice true` confirms the caching rule, and `and still 0` shows the second require returns the
same stale object rather than re-evaluating the module. The last two groups are the fix and the reason
for it: the closure still reports `["a","b"]`, and `again.list().length` is `2`. Exposing a *function*
rather than a property is how CommonJS publishes state that changes, because a function body runs on
every call while a property is read once.
:::

:::solution Exercise 4
What an ES module has, and what it does not.

```js run-files
// ===== Main.js =====
// `import.meta` is the ESM replacement for the CommonJS globals, and the
// CommonJS globals are simply not defined in a module.
console.log("import.meta.url is a string", typeof import.meta.url);
console.log("it ends with Main.js       ", import.meta.url.endsWith("Main.js"));
console.log("it is a file: URL          ", import.meta.url.startsWith("file:"));

console.log("typeof __dirname           ", typeof __dirname, "(not defined in ESM)");
console.log("typeof __filename          ", typeof __filename);
console.log("typeof require             ", typeof require);
console.log("typeof module              ", typeof module);
console.log("typeof exports             ", typeof exports);

// A dynamic import is the ESM way to reach a builtin module.
const os = await import("node:os");
console.log("dynamic import of a builtin", typeof os.platform);

// ===== package.json =====
{"type":"module"}
```

```text
import.meta.url is a string string
it ends with Main.js        true
it is a file: URL           true
typeof __dirname            undefined (not defined in ESM)
typeof __filename           undefined
typeof require              undefined
typeof module               undefined
typeof exports              undefined
dynamic import of a builtin function
```

`import.meta.url` is a string, it ends with `Main.js`, and it starts with `file:` — so it is a URL
rather than a path, which is why converting it needs `fileURLToPath` rather than string surgery.

The second group is the absence that trips people moving from CommonJS: `__dirname`, `__filename`,
`require`, `module` and `exports` are all `undefined`. Module code is strict and has no function
wrapper supplying them, so `typeof` reports `undefined` rather than throwing — the names are simply not
in scope.

The last line is the replacement for the commonest of them. `await import("node:os")` loads a builtin
through the same mechanism as any other dynamic import, which is how an ES module reaches `require`
functionality without a `require`.
:::

:::solution Exercise 5
The namespace object, and why `isFrozen` misleads.

```js run-files
// ===== Main.js =====
import * as ns from "./mod.js";
import { bump } from "./mod.js";

console.log("keys            ", JSON.stringify(Object.keys(ns).sort()));
console.log("proto is null   ", Object.getPrototypeOf(ns) === null);
console.log("isSealed        ", Object.isSealed(ns));
console.log("isFrozen        ", Object.isFrozen(ns), "(yet every write fails)");

try {
  ns.PI = 0;
} catch (err) {
  console.log("write refused   ", `${err.constructor.name}: ${err.message}`);
}
try {
  ns.extra = 1;
} catch (err) {
  console.log("extend refused  ", `${err.constructor.name}: ${err.message}`);
}
try {
  delete ns.PI;
} catch (err) {
  console.log("delete refused  ", `${err.constructor.name}: ${err.message}`);
}

console.log("PI is still     ", ns.PI);
console.log("hasOwn PI       ", Object.hasOwn(ns, "PI"));

// The binding is still live: bump() changes what the namespace reports.
console.log("counter before  ", ns.counter);
bump();
console.log("counter after   ", ns.counter, "(the namespace is a live view)");

// ===== mod.js =====
export const PI = 3.14159;

export let counter = 0;
export function bump() {
  counter += 1;
}

// ===== package.json =====
{"type":"module"}
```

```text
keys             ["PI","bump","counter"]
proto is null    true
isSealed         true
isFrozen         false (yet every write fails)
write refused    TypeError: Cannot assign to read only property 'PI' of object '[object Module]'
extend refused   TypeError: Cannot add property extra, object is not extensible
delete refused   TypeError: Cannot delete property 'PI' of [object Module]
PI is still      3.14159
hasOwn PI        true
counter before   0
counter after    1 (the namespace is a live view)
```

`Object.keys(ns).sort()` is `["PI","bump","counter"]`, `Object.getPrototypeOf(ns) === null` is `true`,
`Object.isSealed(ns)` is `true` — and `Object.isFrozen(ns)` is **`false`**, with the program's own label
noting that every write fails anyway.

The three refusals are the evidence. `ns.PI = 0` throws
`TypeError: Cannot assign to read only property 'PI' of object '[object Module]'`, `ns.extra = 1`
throws `TypeError: Cannot add property extra, object is not extensible`, and `delete ns.PI` throws
`TypeError: Cannot delete property 'PI' of [object Module]`. So the object is sealed *and* its
properties are read-only, yet it does not report as frozen.

The reason is the same descriptor oddity the chapter opened with: the properties claim
`writable: true`, so `isFrozen` — which checks the descriptors — says no. The write is refused by the
module machinery rather than by the object's own flags. The practical conclusion is that
`Object.isFrozen` is not the right question to ask about a namespace import; the answer is always that
you may not write to it.

The last group is the part that is easy to forget. `ns.counter` reads `0`, `bump()` runs, and
`ns.counter` reads `1` — the namespace is a *live view* of the exporting module's bindings, not a
snapshot. Immutable and live at the same time, which is exactly what a read-only window onto mutable
state should be.
:::
