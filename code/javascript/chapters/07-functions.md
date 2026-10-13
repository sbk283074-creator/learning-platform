---
chapter: 7
part: 1
title: Functions
summary: Learn the three spellings and the one that is hoisted, how defaults and rest parameters actually bind, the four rules that decide `this`, why an arrow function is not a short function, and what a detached method costs.
minutes: 60
tags: [functions, this, arrow-functions, bind, parameters, purity]
---

A function is the unit everything else in this book is built from, and JavaScript gives you three
spellings for it that are not interchangeable. They differ in when they are created, what `this`
means inside them, and whether they can be used as a constructor. This chapter is about those
differences, and about the one mistake that produces more confusing bugs than any other in the
language: handing a method to something that calls it without its receiver.

## Three spellings, and the one that is hoisted

```js run
// Declaration, expression, arrow -- and the one that is hoisted.
const sep = (t) => console.log("\n-- " + t);

sep("a declaration is hoisted with its body");
console.log("declared(2)".padEnd(20), declared(2));
function declared(n) {
  return n * 2;
}

sep("a var-bound expression is hoisted without its value");
try {
  console.log("expressed(2)".padEnd(20), expressed(2));
} catch (err) {
  console.log("expressed(2)".padEnd(20), `${err.constructor.name}: ${err.message}`);
}
var expressed = function (n) {
  return n * 2;
};
console.log("after the assignment".padEnd(20), expressed(2));

sep("three spellings, three names and arities");
function a(n) {
  return n + 1;
}
const b = function (n) {
  return n + 1;
};
const c = (n) => n + 1;
console.log("a(1) b(1) c(1)".padEnd(20), a(1), b(1), c(1));
console.log("typeof".padEnd(20), typeof a, typeof b, typeof c);
console.log("name".padEnd(20), a.name, b.name, c.name);
console.log("length".padEnd(20), a.length, b.length, c.length);
```

```text

-- a declaration is hoisted with its body
declared(2)          4

-- a var-bound expression is hoisted without its value
expressed(2)         TypeError: expressed is not a function
after the assignment 4

-- three spellings, three names and arities
a(1) b(1) c(1)       2 2 2
typeof               function function function
name                 a b c
length               1 1 1
```

The first two groups are about *when* the name is usable. A function declaration is hoisted with its
body attached, so `declared(2)` works on a line above the `function` keyword. A function expression
assigned to `var` is hoisted without its value, so the same call one line early reaches `undefined` and
throws `TypeError: expressed is not a function`. The assignment happens where you wrote it, not at the
top.

The third group is the reason the three spellings look more different than they are. `a`, `b` and `c`
are the same function written three ways, and they agree on everything observable: all three return
`2`, all three report `typeof` as `function`, and all three have a `length` of `1`. The differences
are not in what they compute. They are in `this`, in `arguments`, in whether they can be constructed,
and in whether their name is bound inside their own body.

## Parameters

```js run
// Parameters: defaults, rest, and the difference between an array and
// something that merely looks like one.
const sep = (t) => console.log("\n-- " + t);

function withDefaults(a, b = a * 2, c = 0) {
  return JSON.stringify([a, b, c]);
}

sep("a default may refer to an earlier parameter");
console.log("withDefaults(3)".padEnd(30), withDefaults(3));
console.log("withDefaults(3, 9)".padEnd(30), withDefaults(3, 9));
console.log("withDefaults(3, undefined, 7)".padEnd(30), withDefaults(3, undefined, 7));
console.log("withDefaults(3, null, 7)".padEnd(30), withDefaults(3, null, 7));

sep("a default fires on undefined, not on any falsy value");
function f(x = "default") {
  return x;
}
console.log("f(undefined)".padEnd(30), f(undefined));
console.log("f(null)".padEnd(30), f(null));
console.log("f(0)".padEnd(30), f(0));
console.log('f("")'.padEnd(30), JSON.stringify(f("")));
console.log("f(NaN)".padEnd(30), f(NaN));

sep("rest collects the tail into a real array");
function sum(...nums) {
  return nums.reduce((acc, n) => acc + n, 0);
}
console.log("sum()".padEnd(30), sum());
console.log("sum(1, 2, 3)".padEnd(30), sum(1, 2, 3));
console.log("sum.length".padEnd(30), sum.length);
console.log("Array.isArray(inside)".padEnd(30), Array.isArray([]));

sep("arguments is array-like, not an array");
function old() {
  console.log("typeof arguments".padEnd(30), typeof arguments);
  console.log("Array.isArray(arguments)".padEnd(30), Array.isArray(arguments));
  console.log("has .map".padEnd(30), typeof arguments.map);
  return Array.from(arguments).join(",");
}
console.log("old(1, 2, 3)".padEnd(30), old(1, 2, 3));

sep("a destructured parameter is a pattern, not a list");
function distance({ x: x1, y: y1 }, { x: x2, y: y2 } = { x: 0, y: 0 }) {
  return Math.hypot(x2 - x1, y2 - y1);
}
console.log("distance(a)".padEnd(30), distance({ x: 3, y: 4 }));
console.log("distance(a, b)".padEnd(30), distance({ x: 0, y: 0 }, { x: 3, y: 4 }));
```

```text

-- a default may refer to an earlier parameter
withDefaults(3)                [3,6,0]
withDefaults(3, 9)             [3,9,0]
withDefaults(3, undefined, 7)  [3,6,7]
withDefaults(3, null, 7)       [3,null,7]

-- a default fires on undefined, not on any falsy value
f(undefined)                   default
f(null)                        null
f(0)                           0
f("")                          ""
f(NaN)                         NaN

-- rest collects the tail into a real array
sum()                          0
sum(1, 2, 3)                   6
sum.length                     0
Array.isArray(inside)          true

-- arguments is array-like, not an array
typeof arguments               object
Array.isArray(arguments)       false
has .map                       undefined
old(1, 2, 3)                   1,2,3

-- a destructured parameter is a pattern, not a list
distance(a)                    5
distance(a, b)                 5
```

