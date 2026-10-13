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

```js run
// Before `class` existed there was the constructor function and its
// prototype.  The class syntax is a nicer way to write exactly this.
const sep = (t) => console.log("\n-- " + t);

function Point(x, y) {
  this.x = x;
  this.y = y;
}
Point.prototype.describe = function () {
  return `${this.x},${this.y}`;
};

const p = new Point(1, 2);
sep("the three facts about `new`");
console.log("p.describe()          ", p.describe());
console.log("own keys on p         ", JSON.stringify(Object.keys(p)));
console.log("describe is on p      ", Object.hasOwn(p, "describe"));
console.log("describe is on proto  ", Object.hasOwn(Point.prototype, "describe"));
console.log("p.constructor === Point", p.constructor === Point);

sep("the chain a lookup walks");
console.log("Object.getPrototypeOf(p) === Point.prototype", Object.getPrototypeOf(p) === Point.prototype);
console.log("getPrototypeOf(Point.prototype)             ", Object.getPrototypeOf(Point.prototype) === Object.prototype);
console.log("p.toString() is inherited                   ", typeof p.toString);

sep("so a method added to the prototype later is visible to existing objects");
Point.prototype.area = function () {
  return this.x * this.y;
};
console.log("p.area()              ", p.area());

sep("and two objects made from one prototype do not share the method object");
const q = new Point(3, 4);
console.log("p.describe === q.describe", p.describe === q.describe);

sep("forgetting `new` gives this to the global object in sloppy mode");
function Broken(v) {
  this.v = v;
}
const leaked = Broken(7);
console.log("Broken(7) returns     ", String(leaked));
console.log("globalThis.v          ", globalThis.v);
delete globalThis.v;
```

```text

-- the three facts about `new`
p.describe()           1,2
own keys on p          ["x","y"]
describe is on p       false
describe is on proto   true
p.constructor === Point true

-- the chain a lookup walks
Object.getPrototypeOf(p) === Point.prototype true
getPrototypeOf(Point.prototype)              true
p.toString() is inherited                    function

-- so a method added to the prototype later is visible to existing objects
p.area()               2

-- and two objects made from one prototype do not share the method object
p.describe === q.describe true

-- forgetting `new` gives this to the global object in sloppy mode
Broken(7) returns      undefined
globalThis.v           7
```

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

```js run
// The class syntax: what goes on the prototype and what goes on the
// instance.  The distinction is where most class bugs start.
const sep = (t) => console.log("\n-- " + t);

class Counter {
  // A class body is always strict mode, with no directive needed.
  count = 0;                       // instance field, one per object
  static created = 0;              // static field, one for the class
  #step = 1;                       // private field, not enumerable

  constructor(label, step = 1) {
    this.label = label;
    this.#step = step;
    Counter.created += 1;
  }

  increment() {
    this.count += this.#step;
    return this.count;
  }

  static make(label) {
    return new Counter(label);
  }
}

const a = new Counter("a", 2);
const b = new Counter("b");

sep("methods live on the prototype, fields on the instance");
console.log("Object.keys(a)              ", JSON.stringify(Object.keys(a)));
console.log("hasOwn(a, 'increment')      ", Object.hasOwn(a, "increment"));
console.log("hasOwn(Counter.prototype, 'increment')", Object.hasOwn(Counter.prototype, "increment"));
console.log("a.increment === b.increment ", a.increment === b.increment);

sep("a private field is not a key at all");
console.log("'#step' in a                ", "#step" in a);
console.log("a.increment()               ", a.increment());
console.log("a.increment()               ", a.increment());

sep("each instance got its own copy of the field");
console.log("a.count / b.count           ", `${a.count} / ${b.count}`);
console.log("Counter.created             ", Counter.created);

sep("a static method is just a property of the constructor");
console.log("typeof Counter.make         ", typeof Counter.make);
console.log("Counter.make('c').label     ", Counter.make("c").label);
console.log("Counter.created             ", Counter.created);

sep("and the class itself is a function with the fields hung off it");
console.log("typeof Counter              ", typeof Counter);
console.log("own props of Counter        ", JSON.stringify(Object.getOwnPropertyNames(Counter)));
```

