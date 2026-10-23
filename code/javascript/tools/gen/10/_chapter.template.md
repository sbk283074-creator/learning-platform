---
chapter: 10
part: 1
title: Classes and Prototypes
summary: Learn the prototype chain `class` is a nicer way to write, where methods and fields actually live, private fields that are not properties, accessors that run code, and the constructor that called a method before the subclass existed.
minutes: 60
tags: [classes, prototypes, private-fields, accessors, inheritance]
---

`class` in JavaScript is not a different kind of object. It is a cleaner syntax for a pattern that
existed before it — a constructor function plus a prototype — and knowing the older pattern is what
makes the newer one predictable. This chapter is about where things actually live, because almost every
class bug is a question about that: a method is on the prototype, a field is on the instance, a private
field is on neither, and a constructor runs before the subclass's fields have been created.

## Before `class`: the constructor and its prototype

<<BLOCK:proto>>

`new Point(1, 2)` does three things: it creates an object, sets that object's prototype to
`Point.prototype`, and calls `Point` with `this` bound to the new object. The first group confirms each
one — `Object.keys(p)` is `["x","y"]` because only the assignments landed on the instance,
`Object.hasOwn(p, "describe")` is `false` while `Object.hasOwn(Point.prototype, "describe")` is `true`,
and `p.constructor === Point` because the prototype carries a `constructor` link back.

The second group is the chain a lookup walks. `Object.getPrototypeOf(p)` is `Point.prototype`, and
`Object.getPrototypeOf(Point.prototype)` is `Object.prototype`, so `p.toString` resolves — three links
away from where you asked. Every property access in JavaScript is that walk, stopping at the first
match, which is why a method added to the prototype *later* is visible to objects created earlier:
`p.area()` works even though `area` was added after `p`.

The fourth group is the one worth remembering. `p.describe === q.describe` is `true` — two objects made
from one constructor share a single function object, because the method lives on the prototype. That is
the memory argument for prototypes, and it is the same thing `class` gives you.

The last group is the old trap. Calling `Broken(7)` without `new` runs the body with `this` bound to
the global object in sloppy mode, so `globalThis.v` becomes `7` and the function returns `undefined`.
No error, and a global write. That is why `class` throws instead — and why the strict-mode default
inside a class body is a feature rather than a formality.

## The `class` syntax

<<BLOCK:classy>>

The first group is the whole design in four lines. `Object.keys(a)` is `["count","label"]` — the two
instance fields — while `Object.hasOwn(Counter.prototype, "increment")` is `true` and
`Object.hasOwn(a, "increment")` is `false`. And `a.increment === b.increment` is `true`, so the method
is shared. Fields per instance, methods per class.

A class body is always strict mode, with no `"use strict"` needed, and a method defined with the
shorthand syntax is **not enumerable** — which is why `increment` does not appear in `Object.keys`.

The second group is the private field. `#step` is not a key at all: `"#step" in a` is `false`, because
a private field is not a property. It is a slot the class body can reach and nothing else can. That is
a genuine guarantee, unlike a leading underscore, which is only a naming convention. Chapter 9's
`freeze` pitfall showed the difference.

The third group is the field-initialisation rule. `a` was constructed with a step of `2` and
incremented twice, so `a.count` is `4`, while `b` — constructed with the default step of `1` — is
still `0`. Each instance got its own `count`, because `count = 0` in the class body runs once per
`new`. `Counter.created` is `2` and then `3`, because a *static* field is on the class rather than on
the instances.

The last group is what a class really is: `typeof Counter` is `function`, and
`Object.getOwnPropertyNames(Counter)` is `["length","name","prototype","make","created"]` — the same
`length`/`name`/`prototype` every function has, plus the static method and the static field. A class is
a function with properties hung off it.

## Inheritance

<<BLOCK:inherit>>