Defaults are evaluated at call time, left to right, and a later default may refer to an earlier
parameter — which is why `withDefaults(3)` gives `[3,6,0]`: `b` defaults to `a * 2`, and `c` to `0`.
The second and third lines are the ones to remember. Passing `undefined` explicitly triggers the
default, so `withDefaults(3, undefined, 7)` gives `[3,6,7]` — and passing `null` does not, so
`withDefaults(3, null, 7)` gives `[3,null,7]`. A default is a test for `undefined`, not for "missing"
and not for "falsy".

That distinction is the second group, and it is the same rule chapter 6 gave for `??`. `f(null)` is
`null`, `f(0)` is `0`, `f("")` is the empty string and `f(NaN)` is `NaN`. Only `undefined` triggers
the default. So a default is a poor choice for "supply a fallback when the caller passes nothing
useful" — for that you want `??` inside the body, and the difference is exactly the `null` row.

Rest parameters are the third group, and they are a real array: `sum.length` is `0` because a rest
parameter is not counted in the arity, `Array.isArray` on the collected values is `true`, and the
`.reduce` call works directly. Compare `arguments`, which is *array-like*: `typeof` is `object`,
`Array.isArray` is `false`, and there is no `.map` — so the old idiom had to convert with
`Array.from(arguments)` before it could use array methods. Rest parameters exist so that you never
need `arguments` again, and they have the further advantage of working in arrow functions.

The last pair is a reminder that a destructured parameter is a *pattern*, not a list. `distance` takes
one object with `x` and `y`, and its second parameter has a whole-object default, so
`distance({x: 3, y: 4})` computes the distance from the origin and returns `5`. Reading the call site
alone will not tell you that; the signature is doing real work.

## Arrow functions are not short functions

An arrow function is a function with *no* `this`, *no* `arguments` and *no* constructor.

```js run
// An arrow function is not a shorter function.  It is a function with no
// this, no arguments and no constructor.
const sep = (t) => console.log("\n-- " + t);

const obj = {
  name: "obj",
  regular() {
    return this.name;
  },
  arrow: () => this?.name ?? "no this of its own",
};

sep("an arrow has no this of its own");
console.log("obj.regular()".padEnd(24), obj.regular());
console.log("obj.arrow()".padEnd(24), obj.arrow());

sep("so it closes over the this of where it was written");
const holder = {
  name: "holder",
  make() {
    return { name: "inner", viaArrow: () => this.name };
  },
};
const m = holder.make();
console.log("m.name".padEnd(24), m.name);
console.log("m.viaArrow()".padEnd(24), m.viaArrow());

sep("no arguments of its own either -- it inherits");
function outer() {
  const inner = () => typeof arguments;
  return inner();
}
console.log("outer(1, 2, 3)".padEnd(24), outer(1, 2, 3));

sep("and it cannot be constructed");
const arrow = () => 1;
try {
  new arrow();
} catch (err) {
  console.log("new arrow()".padEnd(24), `${err.constructor.name}: ${err.message}`);
}

sep("no prototype property at all");
function regular() {}
console.log("regular.prototype".padEnd(24), typeof regular.prototype);
console.log("arrow.prototype".padEnd(24), typeof arrow.prototype);
```

```text

-- an arrow has no this of its own
obj.regular()            obj
obj.arrow()              no this of its own

-- so it closes over the this of where it was written
m.name                   inner
m.viaArrow()             holder

-- no arguments of its own either -- it inherits
outer(1, 2, 3)           object

-- and it cannot be constructed
new arrow()              TypeError: arrow is not a constructor

-- no prototype property at all
regular.prototype        object
arrow.prototype          undefined
```

`obj.arrow()` returns `no this of its own` rather than `obj`. The arrow did not lose its receiver —
it never had one. It closed over the `this` of the scope where it was *written*, which here is the
module, where there is no receiver at all.

The second group shows that this is a feature. `holder.make()` returns an object whose `viaArrow` is
an arrow written inside `make`, so it captures `make`'s `this` — which is `holder`. Calling
`m.viaArrow()` gives `holder`, not `m` and not `undefined`. That is the whole reason arrows exist:
they let a callback see the enclosing `this` without a `const self = this` line or a `.bind()`.

The last two groups are the costs. An arrow inherits `arguments` from its enclosing function rather
than having its own, so `outer(1, 2, 3)` reports `object` — the outer function's `arguments`. And an
arrow has no `prototype` property, so `new arrow()` throws `TypeError: arrow is not a constructor`.
Use an arrow for callbacks; use a `function` or a method when you need `this`, `arguments` or a
constructor.

## The four rules for `this`

`this` is not "the current object". It is decided at *call* time by how the function was reached, in
a fixed order of precedence.

```js run
"use strict";
// The four ways `this` gets its value, in the order the spec tries them.
const sep = (t) => console.log("\n-- " + t);

const counter = {
  n: 0,
  bump() {
    this.n += 1;
    return this.n;
  },
};

sep("1. called as a method: this is the object before the dot");
console.log("counter.bump()".padEnd(30), counter.bump());
console.log("counter.bump()".padEnd(30), counter.bump());
console.log("counter.n".padEnd(30), counter.n);

sep("2. called bare: this is undefined in strict mode");
const loose = counter.bump;
try {
  loose();
} catch (err) {
  console.log("loose()".padEnd(30), `${err.constructor.name}: ${err.message}`);
}

sep("3. call and apply set this explicitly");
console.log("bump.call({n:10})".padEnd(30), counter.bump.call({ n: 10 }));
console.log("bump.apply({n:20})".padEnd(30), counter.bump.apply({ n: 20 }));

sep("4. bind returns a new function with this fixed for good");
const bound = counter.bump.bind({ n: 100 });
console.log("bound()".padEnd(30), bound());
console.log("bound() again".padEnd(30), bound());
console.log("bound.call({n:0}) is ignored".padEnd(30), bound.call({ n: 0 }));

sep("new is not on that list -- it wins over everything");
function Point(x, y) {
  this.x = x;
  this.y = y;
}
const p = new Point(3, 4);
console.log("p.x, p.y".padEnd(30), p.x, p.y);
console.log("p instanceof Point".padEnd(30), p instanceof Point);
try {
  Point(5, 6);
} catch (err) {
  console.log("Point(5, 6) without new".padEnd(30), `${err.constructor.name}: ${err.message}`);
}
console.log("this in a sloppy-mode bare call".padEnd(30), (function () { return this; })() === undefined);
```