```text

-- methods live on the prototype, fields on the instance
Object.keys(a)               ["count","label"]
hasOwn(a, 'increment')       false
hasOwn(Counter.prototype, 'increment') true
a.increment === b.increment  true

-- a private field is not a key at all
'#step' in a                 false
a.increment()                2
a.increment()                4

-- each instance got its own copy of the field
a.count / b.count            4 / 0
Counter.created              2

-- a static method is just a property of the constructor
typeof Counter.make          function
Counter.make('c').label      c
Counter.created              3

-- and the class itself is a function with the fields hung off it
typeof Counter               function
own props of Counter         ["length","name","prototype","make","created"]
```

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

```js run
// Inheritance: extends, super, overriding, and what instanceof means.
const sep = (t) => console.log("\n-- " + t);

class Shape {
  constructor(name) {
    this.name = name;
  }
  area() {
    return 0;
  }
  describe() {
    return `${this.name} area ${this.area()}`;
  }
  static kind() {
    return "shape";
  }
}

class Rect extends Shape {
  constructor(w, h) {
    super("rect");           // must run before `this` is usable
    this.w = w;
    this.h = h;
  }
  area() {
    return this.w * this.h;
  }
  describe() {
    return `[${super.describe()}]`;   // super reaches the parent method
  }
}

const r = new Rect(3, 4);

sep("the chain now has one more link");
console.log("r.area()                        ", r.area());
console.log("r.describe()                    ", r.describe());
console.log("r instanceof Rect               ", r instanceof Rect);
console.log("r instanceof Shape              ", r instanceof Shape);
console.log("r instanceof Object             ", r instanceof Object);
console.log("getPrototypeOf(Rect.prototype) === Shape.prototype", Object.getPrototypeOf(Rect.prototype) === Shape.prototype);

sep("statics are inherited too, through the constructor's own prototype");
console.log("Rect.kind()                     ", Rect.kind());
console.log("Object.hasOwn(Rect, 'kind')     ", Object.hasOwn(Rect, "kind"));

sep("own fields are per instance; methods are still shared");
console.log("Object.keys(r)                  ", JSON.stringify(Object.keys(r)));
console.log("hasOwn(r, 'area')               ", Object.hasOwn(r, "area"));

sep("instanceof walks the chain, so a plain object fails it");
const fake = { name: "rect", w: 3, h: 4, area() { return 12; } };
console.log("fake instanceof Rect            ", fake instanceof Rect);
console.log("duck typing would have said yes ", typeof fake.area === "function");

sep("typeof does not know about subclasses at all");
console.log("typeof r                        ", typeof r);
console.log("r.constructor.name              ", r.constructor.name);
```

```text

-- the chain now has one more link
r.area()                         12
r.describe()                     [rect area 12]
r instanceof Rect                true
r instanceof Shape               true
r instanceof Object              true
getPrototypeOf(Rect.prototype) === Shape.prototype true

-- statics are inherited too, through the constructor's own prototype
Rect.kind()                      shape
Object.hasOwn(Rect, 'kind')      false

-- own fields are per instance; methods are still shared
Object.keys(r)                   ["name","w","h"]
hasOwn(r, 'area')                false

-- instanceof walks the chain, so a plain object fails it
fake instanceof Rect             false
duck typing would have said yes  true

-- typeof does not know about subclasses at all
typeof r                         object
r.constructor.name               Rect
```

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

```js run
// The bug this chapter is about: a base constructor calling a method the
// subclass overrides, before the subclass's own fields exist.
const sep = (t) => console.log("\n-- " + t);

class Report {
  constructor(title) {
    this.title = title;
    this.rows = [];
    this.render();                 // looks helpful; it is the bug
  }
  render() {
    console.log("render called for", this.title);
  }
}

class SalesReport extends Report {
  total = 0;                       // initialised AFTER super() returns
  render() {
    console.log("SalesReport.render: title =", this.title, "total =", this.total);
  }
}

sep("the base class alone is fine");
new Report("plain");

sep("the subclass is not");
const s = new SalesReport("Q3");
console.log("after construction, total =", s.total);

sep("field initialisation order is the reason");
class Order {
  step = "base field";
  constructor() {
    console.log("  in base constructor, this.step =", this.step);
  }
}
class Later extends Order {
  step = "derived field";
}
new Later();
console.log("this is the order: super() runs, then the derived fields, then the body");
```