`super("rect")` calls the parent constructor, and it must run before `this` is usable — the language
enforces that, because `this` does not exist until the parent has finished creating it. `super.describe()`
then reaches the parent's *method* from inside the override, which is how `r.describe()` produces
`[rect area 12]` from two layers of code.

The `instanceof` rows are the chain test: `r` is a `Rect`, a `Shape` and an `Object`, because
`instanceof` walks the prototype chain and stops at `Object.prototype`. And
`Object.getPrototypeOf(Rect.prototype) === Shape.prototype` is the link that makes it work — the
subclass's prototype has the parent's prototype as *its* prototype.

The second group is the detail that trips people up: static members are inherited too. `Rect.kind()`
returns `shape` even though `Object.hasOwn(Rect, "kind")` is `false`, because `Rect`'s own prototype
chain leads to `Shape` as a function. A static method is inherited through the constructor, not through
the instances.

The fourth group is why `instanceof` is not duck typing. `fake` has the right shape — `name`, `w`, `h`
and a working `area` — and `fake instanceof Rect` is still `false`, because `instanceof` asks about the
chain and not about the contents. The two questions are different, and only one of them is about
behaviour.

The last group is the reminder that `typeof` has no idea subclasses exist: `typeof r` is `object` for
every object. `r.constructor.name` is `Rect`, which is more useful, and also unreliable — `constructor`
is a normal inherited property that anything can overwrite.

## A constructor that called a method too early

:::scenario The report that rendered before it had a total

A base class builds its state and then renders itself. The subclass overrides `render` to include a
total, which is a field the subclass declares.

<<BLOCK:init_bug>>

The base class alone is fine: `render called for plain` prints once. The subclass prints
`SalesReport.render: title = Q3 total = undefined` — the override ran, the title was there, and the
total was not.

The last group is the mechanism. A derived class's field initialisers run **after** `super()` returns,
so during the parent constructor `this.step` is still the *base* class's value — `base field`, not
`derived field`. The parent constructor therefore ran before the child's fields existed, and the
overridden method read a field that had not been assigned yet. `after construction, total = 0` confirms
it was fine a moment later.

This is a virtual call from a constructor, and it is a bug in most object-oriented languages. It is
worth knowing that JavaScript has it too, and that no `"use strict"` or type annotation will catch it.

:::solution

The fix is a rule rather than a patch: **a constructor builds state, and nothing else.** Anything that
needs the finished object runs after the object exists.

<<BLOCK:init_fix>>

The first group is the same class with the `render()` call removed from the constructor. The caller
sets `total` and then calls `render()`, and the output is `SalesReport.render: title = Q3 total = 1200`.
The trap is gone because there is no longer a moment when the object is half-built.

The second fix keeps the convenience for callers who want one call: a static factory that constructs,
assigns, and then renders. `SalesReport3.build("Q4", 900)` does all three and returns the object with
`total` set. A static factory is the right shape for "construct and initialise", because it makes the
two steps visible in the source instead of hiding one inside the constructor.

The third group is the exception that proves the rule. A **private** method called from the constructor
is safe, because `#log` cannot be overridden from outside the class body — a subclass cannot even
mention the name. So the virtual-call problem simply does not arise for it. If a constructor genuinely
must call something, a private method is the only kind that is guaranteed to be the one you wrote.
:::

## Accessors

<<BLOCK:getset>>

A getter or setter is a property whose read and write run code. `Temperature` keeps `#celsius` private
and exposes `celsius` with validation: `new Temperature("warm")` throws
`TypeError: celsius must be a number, got warm`, because the constructor's assignment goes through the
setter like any other. `fahrenheit` is a *computed* accessor — there is no stored fahrenheit anywhere,
only a conversion in each direction — which is the case accessors exist for.

The third group is the part that surprises people. `Object.keys(t)` is `[]` and
`Object.getOwnPropertyNames(t)` is `[]`, because both accessors live on the *prototype* and both
private fields are not properties. `JSON.stringify(t)` is `{}` and `{ ...t }` is `{}`. An object whose
only state is private and whose only interface is accessors serialises to nothing at all.