```text

-- 1. called as a method: this is the object before the dot
counter.bump()                 1
counter.bump()                 2
counter.n                      2

-- 2. called bare: this is undefined in strict mode
loose()                        TypeError: Cannot read properties of undefined (reading 'n')

-- 3. call and apply set this explicitly
bump.call({n:10})              11
bump.apply({n:20})             21

-- 4. bind returns a new function with this fixed for good
bound()                        101
bound() again                  102
bound.call({n:0}) is ignored   103

-- new is not on that list -- it wins over everything
p.x, p.y                       3 4
p instanceof Point             true
Point(5, 6) without new        TypeError: Cannot set properties of undefined (setting 'x')
this in a sloppy-mode bare call true
```

The rules, in the order the language tries them:

1. **Called as a method** — `counter.bump()` — `this` is the object before the dot. Two calls give
   `1` then `2`, and `counter.n` confirms the object was really mutated.
2. **Called bare** — `const loose = counter.bump; loose()` — there is no object before a dot, so in
   strict mode `this` is `undefined` and the body throws. In sloppy mode it would be the global
   object instead, which is worse: the write would succeed and land somewhere you never look.
3. **`call` and `apply`** — `this` is whatever you pass as the first argument, so
   `bump.call({n: 10})` returns `11`.
4. **`bind`** — returns a *new* function with `this` fixed permanently. `bound()` gives `101`, `102`,
   `103`, and `bound.call({n: 0})` is ignored: `bind` wins over `call`.

And one that is not on the list, because it is not a way of *calling* a function: **`new`**. A
constructor call creates a fresh object and makes `this` that object, whatever `call` or `bind` might
have said. The last two lines are the trap that makes `new` worth mentioning — calling a constructor
without `new` leaves `this` undefined in strict mode, so `Point(5, 6)` throws rather than quietly
writing to the global object.

## `bind`, and what it cannot do

```js run
"use strict";
// bind fixes arguments in order, which is what makes partial application
// work -- and also what limits it.
const sep = (t) => console.log("\n-- " + t);

function tag(prefix, glue, ...parts) {
  return prefix + parts.join(glue);
}

sep("bind with no arguments just fixes this");
const plain = tag.bind(null);
console.log("plain('a-', '-', 1, 2)".padEnd(30), plain("a-", "-", 1, 2));

sep("bind with leading arguments fixes them, left to right");
const log = tag.bind(null, "[app] ", " ");
console.log("log(1, 2, 3)".padEnd(30), log(1, 2, 3));
console.log("log('x')".padEnd(30), log("x"));

sep("you cannot leave a hole in the middle");
const glued = tag.bind(null, "P");
console.log("glued('-', 'x', 'y')".padEnd(30), glued("-", "x", "y"));

sep("so the hole goes last, and the wrapper fills it");
function partial(fn, ...fixed) {
  return (...rest) => fn(...fixed, ...rest);
}
const dashed = partial(tag, "[log] ", " | ");
console.log("dashed(1, 2)".padEnd(30), dashed(1, 2));
console.log("dashed()".padEnd(30), dashed());

sep("a bound function reports a smaller length");
console.log("tag.length".padEnd(30), tag.length);
console.log("log.length".padEnd(30), log.length);
console.log("tag.name / log.name".padEnd(30), tag.name, log.name);
```

```text

-- bind with no arguments just fixes this
plain('a-', '-', 1, 2)         a-1-2

-- bind with leading arguments fixes them, left to right
log(1, 2, 3)                   [app] 1 2 3
log('x')                       [app] x

-- you cannot leave a hole in the middle
glued('-', 'x', 'y')           Px-y

-- so the hole goes last, and the wrapper fills it
dashed(1, 2)                   [log] 1 | 2
dashed()                       [log] 

-- a bound function reports a smaller length
tag.length                     2
log.length                     0
tag.name / log.name            tag bound tag
```

`bind` fixes `this` and then fixes arguments *from the left*, in order. `plain` has only `this` bound,
so it behaves like `tag`. `log` has two arguments bound, so `log(1, 2, 3)` is `tag("[app] ", " ", 1, 2, 3)`
and gives `[app] 1 2 3`.

The third group is the limitation: you cannot leave a hole. `glued` has `prefix` fixed to `P`, and the
next argument it receives is taken as `glue`, so `glued("-", "x", "y")` gives `Px-y` — the `-` was
consumed as the glue, not as a part. If you need a placeholder in the middle, you write the wrapper
yourself, and `partial` is that wrapper: it closes over the leading arguments and spreads the rest
after them. `dashed(1, 2)` gives `[log] 1 | 2`, and `dashed()` gives `[log] ` — the glued parts are
empty, which is the correct answer rather than a crash.

Two details from the last group. A bound function's `length` is the original arity minus the number of
bound arguments, so `tag.length` is `2` and `log.length` is `0` — which means a bound function looks
like a zero-argument function to anything that inspects arity, including the `curry` in this chapter's
solutions. And `log.name` is the string `bound tag`, which is a helpful thing to see in a stack trace.