```text

-- the base class alone is fine
render called for plain

-- the subclass is not
SalesReport.render: title = Q3 total = undefined
after construction, total = 0

-- field initialisation order is the reason
  in base constructor, this.step = base field
this is the order: super() runs, then the derived fields, then the body
```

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

```js run
// The fix: a constructor builds state and nothing else.  Anything that
// needs the finished object runs after the object exists.
const sep = (t) => console.log("\n-- " + t);

class Report {
  constructor(title) {
    this.title = title;
    this.rows = [];
  }
  render() {
    console.log("render called for", this.title);
  }
}

class SalesReport extends Report {
  total = 0;
  render() {
    console.log("SalesReport.render: title =", this.title, "total =", this.total);
  }
}

sep("now the caller decides when the object is ready");
const s = new SalesReport("Q3");
s.total = 1200;
s.render();

sep("a static factory keeps the convenience without the trap");
class SalesReport2 extends Report {
  total = 0;
  static build(title, total) {
    const r = new SalesReport2(title);
    r.total = total;
    r.render();
    return r;
  }
  render() {
    console.log("built:", this.title, this.total);
  }
}
const built = SalesReport2.build("Q4", 900);
console.log("returned object total =", built.total);

sep("and a private method is safe to call from the constructor");
class Safe {
  #ready = false;
  constructor() {
    this.#ready = true;
    this.#log();          // #log cannot be overridden outside the class
  }
  #log() {
    console.log("private method ran, ready =", this.#ready);
  }
}
new Safe();
```

```text

-- now the caller decides when the object is ready
SalesReport.render: title = Q3 total = 1200

-- a static factory keeps the convenience without the trap
built: Q4 900
returned object total = 900

-- and a private method is safe to call from the constructor
private method ran, ready = true
```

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

```js run
// Accessors: a property that runs code.  They look like fields and are
// not, which changes what Object.keys and spread can see.
const sep = (t) => console.log("\n-- " + t);

class Temperature {
  #celsius = 0;

  constructor(c) {
    this.celsius = c;              // goes through the setter below
  }
  get celsius() {
    return this.#celsius;
  }
  set celsius(next) {
    if (typeof next !== "number" || Number.isNaN(next)) {
      throw new TypeError(`celsius must be a number, got ${String(next)}`);
    }
    this.#celsius = next;
  }
  get fahrenheit() {
    return this.#celsius * 9 / 5 + 32;
  }
  set fahrenheit(f) {
    this.#celsius = (f - 32) * 5 / 9;
  }
}

const t = new Temperature(25);

sep("the setter runs on assignment, including inside the constructor");
console.log("t.celsius     ", t.celsius);
console.log("t.fahrenheit  ", t.fahrenheit);

sep("so it can refuse a value");
try {
  new Temperature("warm");
} catch (err) {
  console.log("new Temperature('warm')", `${err.constructor.name}: ${err.message}`);
}

sep("a getter is a property read, so it is not a key");
console.log("Object.keys(t)             ", JSON.stringify(Object.keys(t)));
console.log("getOwnPropertyNames        ", JSON.stringify(Object.getOwnPropertyNames(t)));
console.log("'celsius' in t             ", "celsius" in t);
console.log("hasOwn(t, 'celsius')       ", Object.hasOwn(t, "celsius"));
const desc = Object.getOwnPropertyDescriptor(Object.getPrototypeOf(t), "celsius");
console.log("descriptor on the proto    ", JSON.stringify(Object.keys(desc)), desc.get ? "has get" : "no get");

sep("spread and JSON do not see it, which is the classic surprise");
console.log("JSON.stringify(t)          ", JSON.stringify(t));
console.log("{ ...t }                   ", JSON.stringify({ ...t }));
console.log("explicitly, it does        ", JSON.stringify({ c: t.celsius }));

sep("a getter with no setter is read-only -- and sloppy mode hides that");
const readOnly = { get half() { return 0.5; } };
readOnly.half = 1;                    // this module is not strict
console.log("after the write, sloppy     ", readOnly.half, "(the write vanished)");

(function () {
  "use strict";
  try {
    readOnly.half = 1;
  } catch (err) {
    console.log("after the write, strict     ", `${err.constructor.name}: ${err.message}`);
  }
})();

sep("and a getter that throws looks like the property itself failed");
const hostile = { get boom() { throw new RangeError("out of range"); } };
try {
  hostile.boom;
} catch (err) {
  console.log("hostile.boom               ", `${err.constructor.name}: ${err.message}`);
}

sep("static accessors work the same way, and can hold class-wide state");
class Registry {
  static #names = [];
  static get count() {
    return Registry.#names.length;
  }
  static add(name) {
    Registry.#names.push(name);
    return Registry.count;
  }
}
Registry.add("a");
console.log("Registry.count after 1 add ", Registry.add("b"));
console.log("descriptor on the class    ", typeof Object.getOwnPropertyDescriptor(Registry, "count").get);
```