The descriptor line is the proof: `Object.getOwnPropertyDescriptor` on the prototype returns an object
whose keys are `["get","set","enumerable","configurable"]` — and it has a `get`. There is no `value`
slot, because an accessor does not store one.

The fifth group is the read-only case, and it has a strictness trap. A getter with no setter is
read-only, and `readOnly.half = 1` in sloppy mode **silently does nothing** — `0.5` comes back and the
write vanished. In strict mode the same line throws
`TypeError: Cannot set property half of #<Object> which has only a getter`. This module is sloppy, so
the write is silent, which is exactly how this bug survives in real code. Chapter 9's `freeze` has the
same shape.

The last groups are the two remaining facts. A getter that throws reports the error as if the property
read failed — `hostile.boom` throws `RangeError: out of range` — which makes a getter a place where an
exception can come from a line that looks like a variable. And static accessors work the same way, with
`Registry.count` computed from a static private array.

## A getter with a parameter is not a runtime error

:::pitfall The error you cannot catch

<<BLOCK:getter_bad>>

This is a **parse error**, not a runtime one. `SyntaxError: Getter must not have any formal parameters`
is reported when the file is loaded, before a single statement runs — so the `try`/`catch` you would
instinctively write cannot help, and neither can any error handling inside the module. The whole file
fails to load, including the line above the mistake.

The same is true of the rest of the object-literal syntax: a duplicate `__proto__` key, a `super` outside
a method, an assignment to a `const`. These are *early errors*, and the category matters because it
decides where you can catch them: never. The only defence is a linter or a build step, which is why
`node --check` is worth running on a file before you try to debug it.

The practical difference from chapter 9's `freeze` pitfall is worth stating plainly. A frozen object
writing silently is a *runtime* behaviour that varies with strictness; a malformed getter is a
*load-time* failure that varies with nothing. One is a bug you find by testing, and the other is a bug
you cannot ship.
:::

## A method needs a receiver

<<BLOCK:lostthis>>

`cart.add("apple")` works and returns `1`, because the call has `cart` before the dot. Then
`const detached = cart.add; detached("pear")` throws
`TypeError: Cannot read properties of undefined (reading 'items')` — the function is the same object,
and the call is what changed.

The third group is the shape this actually appears in: `["pear"].forEach(cart.add)` throws the same
error, because `forEach` calls its callback with no receiver. Nothing about `forEach` is wrong; a
method passed as a value is a function without an object.

The three fixes are the rest of the block. `bind` produces a new function with the receiver baked in,
so `bound("plum")` works and `cart.items` is `["apple","plum"]`. An **arrow class field**,
`add = (item) => {...}`, captures the receiver once at construction, so a detached `c2.add` works —
`detached2("fig")` returns `1` — and `Object.hasOwn(c2, "add")` is `true`, because an arrow field is an
instance field rather than a prototype method. That is the cost: one function object per instance
instead of one shared on the prototype. And a wrapper, `(n) => cart.add("x" + n)`, keeps the call a
method call at the price of being explicit at every call site.

Which to choose depends on how the method is used. A method that will be passed around should be an
arrow field; a method that is only ever called on its object belongs on the prototype where it is
shared.

## What the checker knows about classes

<<BLOCK:typed_nominal>>

`Square implements Shape` and declares only `name`. The checker rejects it with `TS2420`, "Class
`Square` incorrectly implements interface `Shape`. Property `area` is missing" — and it points at the
declaration of `area` in the interface, so the message names both the omission and the requirement.

This is a *nominal* check in a structurally typed language, and it is worth being precise about what
that means. `implements` adds a promise that the runtime knows nothing about; the check is done at
compile time, on the declaration, and no trace of it survives into the emitted JavaScript. It catches
the omission you would otherwise find when something calls `area()` on a `Square` and gets a
`TypeError`.

<<BLOCK:typed_run>>