## Pure functions, and the side effects that hide

```js run
"use strict";
// A pure function returns the same value for the same arguments and
// changes nothing.  Everything else is a side effect you have to track.
const sep = (t) => console.log("\n-- " + t);

sep("impure: same call, different answer");
let calls = 0;
function next() {
  calls += 1;
  return calls;
}
console.log("next() next() next()".padEnd(28), next(), next(), next());

sep("pure: the state is an argument");
function increment(state) {
  return { ...state, calls: state.calls + 1 };
}
const s0 = { calls: 0 };
const s1 = increment(s0);
const s2 = increment(s1);
console.log("s0".padEnd(28), JSON.stringify(s0));
console.log("s2".padEnd(28), JSON.stringify(s2));
console.log("s0 unchanged".padEnd(28), s0.calls === 0);

sep("mutating an argument is a side effect the caller sees");
function addBad(list, x) {
  list.push(x);
  return list.length;
}
function addGood(list, x) {
  return [...list, x].length;
}
const base = [1, 2];
console.log("addBad(base, 3)".padEnd(28), addBad(base, 3), "base is now", JSON.stringify(base));
const base2 = [1, 2];
console.log("addGood(base2, 3)".padEnd(28), addGood(base2, 3), "base2 is now", JSON.stringify(base2));

sep("and freezing does not help a nested object");
const cfg = Object.freeze({ retries: 1, nested: { depth: 2 } });
try {
  cfg.retries = 99;
} catch (err) {
  console.log("top level write".padEnd(28), `${err.constructor.name}: ${err.message}`);
}
cfg.nested.depth = 99;
console.log("nested.depth after a write".padEnd(28), cfg.nested.depth);
console.log("Object.isFrozen(cfg.nested)".padEnd(28), Object.isFrozen(cfg.nested));
```

```text

-- impure: same call, different answer
next() next() next()         1 2 3

-- pure: the state is an argument
s0                           {"calls":0}
s2                           {"calls":2}
s0 unchanged                 true

-- mutating an argument is a side effect the caller sees
addBad(base, 3)              3 base is now [1,2,3]
addGood(base2, 3)            3 base2 is now [1,2]

-- and freezing does not help a nested object
top level write              TypeError: Cannot assign to read only property 'retries' of object '#<Object>'
nested.depth after a write   99
Object.isFrozen(cfg.nested)  false
```

`next()` gives `1`, `2`, `3` for three identical calls, because it reads and writes a variable outside
itself. The pure version takes the state as an argument and returns a new object: `s2` is
`{"calls":2}`, `s0` is still `{"calls":0}`, and the caller can see the whole history by holding on to
the old values. The difference is not style. It is that the pure version can be tested by comparing
return values, and the impure one can only be tested by observing its effects.

The third group is the side effect that hides in plain sight. `addBad` pushes onto its argument and
returns the new length, so `base` becomes `[1,2,3]` — the caller's array changed, and nothing in the
signature said it would. `addGood` returns `[...list, x].length` and leaves `base2` as `[1,2]`. Both
return `3`. A function that mutates its arguments is the most common impurity in real code precisely
because it looks like a normal function.

The last group is chapter 9's lesson arriving early: `Object.freeze` is shallow. The top-level write
to `cfg.retries` throws, but `cfg.nested.depth = 99` succeeds and `Object.isFrozen(cfg.nested)` is
`false`. A frozen object is not a frozen graph, and a "pure" function that takes a frozen config can
still mutate it two levels down.

## Functions as values

```js run
// Functions are values: they can be stored, passed, returned and named.
const sep = (t) => console.log("\n-- " + t);

const nums = [3, 1, 4, 1, 5, 9, 2, 6];
const isEven = (n) => n % 2 === 0;
const double = (n) => n * 2;
const add = (a, b) => a + b;

sep("named steps read better than one long chain of inline arrows");
console.log("filter -> map -> reduce".padEnd(28), nums.filter(isEven).map(double).reduce(add, 0));

sep("a comparator is just a function you supply");
console.log("default sort".padEnd(28), [...nums].sort().join(" "));
console.log("numeric sort".padEnd(28), [...nums].sort((a, b) => a - b).join(" "));
console.log("descending".padEnd(28), [...nums].sort((a, b) => b - a).join(" "));

sep("a function can return a function");
function multiplier(factor) {
  return (n) => n * factor;
}
const triple = multiplier(3);
console.log("triple(7)".padEnd(28), triple(7));
console.log("multiplier(10)(5)".padEnd(28), multiplier(10)(5));

sep("and it can be stored in a data structure");
const ops = {
  "+": (a, b) => a + b,
  "-": (a, b) => a - b,
  "*": (a, b) => a * b,
};
function calc(a, op, b) {
  const fn = Object.hasOwn(ops, op) ? ops[op] : null;
  return fn === null ? "unknown operator" : fn(a, b);
}
for (const op of ["+", "-", "*", "/"]) {
  console.log(`calc(7, "${op}", 3)`.padEnd(28), calc(7, op, 3));
}

sep("compose applies right to left");
const compose = (...fns) => (x) => fns.reduceRight((acc, fn) => fn(acc), x);
const inc = (n) => n + 1;
console.log("compose(inc, double)(5)".padEnd(28), compose(inc, double)(5));
console.log("double(inc(5))".padEnd(28), double(inc(5)));
```

```text

-- named steps read better than one long chain of inline arrows
filter -> map -> reduce      24

-- a comparator is just a function you supply
default sort                 1 1 2 3 4 5 6 9
numeric sort                 1 1 2 3 4 5 6 9
descending                   9 6 5 4 3 2 1 1

-- a function can return a function
triple(7)                    21
multiplier(10)(5)            50

-- and it can be stored in a data structure
calc(7, "+", 3)              10
calc(7, "-", 3)              4
calc(7, "*", 3)              21
calc(7, "/", 3)              unknown operator

-- compose applies right to left
compose(inc, double)(5)      11
double(inc(5))               12
```