```text

-- the setter runs on assignment, including inside the constructor
t.celsius      25
t.fahrenheit   77

-- so it can refuse a value
new Temperature('warm') TypeError: celsius must be a number, got warm

-- a getter is a property read, so it is not a key
Object.keys(t)              []
getOwnPropertyNames         []
'celsius' in t              true
hasOwn(t, 'celsius')        false
descriptor on the proto     ["get","set","enumerable","configurable"] has get

-- spread and JSON do not see it, which is the classic surprise
JSON.stringify(t)           {}
{ ...t }                    {}
explicitly, it does         {"c":25}

-- a getter with no setter is read-only -- and sloppy mode hides that
after the write, sloppy      0.5 (the write vanished)
after the write, strict      TypeError: Cannot set property half of #<Object> which has only a getter

-- and a getter that throws looks like the property itself failed
hostile.boom                RangeError: out of range

-- static accessors work the same way, and can hold class-wide state
Registry.count after 1 add  2
descriptor on the class     function
```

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

```js bad
// A getter takes no parameters.  Writing one with a parameter is not a
// runtime failure -- the file never parses, so nothing in it runs at all.
const bad = { get x(a) { return a; } };
console.log("this line never runs", bad.x);
```

```text
SyntaxError: Getter must not have any formal parameters.
```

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

```js run
// A method is a function that needs a receiver.  Detach it and the
// receiver is gone -- three ways to keep it.
const sep = (t) => console.log("\n-- " + t);

class Cart {
  items = [];
  constructor(owner) {
    this.owner = owner;
  }
  add(item) {
    this.items.push(item);
    return this.items.length;
  }
}

const cart = new Cart("Ada");

sep("called as a method, `this` is the object");
console.log("cart.add('apple')     ", cart.add("apple"));

sep("detached and called, `this` is undefined and it throws");
const detached = cart.add;
try {
  detached("pear");
} catch (err) {
  console.log("detached('pear')      ", `${err.constructor.name}: ${err.message}`);
}

sep("a callback is a detached call, even though it does not look like one");
try {
  ["pear"].forEach(cart.add);
} catch (err) {
  console.log("forEach(cart.add)     ", `${err.constructor.name}: ${err.message}`);
}

sep("fix 1: bind, which produces a new function with the receiver baked in");
const bound = cart.add.bind(cart);
console.log("bound('plum')         ", bound("plum"));
console.log("items                 ", JSON.stringify(cart.items));

sep("fix 2: an arrow property, which captures the receiver once");
class Cart2 {
  items = [];
  add = (item) => {
    this.items.push(item);
    return this.items.length;
  };
}
const c2 = new Cart2();
const detached2 = c2.add;
console.log("detached2('fig')      ", detached2("fig"));
console.log("items                 ", JSON.stringify(c2.items));
console.log("own, not on prototype ", Object.hasOwn(c2, "add"));

sep("fix 3: a wrapper, which keeps the call a method call");
console.log("[1, 2].map((n) => cart.add('x' + n))", JSON.stringify([1, 2].map((n) => cart.add("x" + n))));
console.log("items                 ", JSON.stringify(cart.items));
```