The passing version shows the three features TypeScript adds to classes. `abstract class Account`
cannot be constructed, and its `abstract balance()` has no body, so every subclass must supply one —
which the checker enforces. `protected readonly history` is visible to subclasses and not to callers.
And `constructor(private rate: number)` is a *parameter property*: it declares the field and assigns it
in one line, which is pure TypeScript with no runtime equivalent.

The output is the honest evidence: `C1 300` and `S1 210` from the two subclasses, `current savings` from
the exhaustive `instanceof` narrowing, and `made C2 0` for a second `Current`. All four class features
— `abstract`, `protected`, `private` and parameter properties — disappear at runtime. What is left is a
constructor function and a prototype chain, exactly as the first section described.

## Key takeaways

- **`class` is syntax over a constructor function and its prototype.** `typeof SomeClass` is `function`,
  and the methods live on `SomeClass.prototype`.
- **Instance fields are per object; methods are per class.** `Object.keys(instance)` shows the fields,
  and two instances share one method object.
- **A `#private` field is not a property.** It does not appear in `Object.keys`, `JSON.stringify`,
  spread or `in`, and only the class body can reach it.
- **A class body is always strict**, and methods declared in it are non-enumerable.
- **`super()` must run before `this` is usable**, and a derived class's field initialisers run after
  `super()` returns — which is why a constructor that calls an overridable method reads unset fields.
- **A constructor should build state and nothing else.** Use a static factory when callers want
  construct-and-initialise in one call, and a private method when a constructor must call something.
- **`instanceof` walks the prototype chain; duck typing does not.** An object with the right shape is
  still not an instance of the class.
- **An accessor is code, not a stored value.** It has a `get`/`set` and no `value`, so spread and
  `JSON.stringify` do not see it, and a getter-only property is silently read-only in sloppy mode.
- **A getter with a parameter is a parse error**, not a runtime one — no `try`/`catch` can catch it.
- **A detached method has no receiver.** `[1,2,3].forEach(t.add)` throws; use `bind`, an arrow wrapper,
  or an arrow class field.
- **TypeScript's `abstract`, `protected`, `private` and parameter properties are erased at runtime.**
  `implements` is a compile-time promise the runtime never checks.

## Practice

- [ ] Write one object twice — a constructor function with a prototype method, and the same thing with
  `class`. Show where the method lives in each, and what happens when you call each one without `new`.
- [ ] Write a base class and a subclass that overrides a method. Print the prototype chain one link at
  a time, and show that `super.method()` reaches the parent while a bare call reaches the override.
- [ ] Write a class with a `#private` field. Show that it is invisible to `Object.keys`,
  `getOwnPropertyNames`, `JSON.stringify`, spread and `in` — and that a getter is the only way out.
- [ ] Write a `Temperature` class with a validating setter and a computed getter. Show that spread and
  `JSON.stringify` produce `{}`, and explain where the accessors actually live.
- [ ] Reproduce the virtual-call bug: a base constructor that calls a method the subclass overrides.
  Then fix it twice — move the call out, and add a static factory.
- [ ] Detach a method from an instance and call it bare. Fix it three ways and say which one costs an
  extra function object per instance.

## Solutions

:::solution Exercise 1
The same object, and the one place the two spellings differ.

<<BLOCK:sol1>>

Both produce `1,2`, both have `["x","y"]` as own keys, and in both cases the method is on the prototype:
`Object.hasOwn(a, "describe")` is `false`, and `a.describe === PointFn.prototype.describe` is `true`.
That is the whole reason `class` is a *syntax* rather than a new feature.

The difference is the call without `new`. `PointFn(3, 4)` runs happily in sloppy mode and writes to the
global object, returning `undefined` — chapter 10's opening trap. `PointCls(3, 4)` throws
`TypeError: Class constructor PointCls cannot be invoked without 'new'`. And
`Object.getOwnPropertyDescriptor(PointCls, "prototype").writable` is `false`: a class's prototype
cannot be reassigned, where a function's can. The class version is the same object with the accidents
removed.
:::