Named steps beat one long chain of inline arrows, and the reason is the transcript: `nums.filter(isEven).map(double).reduce(add, 0)` gives `24`, and a reader can check each step against its name
instead of parsing three nested arrow bodies.

A comparator is just a function you supply, and the first two sort rows are worth comparing: the
default sort and the numeric sort produce the *same* string here, `1 1 2 3 4 5 6 9`, because these
values happen to sort the same way as text. That is a coincidence, and it is exactly the coincidence
that hides the `sort` bug until the first array contains a 10. Chapter 8 takes that apart.

The remaining groups are the three ways a function becomes data. A function can *return* a function —
`multiplier(3)` gives `triple`, and `triple(7)` is `21`. A function can be *stored* — `calc` looks up
an operator in an object and calls it, with `Object.hasOwn` guarding the lookup, so `calc(7, "/", 3)`
reports `unknown operator` rather than calling something inherited. And functions can be *composed*:
`compose(inc, double)(5)` gives `11`, which is `double(5) + 1` — `reduceRight` applies the rightmost
function first, and `double(inc(5))` gives `12`, the other order. Getting the direction wrong is a
one-line bug with a two-line explanation.

## The registry whose method stopped working

:::scenario A method that worked until it was passed somewhere

A plugin registry keeps its plugins in a `Map` on `this`, chains its `register` call with `return this`,
and exposes three methods that all read `this.plugins`. Every one of them works when called on the
object.

```js run
"use strict";
// A plugin registry.  It stores state on `this`, chains with `this`, and
// works perfectly -- until a method is handed to something else.
const sep = (t) => console.log("\n-- " + t);

function makeRegistry() {
  return {
    plugins: new Map(),
    register(plugin) {
      this.plugins.set(plugin.name, plugin);
      return this;
    },
    runAll(input) {
      const out = [];
      for (const [name, plugin] of this.plugins) {
        out.push(`${name}: ${plugin.run(input)}`);
      }
      return out;
    },
    names() {
      return [...this.plugins.keys()];
    },
  };
}

const registry = makeRegistry()
  .register({ name: "upper", run: (s) => s.toUpperCase() })
  .register({ name: "length", run: (s) => s.length });

sep("called on the object, everything works");
console.log("names()".padEnd(24), registry.names().join(", "));
for (const line of registry.runAll("hello")) console.log("  " + line);

sep("handed to something that calls it bare, it does not");
const runAll = registry.runAll;
try {
  runAll("hello");
} catch (err) {
  console.log("detached runAll".padEnd(24), `${err.constructor.name}: ${err.message}`);
}

sep("the same method, correctly bound, works again");
const bound = registry.runAll.bind(registry);
console.log("bound('hi')".padEnd(24), bound("hi").join(" | "));
```

```text

-- called on the object, everything works
names()                  upper, length
  upper: HELLO
  length: 5

-- handed to something that calls it bare, it does not
detached runAll          TypeError: Cannot read properties of undefined (reading 'plugins')

-- the same method, correctly bound, works again
bound('hi')              upper: HI | length: 2
```

The first group is fine: `names()` reports `upper, length`, and `runAll("hello")` reports both plugins.
The second group is the bug. `const runAll = registry.runAll` copies the function out of the object,
and a function copied out of an object has no object before the dot when it is called — so `this` is
`undefined` in strict mode and the body throws on `this.plugins`. Nothing about the method changed.
The *call* changed, and `this` is decided by the call.

:::solution

The fix is not to sprinkle `.bind()` at every call site. It is to notice that the registry never
needed `this` in the first place — the state can live in a closure, where no call can separate it from
the functions that use it.

```js run
"use strict";
// The fix: keep the state in the closure, so no method needs `this` at
// all and detaching one is harmless.
const sep = (t) => console.log("\n-- " + t);

function makeRegistry() {
  const plugins = new Map();
  const api = {
    register(plugin) {
      plugins.set(plugin.name, plugin);
      return api;
    },
    runAll(input) {
      const out = [];
      for (const [name, plugin] of plugins) {
        out.push(`${name}: ${plugin.run(input)}`);
      }
      return out;
    },
    names() {
      return [...plugins.keys()];
    },
  };
  return api;
}

const registry = makeRegistry()
  .register({ name: "upper", run: (s) => s.toUpperCase() })
  .register({ name: "length", run: (s) => s.length });

sep("the same calls, the same results");
console.log("names()".padEnd(24), registry.names().join(", "));
for (const line of registry.runAll("hello")) console.log("  " + line);

sep("and detaching is now harmless, because there is no this");
const runAll = registry.runAll;
console.log("detached runAll".padEnd(24), runAll("hello").join(" | "));
const names = registry.names;
console.log("detached names".padEnd(24), names().join(", "));

sep("private state stays private");
console.log("Object.keys(api)".padEnd(24), Object.keys(registry).join(", "));
console.log('typeof registry.plugins'.padEnd(24), typeof registry.plugins);
```

```text

-- the same calls, the same results
names()                  upper, length
  upper: HELLO
  length: 5

-- and detaching is now harmless, because there is no this
detached runAll          upper: HELLO | length: 5
detached names           upper, length

-- private state stays private
Object.keys(api)         register, runAll, names
typeof registry.plugins  undefined
```

Same calls, same results: `names()` is still `upper, length` and `runAll("hello")` still reports both
plugins. The difference is the second group. `runAll` and `names` are detached and called bare, and
both work, because there is no `this` to lose — the `plugins` map is a binding in the enclosing
scope, not a property of the receiver.