```text

-- called as a method, `this` is the object
cart.add('apple')      1

-- detached and called, `this` is undefined and it throws
detached('pear')       TypeError: Cannot read properties of undefined (reading 'items')

-- a callback is a detached call, even though it does not look like one
forEach(cart.add)      TypeError: Cannot read properties of undefined (reading 'items')

-- fix 1: bind, which produces a new function with the receiver baked in
bound('plum')          2
items                  ["apple","plum"]

-- fix 2: an arrow property, which captures the receiver once
detached2('fig')       1
items                  ["fig"]
own, not on prototype  true

-- fix 3: a wrapper, which keeps the call a method call
[1, 2].map((n) => cart.add('x' + n)) [3,4]
items                  ["apple","plum","x1","x2"]
```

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

```ts bad
// `implements` is the check the runtime does not do.  A class that claims
// an interface must actually have every member of it.
interface Shape {
  area(): number;
  name: string;
}

class Circle implements Shape {
  name = "circle";
  constructor(private readonly radius: number) {}

  area(): number {
    return Math.PI * this.radius ** 2;
  }
}

const c = new Circle(1);
console.log("circle area", c.area().toFixed(2));

class Square implements Shape {
  name = "square";
}
```

```text
Main.ts(20,7): error TS2420: Class 'Square' incorrectly implements interface 'Shape'.
  Property 'area' is missing in type 'Square' but required in type 'Shape'.
```

`Square implements Shape` and declares only `name`. The checker rejects it with `TS2420`, "Class
`Square` incorrectly implements interface `Shape`. Property `area` is missing" — and it points at the
declaration of `area` in the interface, so the message names both the omission and the requirement.

This is a *nominal* check in a structurally typed language, and it is worth being precise about what
that means. `implements` adds a promise that the runtime knows nothing about; the check is done at
compile time, on the declaration, and no trace of it survives into the emitted JavaScript. It catches
the omission you would otherwise find when something calls `area()` on a `Square` and gets a
`TypeError`.

```ts run
// The three class features TypeScript adds: `abstract`, `protected`, and
// parameter properties.  All three disappear at runtime.
abstract class Account {
  protected readonly history: number[] = [];
  #id: string;

  constructor(id: string) {
    this.#id = id;
  }

  get id(): string {
    return this.#id;
  }

  deposit(amount: number): void {
    this.history.push(amount);
  }

  // An abstract method has no body; every subclass must supply one.
  abstract balance(): number;
}

class Current extends Account {
  private overdraft: number;

  constructor(id: string, overdraft = 0) {
    super(id);
    this.overdraft = overdraft;
  }

  balance(): number {
    return this.history.reduce((acc, n) => acc + n, 0) + this.overdraft;
  }
}

class Savings extends Account {
  constructor(id: string, private rate: number) {
    super(id);
  }

  balance(): number {
    const sum = this.history.reduce((acc, n) => acc + n, 0);
    return sum * (1 + this.rate);
  }
}

const accounts: Account[] = [new Current("C1", 100), new Savings("S1", 0.05)];
for (const a of accounts) {
  a.deposit(200);
  console.log(a.id, a.balance());
}

// The union is checked exhaustively, so a new subclass would be a compile
// error here rather than a silent `undefined`.
type Kind = Current | Savings;
function label(k: Kind): string {
  return k instanceof Savings ? "savings" : "current";
}
console.log(accounts.map((a) => label(a as Kind)).join(" "));

// `Account` cannot be constructed, which the checker enforces.
const made: Account = new Current("C2");
console.log("made", made.id, made.balance());
```

```text
C1 300
S1 210
current savings
made C2 0
```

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

