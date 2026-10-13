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

<<BLOCK:named>>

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

<<BLOCK:live>>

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

<<BLOCK:cjscompare>>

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

<<BLOCK:cjs>>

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

<<BLOCK:cyclebad>>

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

<<BLOCK:cycle>>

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

<<BLOCK:bad>>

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

<<BLOCK:dynamic>>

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

<<BLOCK:tstyped>>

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

<<BLOCK:tsnominal>>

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

<<BLOCK:sol1>>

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

<<BLOCK:sol2>>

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

<<BLOCK:sol3>>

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

<<BLOCK:sol4>>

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

<<BLOCK:sol5>>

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