The last group is the bonus that comes free. `Object.keys(registry)` reports only the three methods,
and `typeof registry.plugins` is `undefined`: the state is genuinely private, where the `this` version
exposed it as a property that any caller could reassign. Choosing a closure over `this` is not just
avoiding a bug; it is choosing the smaller interface.
:::

:::pitfall The callback that lost its receiver

The registry's bug is easiest to meet in a shape that looks completely innocent: a method handed to
`forEach`.

```js run
"use strict";
// The same bug in the shape you will actually meet it: a method handed to
// forEach, a timer, or an event listener.
const sep = (t) => console.log("\n-- " + t);

class Tally {
  constructor() {
    this.total = 0;
  }
  add(n) {
    this.total += n;
    return this.total;
  }
}

const t = new Tally();

sep("called on the instance, it works");
console.log("t.add(5)".padEnd(26), t.add(5));
console.log("t.total".padEnd(26), t.total);

sep("handed to forEach, this is undefined");
try {
  [1, 2, 3].forEach(t.add);
} catch (err) {
  console.log("forEach(t.add)".padEnd(26), `${err.constructor.name}: ${err.message}`);
}

sep("fix 1: an arrow wrapper keeps the receiver");
[1, 2, 3].forEach((n) => t.add(n));
console.log("after the wrapper".padEnd(26), t.total);

sep("fix 2: bind once, reuse everywhere");
const bound = t.add.bind(t);
[1, 2, 3].forEach(bound);
console.log("after bind".padEnd(26), t.total);

sep("fix 3: a class field that is already an arrow");
class Tally2 {
  constructor() {
    this.total = 0;
  }
  add = (n) => {
    this.total += n;
    return this.total;
  };
}
const t2 = new Tally2();
[1, 2, 3].forEach(t2.add);
console.log("after a field arrow".padEnd(26), t2.total);

sep("note that forEach passes three arguments, and add ignores two");
[10, 20].forEach((n, i) => console.log(`  n=${n} i=${i}`));
```

```text

-- called on the instance, it works
t.add(5)                   5
t.total                    5

-- handed to forEach, this is undefined
forEach(t.add)             TypeError: Cannot read properties of undefined (reading 'total')

-- fix 1: an arrow wrapper keeps the receiver
after the wrapper          11

-- fix 2: bind once, reuse everywhere
after bind                 17

-- fix 3: a class field that is already an arrow
after a field arrow        6

-- note that forEach passes three arguments, and add ignores two
  n=10 i=0
  n=20 i=1
```

`t.add(5)` works and `t.total` is `5`. Then `[1, 2, 3].forEach(t.add)` throws
`TypeError: Cannot read properties of undefined (reading 'total')`. The array method calls its
callback with no receiver, so `this` is `undefined` — and the same thing happens with `setTimeout`,
`addEventListener`, `Promise.then` and any other API that takes a function rather than an object.

Three fixes, in the order to reach for them. An **arrow wrapper**, `(n) => t.add(n)`, is the most
readable and makes the receiver explicit at the call site. **`bind` once**, `const bound = t.add.bind(t)`,
is right when the same bound function is reused in many places. A **class field that is an arrow**,
`add = (n) => { ... }`, makes the method immune by construction — at the cost of one function object
per instance instead of one on the prototype, which matters if you create thousands of them.

The last two lines are the detail that turns a working fix into a bug. `forEach` calls its callback
with **three** arguments: the element, the index, and the array. `add` ignores the extra two, so it is
harmless here — but `["1", "2", "3"].forEach(parseInt)` is a famous failure for exactly this reason,
because `parseInt` reads its second argument as the radix. When a method's signature has optional
parameters, passing it directly to an array method is a bug waiting for the right input.
:::

## What the checker knows about arity

TypeScript counts arguments, and a mismatch is an error rather than a silent `undefined`.

```ts bad
// The checker counts arguments, which is the cheapest function bug to
// catch and one of the most common.
function area(width: number, height: number): number {
  return width * height;
}

console.log(area(3));
```

```text
Main.ts(7,13): error TS2554: Expected 2 arguments, but got 1.
```

`area` is declared with two required parameters and called with one. The checker reports `TS2554`,
"Expected 2 arguments, but got 1", and helpfully quotes the declaration's own annotation: "An argument
for `height` was not provided". At runtime the same call returns `NaN` — `3 * undefined` — and
`console.log` prints it without complaint. This is the single most valuable thing the checker does for
function code: it turns a missing argument from a wrong number into a compile error.

The other half is what it cannot check, and this chapter has already shown two examples. It cannot
tell you that a callback will be invoked with `undefined` as its receiver — `[1,2,3].forEach(t.add)`
type-checks, because the parameter types are compatible and the receiver is not part of the function
type. And it cannot tell you that a function mutates its argument: `addBad(list, x)` has the same
signature as `addGood(list, x)`.

```ts run
// Typed parameters: optional properties, defaults and rest, all of which
// the checker understands well enough to describe the call site.
type LabelOptions = { upper?: boolean; pad?: number };

function label(name: string, opts: LabelOptions = {}): string {
  const text = opts.upper === true ? name.toUpperCase() : name;
  return opts.pad === undefined ? text : text.padEnd(opts.pad, ".");
}

console.log(label("ada"));
console.log(label("ada", { upper: true }));
console.log(label("ada", { pad: 8 }));
console.log(label("ada", { upper: true, pad: 8 }));

const sum = (...nums: number[]): number => nums.reduce((acc, n) => acc + n, 0);
console.log("sum(1, 2, 3)", sum(1, 2, 3));
console.log("sum()", sum());
```

```text
ada
ADA
ada.....
ADA.....
sum(1, 2, 3) 6
sum() 0
```