```js run
// Exercise 1: the same object twice -- once with a constructor function
// and its prototype, once with class syntax.
const sep = (t) => console.log("\n-- " + t);

function PointFn(x, y) {
  this.x = x;
  this.y = y;
}
PointFn.prototype.describe = function () {
  return `${this.x},${this.y}`;
};

class PointCls {
  constructor(x, y) {
    this.x = x;
    this.y = y;
  }
  describe() {
    return `${this.x},${this.y}`;
  }
}

const a = new PointFn(1, 2);
const b = new PointCls(1, 2);

sep("both produce the same shape");
console.log("a.describe()      ", a.describe());
console.log("b.describe()      ", b.describe());
console.log("own keys a / b    ", JSON.stringify(Object.keys(a)), JSON.stringify(Object.keys(b)));

sep("in both, the method is on the prototype, not the instance");
console.log("hasOwn(a, describe)", Object.hasOwn(a, "describe"));
console.log("hasOwn(b, describe)", Object.hasOwn(b, "describe"));
console.log("a.describe === PointFn.prototype.describe", a.describe === PointFn.prototype.describe);
console.log("b.describe === PointCls.prototype.describe", b.describe === PointCls.prototype.describe);

sep("and the two differ in how they can be called");
try {
  PointFn(3, 4);
  console.log("PointFn(3, 4) called without new: no error in sloppy mode");
} catch (err) {
  console.log("PointFn without new", err.constructor.name);
}
try {
  PointCls(3, 4);
} catch (err) {
  console.log("PointCls without new", `${err.constructor.name}: ${err.message}`);
}

sep("a class is a function, but its body is always strict and its prototype is not writable");
console.log("typeof PointCls   ", typeof PointCls);
const desc = Object.getOwnPropertyDescriptor(PointCls, "prototype");
console.log("prototype writable", desc.writable);
```

```text

-- both produce the same shape
a.describe()       1,2
b.describe()       1,2
own keys a / b     ["x","y"] ["x","y"]

-- in both, the method is on the prototype, not the instance
hasOwn(a, describe) false
hasOwn(b, describe) false
a.describe === PointFn.prototype.describe true
b.describe === PointCls.prototype.describe true

-- and the two differ in how they can be called
PointFn(3, 4) called without new: no error in sloppy mode
PointCls without new TypeError: Class constructor PointCls cannot be invoked without 'new'

-- a class is a function, but its body is always strict and its prototype is not writable
typeof PointCls    function
prototype writable false
```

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

```js run
// Exercise 2: a subclass, an override, and what the chain says about it.
const sep = (t) => console.log("\n-- " + t);

class Shape {
  constructor(name) {
    this.name = name;
  }
  area() {
    return 0;
  }
  toString() {
    return `${this.name}(${this.area()})`;
  }
}

class Circle extends Shape {
  constructor(r) {
    super("circle");
    this.r = r;
  }
  area() {
    return Number((Math.PI * this.r ** 2).toFixed(3));
  }
  toString() {
    return `[${super.toString()}]`;
  }
}

const c = new Circle(2);

sep("the override is found before the parent's version");
console.log("c.area()          ", c.area());
console.log("Shape.prototype.area()", Shape.prototype.area());
console.log("c.toString()      ", c.toString());

sep("instanceof walks the chain, so both names are true");
console.log("c instanceof Circle", c instanceof Circle);
console.log("c instanceof Shape ", c instanceof Shape);
console.log("c instanceof Object", c instanceof Object);

sep("the chain itself, one link at a time");
let proto = Object.getPrototypeOf(c);
const names = [];
while (proto !== null) {
  names.push(proto.constructor ? proto.constructor.name : "null-prototype");
  proto = Object.getPrototypeOf(proto);
}
console.log("chain             ", names.join(" -> "));

sep("and `super` reaches the parent's method, not the grandparent's");
class Square extends Circle {
  constructor(side) {
    super(side / 2);
    this.name = "square";
  }
  toString() {
    return `<${super.toString()}>`;
  }
}
const sq = new Square(4);
console.log("sq.toString()     ", sq.toString());
console.log("sq.area()         ", sq.area(), "(from Circle, not Shape)");
console.log("own keys          ", JSON.stringify(Object.keys(sq)));
```

```text

-- the override is found before the parent's version
c.area()           12.566
Shape.prototype.area() 0
c.toString()       [circle(12.566)]

-- instanceof walks the chain, so both names are true
c instanceof Circle true
c instanceof Shape  true
c instanceof Object true

-- the chain itself, one link at a time
chain              Circle -> Shape -> Object

-- and `super` reaches the parent's method, not the grandparent's
sq.toString()      <[square(12.566)]>
sq.area()          12.566 (from Circle, not Shape)
own keys           ["name","r"]
```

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