:::solution Exercise 2
The override wins, and the chain explains why.

<<BLOCK:sol2>>

`c.area()` is `12.566` while `Shape.prototype.area()` is `0` — the same method name, two different
functions, and the lookup finds `Circle`'s first because it is closer in the chain. `c.toString()` is
`[circle(12.566)]`, which is the override calling `super.toString()` and wrapping the result.

The chain prints as `Circle -> Shape -> Object`, which is exactly what `instanceof` walks, so all three
tests are `true`. The `Square` subclass is the interesting case: `super.toString()` reaches `Circle`'s
version — `<[square(12.566)]>` — while `sq.area()` comes from `Circle` too, not from `Shape`, because
`Square` did not override it. `super` reaches the *next* link, not the root, which is what makes
multi-level overriding predictable.
:::

:::solution Exercise 3
A private field is not a property, so reflection cannot find it.

<<BLOCK:sol3>>

Every inspection API reports only `currency`: `Object.keys`, `getOwnPropertyNames`, `JSON.stringify`
and spread all give `{"currency":"GBP"}`, and `"#pence" in w` is `false`. The getter is the only way to
read the value, and it reports `100`.

Writing through the getter does nothing — `w.pence = 99999` leaves it at `100` — because the getter has
no setter. The method that *can* change it validates first: `deposit(-5)` and `deposit(1.5)` both throw
`RangeError`, and `deposit(50)` gives `150`. That is the difference between a private field and a
conventionally-underscored one: the invariant cannot be bypassed from outside.

The last group covers two instances with independent fields — `2` and `1000` — and a static private
counter that reaches `2` after two constructions while `Object.getOwnPropertyNames` on an instance
reports `[]`. A static private field is shared by the class and invisible to the instances.
:::

:::solution Exercise 4
Accessors run code, and that changes what reflection sees.

<<BLOCK:sol4>>

`t.celsius` is `25` and `t.fahrenheit` is `77`, and `t.fahrenheit = 212` sets the underlying celsius to
`100` — the setter converts rather than stores. Assigning a string throws
`TypeError: celsius must be a number, got warm`, which is the point of routing every write through a
setter.

The reflection group is the surprise. `Object.keys(t)` and `Object.getOwnPropertyNames(t)` are both
`[]`, and `JSON.stringify(t)` and `{ ...t }` are both `{}`. Nothing is lost — `{ c: t.celsius, f: t.fahrenheit }`
gives `{"c":100,"f":212}` — but an object whose state is private and whose interface is accessors
serialises to nothing, and that is a real bug when the object is a response body.

The descriptor explains it: the keys are `["get","set","enumerable","configurable"]`, `typeof d.get` is
`function`, and `typeof d.value` is `undefined`. An accessor has no value slot. And the last group is
the strictness trap: a getter-only property accepts a write silently in sloppy mode (`0.5` comes back)
and throws in strict mode. Always test read-only properties in strict mode, or the test proves nothing.
:::

:::solution Exercise 5
The virtual call, and both fixes.

<<BLOCK:sol5>>

The bug reproduces twice — `SalesReport.render: title = Q3 total = undefined` and the same for `Q4` —
because the base constructor calls `render()` before the subclass's `total = 0` has run. Note the title
is present and the total is not, which is the signature of this bug: the fields assigned in the *base*
constructor exist, and the fields declared in the subclass do not.

Fix 1 removes the call, so the caller sets `total` and then renders, giving
`SalesReport2.render: Q3 1200`. Fix 2 keeps one-call construction with a static factory:
`built: Q4 900` and `returned total = 900`. Both work, and the factory is the better default because it
makes the initialisation order readable.

The last group is the one case where a constructor *may* call a method: a private one. `#log` cannot be
overridden from outside the class body — a subclass cannot even name it — so the call always reaches
the method the constructor's own class defined. That is the only method call from a constructor that is
safe by construction rather than by discipline.
:::