The typed version passes, and the output is the check that the annotations are honest. `label` takes a
required `string` and an optional object whose properties are themselves optional, so all four call
shapes are legal and each one exercises a different branch: `ada`, `ADA`, `ada.....` and `ADA.....`.
The last two lines are the rest parameter typed as `number[]` — `sum(1, 2, 3)` gives `6`, and `sum()`
gives `0` rather than throwing. Every line here is a fact the checker verified before the program ran.

## Key takeaways

- **A function declaration is hoisted whole; an expression assigned to `var` is hoisted without its
  value.** Calling the latter early gives `TypeError: ... is not a function`.
- **A default parameter fires only on `undefined`.** `null`, `0`, `""` and `NaN` all come through
  unchanged, so use `??` in the body when you want a fallback for those.
- **A rest parameter is a real array and is not counted in `length`.** `arguments` is array-like only —
  no `.map`, no `.reduce`, and `Array.isArray` is `false`.
- **An arrow function has no `this`, no `arguments` and no `prototype`.** It closes over the enclosing
  `this`, and `new` on one throws.
- **`this` is decided by the call, in this order:** method call, then bare call (`undefined` in strict
  mode), then `call`/`apply`, then `bind` — and `new` overrides everything.
- **`bind` fixes arguments from the left and cannot leave a hole.** A bound function's `length` shrinks
  by the number of bound arguments, which breaks anything that infers arity from `length`.
- **A method handed to a callback loses its receiver.** `[1,2,3].forEach(t.add)` throws; wrap it,
  bind it, or make it an arrow field.
- **`Object.freeze` is shallow.** A frozen config still has mutable nested objects, so a function that
  takes one can still mutate it.
- **TypeScript counts arguments** (`TS2554` on a missing one) and cannot see receiver loss or argument
  mutation at all.

## Practice

- [ ] Predict what each of these prints, then check: a hoisted function declaration called above its
  line; a `var`-bound function expression called before its assignment; a `let`-bound name read before
  its declaration. Say which of the three throws.
- [ ] Write `withDefault(x = "dflt")` and two alternatives — `x || "dflt"` and `x ?? "dflt"`. Tabulate
  all three for `undefined`, `null`, `""`, `0` and `false`, and say which one to use for a fallback
  that should also catch `null`.
- [ ] Write the same counter object twice: once storing `count` on `this`, once storing it in a closure.
  Detach `inc` from each and call it bare. Report which one still works and why.
- [ ] Write `curry(fn)` that takes arguments one at a time. Then use it on a function with a rest
  parameter and explain what goes wrong.
- [ ] Take a function that reads the clock and appends to a module-level log, and rewrite it so the
  clock and the log are both arguments. Show that the pure version can be tested with a fixed clock.
- [ ] Rewrite the scenario's registry so the state lives in a closure, then detach all three methods
  and call them bare. Confirm that none of them throws, and that the state is no longer a property.

## Solutions

:::solution Exercise 1
Two of the three fail, in different ways.

```js run
// Exercise 1: predict what each of these prints, then check.
const sep = (t) => console.log("\n-- " + t);

sep("hoisted");
console.log("declared()".padEnd(22), declared());
function declared() {
  return "the whole function";
}

sep("var-bound, before its assignment");
console.log("typeof expressed".padEnd(22), typeof expressed);
try {
  expressed();
} catch (err) {
  console.log("expressed()".padEnd(22), err.constructor.name);
}
var expressed = function () {
  return "the value";
};

sep("let-bound, before its declaration");
try {
  console.log(typeof later);
} catch (err) {
  console.log("typeof later".padEnd(22), `${err.constructor.name}: ${err.message}`);
}
let later = 1;
console.log("after".padEnd(22), later);
```

```text

-- hoisted
declared()             the whole function

-- var-bound, before its assignment
typeof expressed       undefined
expressed()            TypeError

-- let-bound, before its declaration
typeof later           ReferenceError: Cannot access 'later' before initialization
after                  1
```

`declared()` works, because a function declaration is hoisted with its body. `typeof expressed` is
`undefined` and `expressed()` throws `TypeError`, because the `var` binding was hoisted but the
assignment was not. And `typeof later` throws `ReferenceError: Cannot access 'later' before
initialization` — the dead zone, which is chapter 11's subject. Note that `typeof` is not a safe way
to probe a `let`: it throws, where `typeof` on a genuinely undeclared name returns `"undefined"`.
:::

:::solution Exercise 2
Three ways to write a fallback, and they do not agree.

```js run
// Exercise 2: a default that fires on undefined, and the two ways to
// get a fallback that also fires on null.
function withDefault(x = "dflt") {
  return x;
}
function withOr(x) {
  return x || "dflt";
}
function withNullish(x) {
  return x ?? "dflt";
}

const cases = [["undefined", undefined], ["null", null], ['""', ""], ["0", 0], ["false", false]];
console.log("value".padEnd(12), "= dflt".padEnd(10), "||".padEnd(10), "??");
for (const [label, v] of cases) {
  console.log(
    label.padEnd(12),
    JSON.stringify(withDefault(v)).padEnd(10),
    JSON.stringify(withOr(v)).padEnd(10),
    JSON.stringify(withNullish(v))
  );
}
```

```text
value        = dflt     ||         ??
undefined    "dflt"     "dflt"     "dflt"
null         null       "dflt"     "dflt"
""           ""         "dflt"     ""
0            0          "dflt"     0
false        false      "dflt"     false
```

The `= dflt` column fires only on `undefined`, so `null` comes through. `||` fires on every falsy
value, so it replaces `""`, `0` and `false` — which is wrong whenever those are legitimate. `??` fires
on `null` and `undefined` only, which is the column you usually want.

The practical rule: a default parameter is for "the caller omitted this", and `??` is for "the caller
may have passed nothing meaningful". If you need a fallback to also catch `null`, a parameter default
cannot express it and `??` in the body can.
:::

:::solution Exercise 3
The closure version survives, because it never had a receiver to lose.