```js run
// Exercise 3: a private field is not a property at all, so nothing that
// inspects properties can see it.
const sep = (t) => console.log("\n-- " + t);

class Wallet {
  #pence;
  currency = "GBP";

  constructor(pence) {
    this.#pence = pence;
  }
  get pence() {
    return this.#pence;
  }
  deposit(amount) {
    if (!Number.isInteger(amount) || amount <= 0) {
      throw new RangeError(`amount must be a positive integer, got ${amount}`);
    }
    this.#pence += amount;
    return this.#pence;
  }
}

const w = new Wallet(100);

sep("the private field is invisible to every reflection API");
console.log("Object.keys            ", JSON.stringify(Object.keys(w)));
console.log("getOwnPropertyNames    ", JSON.stringify(Object.getOwnPropertyNames(w)));
console.log("JSON.stringify         ", JSON.stringify(w));
console.log("{ ...w }               ", JSON.stringify({ ...w }));
console.log("'#pence' in w          ", "#pence" in w);
console.log("w.pence (the getter)   ", w.pence);

sep("and it cannot be written from outside");
w.pence = 99999;
console.log("after w.pence = 99999  ", w.pence, "(the getter has no setter)");

sep("the setter's validation runs, so a bad value is refused");
try {
  w.deposit(-5);
} catch (err) {
  console.log("deposit(-5)            ", `${err.constructor.name}: ${err.message}`);
}
try {
  w.deposit(1.5);
} catch (err) {
  console.log("deposit(1.5)           ", `${err.constructor.name}: ${err.message}`);
}
console.log("deposit(50)            ", w.deposit(50));

sep("two instances have two independent private fields");
const a = new Wallet(1);
const b = new Wallet(1000);
a.deposit(1);
console.log("a.pence, b.pence       ", a.pence, b.pence);

sep("a static private field is shared by the class, not the instances");
class Counter {
  static #made = 0;
  constructor() {
    Counter.#made += 1;
  }
  static get made() {
    return Counter.#made;
  }
}
new Counter();
new Counter();
console.log("Counter.made           ", Counter.made);
console.log("on an instance?        ", Object.getOwnPropertyNames(new Counter()));
```

```text

-- the private field is invisible to every reflection API
Object.keys             ["currency"]
getOwnPropertyNames     ["currency"]
JSON.stringify          {"currency":"GBP"}
{ ...w }                {"currency":"GBP"}
'#pence' in w           false
w.pence (the getter)    100

-- and it cannot be written from outside
after w.pence = 99999   100 (the getter has no setter)

-- the setter's validation runs, so a bad value is refused
deposit(-5)             RangeError: amount must be a positive integer, got -5
deposit(1.5)            RangeError: amount must be a positive integer, got 1.5
deposit(50)             150

-- two instances have two independent private fields
a.pence, b.pence        2 1000

-- a static private field is shared by the class, not the instances
Counter.made            2
on an instance?         []
```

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

```js run
// Exercise 4: an accessor is code that runs, not a stored value.
const sep = (t) => console.log("\n-- " + t);

class Temperature {
  #celsius = 0;

  constructor(c) {
    this.celsius = c;
  }
  get celsius() {
    return this.#celsius;
  }
  set celsius(next) {
    if (typeof next !== "number" || Number.isNaN(next)) {
      throw new TypeError(`celsius must be a number, got ${String(next)}`);
    }
    this.#celsius = next;
  }
  get fahrenheit() {
    return this.#celsius * 9 / 5 + 32;
  }
  set fahrenheit(f) {
    this.#celsius = (f - 32) * 5 / 9;
  }
}

const t = new Temperature(25);

sep("the setter runs on every assignment, including the one in the constructor");
console.log("t.celsius            ", t.celsius);
console.log("t.fahrenheit         ", t.fahrenheit);
t.fahrenheit = 212;
console.log("after fahrenheit=212 ", t.celsius);

sep("so it can refuse a value");
try {
  t.celsius = "warm";
} catch (err) {
  console.log("t.celsius = 'warm'   ", `${err.constructor.name}: ${err.message}`);
}

sep("a getter is not an own property, so spread and JSON miss it");
console.log("Object.keys(t)       ", JSON.stringify(Object.keys(t)));
console.log("getOwnPropertyNames  ", JSON.stringify(Object.getOwnPropertyNames(t)));
console.log("JSON.stringify(t)    ", JSON.stringify(t));
console.log("{ ...t }             ", JSON.stringify({ ...t }));
console.log("explicitly           ", JSON.stringify({ c: t.celsius, f: t.fahrenheit }));

sep("the descriptor lives on the prototype, and it has a get");
const d = Object.getOwnPropertyDescriptor(Object.getPrototypeOf(t), "celsius");
console.log("keys of the descriptor", JSON.stringify(Object.keys(d)));
console.log("typeof d.get          ", typeof d.get);
console.log("typeof d.value        ", typeof d.value, "(accessors have no value slot)");

sep("and a getter with no setter is read-only -- silently, in sloppy mode");
const ro = { get half() { return 0.5; } };
ro.half = 1;
console.log("sloppy write          ", ro.half, "(the write vanished)");
(function () {
  "use strict";
  try {
    ro.half = 1;
  } catch (err) {
    console.log("strict write          ", err.constructor.name);
  }
})();
```