```js run
// Exercise 3: the same object written two ways, one of which survives
// having its method detached.
const broken = {
  count: 0,
  inc() {
    this.count += 1;
    return this.count;
  },
};

const fixed = (() => {
  let count = 0;
  return {
    inc() {
      count += 1;
      return count;
    },
    get value() {
      return count;
    },
  };
})();

const detachedBroken = broken.inc;
const detachedFixed = fixed.inc;

console.log("broken.inc()".padEnd(22), broken.inc());
try {
  detachedBroken();
} catch (err) {
  console.log("detachedBroken()".padEnd(22), err.constructor.name);
}
console.log("fixed.inc()".padEnd(22), fixed.inc());
console.log("detachedFixed()".padEnd(22), detachedFixed());
console.log("fixed.value".padEnd(22), fixed.value);
```

```text
broken.inc()           1
fixed.inc()            1
detachedFixed()        2
fixed.value            2
```

`broken.inc()` gives `1` and mutates `broken.count` as intended. `detachedBroken()` throws, because
`this` is `undefined` — the `TypeError` is caught and only the constructor name is printed. `fixed.inc()`
also gives `1`, but `detachedFixed()` gives `2`, because the closure version keeps its `count` in a
binding rather than on the receiver, so the call has nothing to lose.

`fixed.value` is `2` as well, which is the second thing the closure buys: `count` is reachable only
through the getter, so no caller can set it to a nonsense value. That is the same trade the scenario's
solution makes, at the scale of one object.
:::

:::solution Exercise 4
Currying works until the function stops reporting its arity.

```js run
// Exercise 4: currying, which is partial application one argument at a
// time rather than in a block.
const curry = (fn) => {
  const arity = fn.length;
  const build = (got) => (arg) =>
    got.length + 1 >= arity ? fn(...got, arg) : build([...got, arg]);
  return build([]);
};

const add3 = curry((a, b, c) => a + b + c);
console.log("add3(1)(2)(3)".padEnd(26), add3(1)(2)(3));
console.log("add3(10)(20)(30)".padEnd(26), add3(10)(20)(30));

const tag = curry((prefix, glue, parts) => prefix + parts.join(glue));
console.log("tag('> ')(', ')([1,2])".padEnd(26), tag("> ")(", ")([1, 2]));

// The arity comes from fn.length, so a rest parameter breaks it.
const restSum = curry((...nums) => nums.reduce((a, b) => a + b, 0));
console.log("restSum.length (a rest param)".padEnd(30), ((...nums) => nums).length);
console.log("restSum(1, 2, 3)".padEnd(30), restSum(1, 2, 3));
console.log("typeof the result".padEnd(30), typeof restSum(1, 2, 3));
```

```text
add3(1)(2)(3)              6
add3(10)(20)(30)           60
tag('> ')(', ')([1,2])     > 1, 2
restSum.length (a rest param)  0
restSum(1, 2, 3)               1
typeof the result              number
```

`add3(1)(2)(3)` gives `6`, `add3(10)(20)(30)` gives `60`, and `tag("> ")(", ")([1,2])` gives `> 1, 2` —
one argument at a time, in order.

The last three lines are the failure. A rest parameter is not counted in `fn.length`, so the
`restSum` function reports an arity of `0`, and `curry` concludes it has everything it needs after the
first call. `restSum(1, 2, 3)` therefore returns `1` — the first argument, with the other two
discarded — and `typeof` confirms it returned a number rather than a function waiting for more. This
is the same `length` fact as `bind`'s shrinking arity: anything that infers "how many arguments does
this need" from `length` is wrong the moment a rest parameter, a default, or a `bind` is involved.
:::

:::solution Exercise 5
The impure version is not testable; the pure one is.

```js run
// Exercise 5: the same feature, impure and pure, and what each makes
// easy to test.
const sep = (t) => console.log("\n-- " + t);

sep("impure: reads the clock and writes to a log");
const log = [];
function stampImpure(text) {
  const line = `${new Date(0).toISOString().slice(11, 19)} ${text}`;
  log.push(line);
  return line;
}
stampImpure("started");
stampImpure("stopped");
console.log("log".padEnd(24), log.join(" | "));

sep("pure: the clock and the sink are arguments");
function stampPure(clock, sink, text) {
  const line = `${clock().toISOString().slice(11, 19)} ${text}`;
  sink(line);
  return line;
}
const lines = [];
const fixedClock = () => new Date(0);
console.log("returned".padEnd(24), stampPure(fixedClock, (l) => lines.push(l), "started"));
console.log("sink".padEnd(24), lines.join(" | "));

sep("and the pure one is testable without a log or a clock");
const seen = [];
stampPure(() => new Date(5000), (l) => seen.push(l), "half past");
console.log("seen".padEnd(24), seen.join(" | "));
console.log("lines untouched".padEnd(24), lines.length);
```

```text

-- impure: reads the clock and writes to a log
log                      00:00:00 started | 00:00:00 stopped

-- pure: the clock and the sink are arguments
returned                 00:00:00 started
sink                     00:00:00 started

-- and the pure one is testable without a log or a clock
seen                     00:00:05 half past
lines untouched          1
```

`stampImpure` reads the clock and appends to a module-level array, so `log` is
`00:00:00 started | 00:00:00 stopped` and there is no way to ask it "what would you produce at five
seconds past?" without waiting. The two `00:00:00` values are identical because both calls read the
same stubbed epoch — a real clock would have made the test's expected value unwritable.

`stampPure` takes the clock and the sink as arguments, so `stampPure(fixedClock, sink, "started")`
returns the string *and* writes to the caller's array, and the third group can hand it a different
clock: `seen` is `00:00:05 half past`, while `lines` — the other sink — is untouched at `1` line. Two
different clocks, two different sinks, one function, no shared state. That is the whole argument for
purity in three lines of output.
:::