```text

-- the setter runs on every assignment, including the one in the constructor
t.celsius             25
t.fahrenheit          77
after fahrenheit=212  100

-- so it can refuse a value
t.celsius = 'warm'    TypeError: celsius must be a number, got warm

-- a getter is not an own property, so spread and JSON miss it
Object.keys(t)        []
getOwnPropertyNames   []
JSON.stringify(t)     {}
{ ...t }              {}
explicitly            {"c":100,"f":212}

-- the descriptor lives on the prototype, and it has a get
keys of the descriptor ["get","set","enumerable","configurable"]
typeof d.get           function
typeof d.value         undefined (accessors have no value slot)

-- and a getter with no setter is read-only -- silently, in sloppy mode
sloppy write           0.5 (the write vanished)
strict write           TypeError
```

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

```js run
// Exercise 5: a class that calls an overridable method from its
// constructor, and the two ways to make it safe.
const sep = (t) => console.log("\n-- " + t);

sep("the bug: the base constructor runs before the subclass's fields exist");
class Report {
  constructor(title) {
    this.title = title;
    this.rows = [];
    this.render();
  }
  render() {
    console.log("  Report.render:", this.title);
  }
}

class SalesReport extends Report {
  total = 0;
  render() {
    console.log("  SalesReport.render: title =", this.title, "total =", this.total);
  }
}

new Report("plain");
new SalesReport("Q3");
console.log("after construction, total =", new SalesReport("Q4").total);

sep("fix 1: the constructor builds state and nothing else");
class Report2 {
  constructor(title) {
    this.title = title;
    this.rows = [];
  }
  render() {
    console.log("  Report2.render:", this.title);
  }
}
class SalesReport2 extends Report2 {
  total = 0;
  render() {
    console.log("  SalesReport2.render:", this.title, this.total);
  }
}
const r = new SalesReport2("Q3");
r.total = 1200;
r.render();

sep("fix 2: a static factory, which keeps the one-call convenience");
class SalesReport3 extends Report2 {
  total = 0;
  static build(title, total) {
    const out = new SalesReport3(title);
    out.total = total;
    out.render();
    return out;
  }
  render() {
    console.log("  built:", this.title, this.total);
  }
}
const built = SalesReport3.build("Q4", 900);
console.log("returned total =", built.total);

sep("and a private method is safe to call from the constructor");
class Safe {
  #ready = false;
  constructor() {
    this.#ready = true;
    this.#log();
  }
  #log() {
    console.log("  private method ran, ready =", this.#ready);
  }
}
new Safe();
console.log("a #method cannot be overridden from outside the class body, so the");
console.log("virtual-call problem does not arise for it");
```

```text

-- the bug: the base constructor runs before the subclass's fields exist
  Report.render: plain
  SalesReport.render: title = Q3 total = undefined
  SalesReport.render: title = Q4 total = undefined
after construction, total = 0

-- fix 1: the constructor builds state and nothing else
  SalesReport2.render: Q3 1200

-- fix 2: a static factory, which keeps the one-call convenience
  built: Q4 900
returned total = 900

-- and a private method is safe to call from the constructor
  private method ran, ready = true
a #method cannot be overridden from outside the class body, so the
virtual-call problem does not arise for it
```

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
