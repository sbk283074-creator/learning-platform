---
chapter: 12
part: 2
title: Closures
summary: Learn what a closure actually captures — a binding rather than a value — why that makes private state possible and the loop bug from the last chapter inevitable, how partial application and memoisation are both just closures, and where the pattern quietly breaks.
minutes: 60
tags: [closures, private-state, partial-application, currying, memoisation]
---

A closure is a function together with the bindings it was written among. That is the whole definition,
and almost everything surprising about JavaScript follows from the second half of it. A function
remembers the *variable*, not the value the variable held when the function was created — which is why
a callback can read a later assignment, why a counter can keep a secret, and why the loop in the last
chapter printed `[3,3,3]`.

This chapter is about the pattern rather than the syntax, because the syntax is nothing: any function
declared inside another one is a closure, and you have been writing them since chapter 7. What is worth
the time is knowing what they are good for, and the three places they quietly go wrong.

## A function and the bindings it was written among

```js run
// A closure is a function plus the bindings it was written among.  The
// bindings outlive the call that created them.
const sep = (t) => console.log("\n-- " + t);

function makeCounter(start = 0) {
  let count = start;                 // nobody outside can reach this
  return {
    inc: () => ++count,
    dec: () => --count,
    get: () => count,
  };
}

sep("each call to the factory makes a new binding");
const a = makeCounter();
const b = makeCounter(10);
a.inc();
a.inc();
b.inc();
console.log("a.get() b.get()  ", a.get(), b.get());
console.log("a and b share?   ", a.get === b.get);

sep("the closures from one call share one binding");
const c = makeCounter(100);
const first = c.inc;
const second = c.inc;
first();
second();
console.log("two detached incs", c.get());

sep("the binding is not a property of the object, so it cannot be reached");
console.log("Object.keys(a)   ", JSON.stringify(Object.keys(a)));
console.log("'count' in a     ", "count" in a);
console.log("a.count          ", a.count);

sep("and the binding survives after the factory has returned");
function makeAccumulator() {
  const seen = [];
  return (v) => {
    seen.push(v);
    return seen.length;
  };
}
const acc = makeAccumulator();
console.log("acc('x') acc('y')", acc("x"), acc("y"));
console.log("a second accumulator starts over", makeAccumulator()("z"));

sep("a loop in a factory makes one binding per call, which is the point");
const counters = [makeCounter(1), makeCounter(2), makeCounter(3)];
console.log("all three inc   ", JSON.stringify(counters.map((k) => k.inc())));
console.log("then read them  ", JSON.stringify(counters.map((k) => k.get())));

sep("the module pattern: one binding, several closures over it");
function makeStore(initial) {
  let state = { ...initial };
  const listeners = [];
  return {
    get: (key) => state[key],
    set: (key, value) => {
      state = { ...state, [key]: value };
      listeners.forEach((fn) => fn(key, value));
    },
    on: (fn) => listeners.push(fn),
    snapshot: () => ({ ...state }),
  };
}
const store = makeStore({ theme: "light" });
store.on((k, v) => console.log(`  listener saw ${k} = ${v}`));
store.set("theme", "dark");
console.log("snapshot         ", JSON.stringify(store.snapshot()));
console.log("state is private ", typeof store.state);
```

```text

-- each call to the factory makes a new binding
a.get() b.get()   2 11
a and b share?    false

-- the closures from one call share one binding
two detached incs 102

-- the binding is not a property of the object, so it cannot be reached
Object.keys(a)    ["inc","dec","get"]
'count' in a      false
a.count           undefined

-- and the binding survives after the factory has returned
acc('x') acc('y') 1 2
a second accumulator starts over 1

-- a loop in a factory makes one binding per call, which is the point
all three inc    [2,3,4]
then read them   [2,3,4]

-- the module pattern: one binding, several closures over it
  listener saw theme = dark
snapshot          {"theme":"dark"}
state is private  undefined
```

`makeCounter` returns three arrow functions, and all three close over the same `count`. The first group
shows the isolation: `a` starts at `0` and `b` at `10`, and after two increments to `a` and one to `b`
the readings are `2` and `11`. Then `a and b share?` is `false` — not because the bindings differ in
kind, but because `a.get` and `b.get` are two different function objects, created by two different
calls to the factory.

The second group is the other half. `c.inc` is pulled out into two variables and both are called, and
`c.get()` is `102` rather than `101`. The two references are the *same* function object, and it closed
over one `count`. This is where closures differ from methods: a method belongs to an object and needs a
receiver, while a closure belongs to the bindings it was written among and needs nothing.

The third group is what makes the pattern useful. `Object.keys(a)` is `["inc","dec","get"]` — only the
three functions — `"count" in a` is `false`, and `a.count` is `undefined`. The number is not a property
and there is no path to it from outside. That is a genuine guarantee, unlike a leading underscore, and
it is the same property that chapter 10's `#private` fields provide with more syntax.

The fourth group is the lifetime. `makeAccumulator` returns a function over a local array, and calling
it twice gives `1` and `2` — the array survived the return. A second accumulator built from a second
call starts over at `1`, because each call creates a fresh binding.

The fifth and sixth groups show the two idioms the pattern produces. Three counters built in one
expression each increment independently, giving `[2,3,4]`, so a loop that builds closures produces
independent state. And the module pattern — `makeStore` with a private `state` and a private
`listeners` array — exposes four methods and no state at all: the listener fires with
`listener saw theme = dark`, `snapshot()` returns `{"theme":"dark"}`, and `typeof store.state` is
`undefined`.

## Capture the binding, not the value

```js run
// A closure captures the *binding*, not the value it held at the time.
// That is the single most surprising thing about them.
const sep = (t) => console.log("\n-- " + t);

sep("the closure sees the later value");
let greeting = "hello";
const say = () => greeting;
console.log("before  ", say());
greeting = "goodbye";
console.log("after   ", say());

sep("a parameter is a binding too, so it is captured, not copied");
function tagger(prefix) {
  return (s) => `${prefix}${s}`;
}
const t = tagger("> ");
console.log("t('x')  ", t("x"));
// there is no way to change `prefix` from outside -- that is the point

sep("and an object is captured by reference, so a mutation shows through");
function totaler(items) {
  return () => items.reduce((acc, n) => acc + n, 0);
}
const items = [1, 2];
const total = totaler(items);
console.log("total() ", total());
items.push(3);
console.log("after the caller pushed 3, total()", total());

sep("the fix is to copy at the moment the closure is created");
function totalerCopy(items) {
  const own = [...items];            // the snapshot is taken here
  return () => own.reduce((acc, n) => acc + n, 0);
}
const frozenTotal = totalerCopy(items);
items.push(4);
console.log("items is now      ", JSON.stringify(items));
console.log("total() shared    ", total());
console.log("frozenTotal() copy", frozenTotal());

sep("the same holds for a config object passed to a factory");
function makeValidator(rules) {
  return (v) => rules.every((r) => r(v));
}
const rules = [(v) => v > 0];
const valid = makeValidator(rules);
const validCopy = makeValidator([...rules]);      // snapshot taken here
console.log("valid(5)          ", valid(5));
console.log("valid(-5)         ", valid(-5));
console.log("validCopy(50)     ", validCopy(50));

rules.push((v) => v < 10);
console.log("after the caller pushed a second rule:");
console.log("  valid(50)       ", valid(50), "(the shared array changed under it)");
console.log("  validCopy(50)   ", validCopy(50), "(the snapshot did not)");

sep("a closure over a `const` binding cannot be reassigned, which is a useful guard");
const config = { debug: false };
const readDebug = () => config.debug;
config.debug = true;
console.log("readDebug() after the field changed", readDebug());
```

```text

-- the closure sees the later value
before   hello
after    goodbye

-- a parameter is a binding too, so it is captured, not copied
t('x')   > x

-- and an object is captured by reference, so a mutation shows through
total()  3
after the caller pushed 3, total() 6

-- the fix is to copy at the moment the closure is created
items is now       [1,2,3,4]
total() shared     10
frozenTotal() copy 6

-- the same holds for a config object passed to a factory
valid(5)           true
valid(-5)          false
validCopy(50)      true
after the caller pushed a second rule:
  valid(50)        false (the shared array changed under it)
  validCopy(50)    true (the snapshot did not)

-- a closure over a `const` binding cannot be reassigned, which is a useful guard
readDebug() after the field changed true
```

This is the section the last chapter earned. `say` is created while `greeting` is `"hello"`, and it
returns `"hello"`. Then `greeting` is reassigned to `"goodbye"` and `say()` returns `"goodbye"`. The
closure did not copy anything; it captured the *variable*, and the variable now holds something else.
Any code that can reach `greeting` can change what `say` returns.

The second group shows a parameter is a binding too. `tagger("> ")` returns a function over the
parameter `prefix`, and `t("x")` gives `> x`. There is no way to change `prefix` from outside, which is
the difference: a captured parameter is private by construction, while a captured outer `let` is
private only until someone reassigns it.

The third group is where this becomes a bug. `totaler(items)` closes over the caller's array, and
`total()` is `3`. The caller then does `items.push(3)`, and `total()` is `6` — the closure is reading
the same array the caller is still holding.

The fourth group is the fix, and it is one line. `totalerCopy` writes `const own = [...items]` inside
the factory, so the snapshot is taken when the closure is *created* rather than when it runs. After the
caller pushes `4`, `items is now [1,2,3,4]`, the shared version reports `total() shared 10`, and the
copy still reports `frozenTotal() copy 6`. The number `6` is the sum of `[1,2,3]` — the array as it
was, not as it is.

The fifth group repeats the lesson on an array of *rules*, which is the shape this appears in. A
validator built over the caller's `rules` array starts out agreeing with a copy: both say `true` for
`5` and the copy says `true` for `50`. Then the caller pushes a second rule, and the two diverge —
`valid(50)` is `false` because the shared array changed under it, and `validCopy(50)` is `true` because
the snapshot did not. A function that captures a collection it did not copy has handed control of its
behaviour to whoever else holds that collection.

The last group is the reminder that `const` is about the binding and not the value. `cfg` is a `const`,
`readDebug` reads `cfg.debug`, and after `cfg.debug = true` the closure reports `true`. `const` forbids
`cfg = ...`; it says nothing about `cfg.debug = ...`.

## A closure that remembers arguments

```js run
// Partial application: a closure that remembers some of the arguments.
const sep = (t) => console.log("\n-- " + t);

const add3 = (a, b, c) => a + b + c;

sep("the manual version, written out");
const addTo10 = (b, c) => add3(10, b, c);
console.log("addTo10(1, 2)      ", addTo10(1, 2));

sep("a general partial, which closes over the arguments it was given");
function partial(fn, ...bound) {
  return (...rest) => fn(...bound, ...rest);
}
const addTo100 = partial(add3, 100);
console.log("addTo100(1, 2)     ", addTo100(1, 2));
console.log("partial(add3, 1)(2, 3)", partial(add3, 1)(2, 3));

sep("currying is partial application one argument at a time");
const curry = (fn) => {
  const arity = fn.length;
  const step = (got) => (...next) => {
    const all = [...got, ...next];
    return all.length >= arity ? fn(...all) : step(all);
  };
  return step([]);
};
const curriedAdd3 = curry(add3);
console.log("curriedAdd3(1)(2)(3)", curriedAdd3(1)(2)(3));
console.log("curriedAdd3(1, 2)(3)", curriedAdd3(1, 2)(3));
console.log("curriedAdd3()(1)(2, 3)", curriedAdd3()(1)(2, 3));

sep("but fn.length is 0 for a rest parameter, so curry cannot see the arity");
const withRest = (...nums) => nums.reduce((a, b) => a + b, 0);
console.log("withRest.length    ", withRest.length);
console.log("curry(withRest)(1) ", curry(withRest)(1));

sep("bind does partial application too, and fixes `this` while it is at it");
function tag(prefix, suffix, word) {
  return `${prefix}${word}${suffix}`;
}
const bracket = tag.bind(null, "[", "]");
console.log("bracket('x')       ", bracket("x"));
console.log("tag.length         ", tag.length);
console.log("bracket.length     ", bracket.length);

sep("a pipeline is a list of partially applied steps");
const pipe = (...fns) => (x) => fns.reduce((acc, fn) => fn(acc), x);
const double = (n) => n * 2;
const inc = (n) => n + 1;
console.log("pipe(inc, double)(3)", pipe(inc, double)(3));
console.log("pipe(double, inc)(3)", pipe(double, inc)(3));

sep("and a step that needs a fixed extra argument closes over it");
const scaleBy = (k) => (n) => n * k;
console.log("pipe(scaleBy(10), inc)(3)", pipe(scaleBy(10), inc)(3));
```

```text

-- the manual version, written out
addTo10(1, 2)       13

-- a general partial, which closes over the arguments it was given
addTo100(1, 2)      103
partial(add3, 1)(2, 3) 6

-- currying is partial application one argument at a time
curriedAdd3(1)(2)(3) 6
curriedAdd3(1, 2)(3) 6
curriedAdd3()(1)(2, 3) 6

-- but fn.length is 0 for a rest parameter, so curry cannot see the arity
withRest.length     0
curry(withRest)(1)  1

-- bind does partial application too, and fixes `this` while it is at it
bracket('x')        [x]
tag.length          3
bracket.length      1

-- a pipeline is a list of partially applied steps
pipe(inc, double)(3) 8
pipe(double, inc)(3) 7

-- and a step that needs a fixed extra argument closes over it
pipe(scaleBy(10), inc)(3) 31
```

Partial application is the closure pattern applied to a function's own arguments. `addTo10` is the
hand-written version — `(b, c) => add3(10, b, c)` — and `addTo10(1, 2)` is `13`. The `10` is baked in
by the source, which is fine but only works for one value.

The general version closes over whatever it was given: `partial(fn, ...bound)` returns a function that
calls `fn(...bound, ...rest)`. `addTo100(1, 2)` is `103`, and `partial(add3, 1)(2, 3)` is `6`. The
`bound` array is captured, and it is captured the way the previous section described — by reference,
which is safe here only because nothing else holds it.

The third group is currying, which is partial application one argument at a time. `curry` reads
`fn.length`, the declared arity, and keeps collecting until it has enough arguments: all three of
`curriedAdd3(1)(2)(3)`, `curriedAdd3(1, 2)(3)` and `curriedAdd3()(1)(2, 3)` give `6`. The function
`step` closes over `got`, an array of the arguments so far, so the partially-applied function is a
closure over a list.

The fourth group is the limitation, and it is worth knowing before you use `curry` on anything real.
`withRest.length` is `0` — a rest parameter contributes nothing to `fn.length` — so `curry(withRest)`
cannot tell how many arguments it needs and stops after the first call. `curry(withRest)(1)` returns
`1`, a number, not a function. Currying only works on functions whose arity is visible in the
declaration.

The fifth group is `bind`, which does partial application and fixes `this` at the same time.
`tag.bind(null, "[", "]")` produces `bracket`, and `bracket("x")` is `[x]`. The evidence is in the two
`length` readings: `tag.length` is `3` and `bracket.length` is `1`, because `bind` removes the bound
arguments from the reported arity. That is the same `fn.length` the currier reads, so the two tools
agree about what "enough arguments" means.

The last two groups are the payoff. `pipe` is a closure over a list of functions, and it returns a
closure over `x`; `pipe(inc, double)(3)` is `8` and `pipe(double, inc)(3)` is `7`, because order
matters. And a step can itself be a partially applied function: `scaleBy(10)` is a closure over `k`, so
`pipe(scaleBy(10), inc)(3)` is `31`. Composition and partial application are the same idea seen from
two ends.

## A closure as a cache

```js run
// Memoisation: a closure holding a cache.  The cache is the whole design,
// and every problem with memoisation is a cache problem.
const sep = (t) => console.log("\n-- " + t);

function memoize(fn) {
  const cache = new Map();
  let hits = 0;
  let misses = 0;
  const wrapped = (key) => {
    if (cache.has(key)) {
      hits += 1;
      return cache.get(key);
    }
    misses += 1;
    const value = fn(key);
    cache.set(key, value);
    return value;
  };
  wrapped.stats = () => ({ hits, misses, size: cache.size });
  return wrapped;
}

let calls = 0;
const slowSquare = (n) => {
  calls += 1;
  return n * n;
};
const square = memoize(slowSquare);

sep("the first call does the work, the second does not");
console.log("square(4) ", square(4), "underlying calls:", calls);
console.log("square(4) ", square(4), "underlying calls:", calls);
console.log("square(5) ", square(5), "underlying calls:", calls);
console.log("stats     ", JSON.stringify(square.stats()));

sep("the cache key is whatever you pass, so an object is a bad key");
const byObject = memoize((k) => `value for ${JSON.stringify(k)}`);
console.log("byObject({a:1})  ", byObject({ a: 1 }));
console.log("byObject({a:1})  ", byObject({ a: 1 }), "(a different object, so a miss)");
console.log("stats            ", JSON.stringify(byObject.stats()));

sep("a Map keyed on objects can be fixed by keying on a canonical string");
const byKey = memoize((k) => `value for ${JSON.stringify(k)}`);
const canonical = (o) => JSON.stringify(o, Object.keys(o).sort());
console.log("byKey(canonical) ", byKey(canonical({ a: 1 })));
console.log("byKey(canonical) ", byKey(canonical({ a: 1 })), "(now a hit)");
console.log("stats            ", JSON.stringify(byKey.stats()));

sep("and a cache never shrinks, which is the other half of the problem");
const unbounded = memoize((n) => n);
for (let i = 0; i < 5; i++) unbounded(i);
console.log("after 5 distinct keys, size", unbounded.stats().size);
console.log("there is no eviction here; a real cache needs a bound and a policy");

sep("a memoized function is not the same function, which matters for identity");
console.log("square === slowSquare", square === slowSquare);
console.log("square.name          ", JSON.stringify(square.name));
```

```text

-- the first call does the work, the second does not
square(4)  16 underlying calls: 1
square(4)  16 underlying calls: 1
square(5)  25 underlying calls: 2
stats      {"hits":1,"misses":2,"size":2}

-- the cache key is whatever you pass, so an object is a bad key
byObject({a:1})   value for {"a":1}
byObject({a:1})   value for {"a":1} (a different object, so a miss)
stats             {"hits":0,"misses":2,"size":2}

-- a Map keyed on objects can be fixed by keying on a canonical string
byKey(canonical)  value for "{\"a\":1}"
byKey(canonical)  value for "{\"a\":1}" (now a hit)
stats             {"hits":1,"misses":1,"size":1}

-- and a cache never shrinks, which is the other half of the problem
after 5 distinct keys, size 5
there is no eviction here; a real cache needs a bound and a policy

-- a memoized function is not the same function, which matters for identity
square === slowSquare false
square.name           "wrapped"
```

Memoisation is a closure holding a `Map`. The first group is the whole mechanism: `square(4)` is `16`
and the underlying function has run once; the second `square(4)` is `16` and the counter is *still* `1`;
`square(5)` runs it a second time. The stats object reports `{"hits":1,"misses":2,"size":2}`, which is
the honest accounting — two distinct keys, one repeat.

The second group is the failure everyone meets. The cache key is whatever you pass, and `Map` compares
keys with SameValueZero, which for objects means *identity*. Two calls with `{ a: 1 }` build two
different objects, so the second is a miss: `stats {"hits":0,"misses":2,"size":2}`. Nothing is wrong
with the code; the key is wrong.

The third group is the fix. Keying on a canonical *string* — `JSON.stringify` with sorted keys —
collapses the two objects into one entry, and the second call is a hit:
`stats {"hits":1,"misses":1,"size":1}`. The cost is that the string is now the key, so it must be
stable and must not collide.

The fourth group is the half that bites in production. Five distinct keys leave `size 5`, and nothing
evicts anything — the comment on the next line says so. A memoised function is a cache, and a cache
without a bound and an eviction policy is a leak.

The last group is the identity question. `square === slowSquare` is `false` and `square.name` is
`"wrapped"`: memoising a function produces a *different* function, so anything comparing function
identity, or reading `name` for a log line, sees the wrapper rather than the original.

## A cache keyed on an object never hits and never frees

:::pitfall The cache that grows by one on every call

```js run
// The pitfall: a cache keyed on an object misses every time *and* can never
// be collected.  A Map holds its keys strongly; a WeakMap does not.
const sep = (t) => console.log("\n-- " + t);

function memoizeStrong(fn) {
  const cache = new Map();
  const call = (key) => {
    if (cache.has(key)) {
      return cache.get(key);
    }
    const value = fn(key);
    cache.set(key, value);
    return value;
  };
  return { call, size: () => cache.size };
}

let calls = 0;
const heavy = (o) => {
  calls += 1;
  return Object.keys(o).length;
};

sep("a Map keyed on fresh objects misses every time and grows forever");
const strong = memoizeStrong(heavy);
for (let i = 0; i < 5; i++) {
  strong.call({ id: i });          // a brand-new object on every pass
}
console.log("5 new objects -> size", strong.size(), "underlying calls", calls);

sep("the same object twice would have hit -- identity is the key");
const strong2 = memoizeStrong(heavy);
const shared = { id: 1 };
strong2.call(shared);
strong2.call(shared);
console.log("same object twice -> size", strong2.size(), "(one entry, one hit)");

sep("a WeakMap holds the key weakly, so it cannot keep an object alive");
const wm = new WeakMap();
const target = { id: 1 };
wm.set(target, "value");
console.log("wm.get(target)  ", wm.get(target));
console.log("wm.size         ", wm.size, "(a WeakMap has no size)");
console.log("wm.keys         ", typeof wm.keys, "(and nothing to iterate)");

sep("and it refuses a primitive key outright");
try {
  wm.set("a string", 1);
} catch (err) {
  console.log("wm.set(string)  ", `${err.constructor.name}: ${err.message}`);
}
```

```text

-- a Map keyed on fresh objects misses every time and grows forever
5 new objects -> size 5 underlying calls 5

-- the same object twice would have hit -- identity is the key
same object twice -> size 1 (one entry, one hit)

-- a WeakMap holds the key weakly, so it cannot keep an object alive
wm.get(target)   value
wm.size          undefined (a WeakMap has no size)
wm.keys          undefined (and nothing to iterate)

-- and it refuses a primitive key outright
wm.set(string)   TypeError: Invalid value used as weak map key
```

The first group is the diagnosis. Five calls with five brand-new objects leave `size 5` and `5`
underlying calls — not one hit. The second group proves it is identity rather than the key type: the
*same* object passed twice leaves `size 1`, one entry and one hit.

The third group is why this is worse than a cache that does not work. A `Map` holds its keys
*strongly*, so every one of those five objects is now reachable from the cache and can never be
collected — and the caller has long since dropped its own reference. A memoised function keyed on
objects is a memory leak that also fails to memoise. `wm.size` is `undefined` and `wm.keys` is
`undefined`, which is the visible sign that a `WeakMap` is a different data structure: it has no size
and nothing to iterate, precisely because it does not own its keys.

The last group is the trade. A `WeakMap` refuses a primitive key outright —
`TypeError: Invalid value used as weak map key` — because a string or a number is not something the
garbage collector can track the liveness of. So the choice is forced: key on strings and use a `Map`
with a bound, or key on objects and use a `WeakMap` and give up the ability to see the size.
:::

## The initialiser that gave up after one failure

:::scenario The connection that was never retried

A `once` helper marks itself as done so that expensive work happens one time. It marks itself done
*before* it knows whether the work succeeded.

```js run
// A one-time initialiser built from a closure.  It marks itself as done
// before it knows whether it worked.
const sep = (t) => console.log("\n-- " + t);

function once(fn) {
  let called = false;
  let result;
  return (...args) => {
    if (!called) {
      called = true;            // set before the call -- this is the bug
      result = fn(...args);
    }
    return result;
  };
}

let attempts = 0;
const connect = once(() => {
  attempts += 1;
  if (attempts === 1) {
    throw new Error("connection refused");
  }
  return `connected on attempt ${attempts}`;
});

sep("the first attempt fails, which is the situation the retry exists for");
try {
  connect();
} catch (err) {
  console.log("attempt 1  ", `${err.constructor.name}: ${err.message}`);
}

sep("the second attempt silently returns undefined instead of retrying");
console.log("attempt 2  ", String(connect()));
console.log("attempt 3  ", String(connect()));
console.log("attempts actually made", attempts);

sep("the flag is the only reason, and it is already true");
const probe = once(() => "ran");
console.log("a healthy call works once", probe(), probe());

sep("and the failure is invisible: nothing throws, the value is just missing");
const value = connect();
console.log("typeof value", typeof value);
console.log("if (value === undefined) looks like 'not ready yet', forever");
```

```text

-- the first attempt fails, which is the situation the retry exists for
attempt 1   Error: connection refused

-- the second attempt silently returns undefined instead of retrying
attempt 2   undefined
attempt 3   undefined
attempts actually made 1

-- the flag is the only reason, and it is already true
a healthy call works once ran ran

-- and the failure is invisible: nothing throws, the value is just missing
typeof value undefined
if (value === undefined) looks like 'not ready yet', forever
```

`attempt 1` throws `Error: connection refused` — which is exactly the situation a retry exists for. Then
`attempt 2` and `attempt 3` both return `undefined`, and `attempts actually made` is `1`. The function
never ran again, and it did not report a failure either.

The third group is the proof that the flag is the only reason. A healthy call works: `probe()` returns
`"ran"` on the first call and `"ran"` again on the second, which is what `once` is supposed to do. The
mechanism is not broken; it is being used on a call that can fail.

The last group is the damage. `typeof value` is `undefined`, and a caller checking
`if (value === undefined)` reads that as "not ready yet" and waits — forever, because no retry will
ever come. A swallowed exception that leaves a plausible value behind is the most expensive kind of
bug, and this is the same trade the last chapter's `var` typo made.

:::solution

The fix is one line moved: commit the flag *after* the call has succeeded.

```js run
// The fix: commit the flag only after the call has succeeded, so a
// failure leaves the closure in a state that can be retried.
const sep = (t) => console.log("\n-- " + t);

function once(fn) {
  let called = false;
  let result;
  return (...args) => {
    if (!called) {
      const value = fn(...args);   // if this throws, nothing was committed
      called = true;
      result = value;
    }
    return result;
  };
}

let attempts = 0;
const connect = once(() => {
  attempts += 1;
  if (attempts < 3) {
    throw new Error(`connection refused (attempt ${attempts})`);
  }
  return `connected on attempt ${attempts}`;
});

sep("failures are retried, and the success is cached");
for (let i = 1; i <= 3; i++) {
  try {
    console.log(`call ${i}     `, connect());
  } catch (err) {
    console.log(`call ${i}     `, `${err.constructor.name}: ${err.message}`);
  }
}
console.log("attempts made", attempts);

sep("after the success, later calls do not call the underlying function again");
console.log("call 4     ", connect());
console.log("call 5     ", connect());
console.log("attempts made", attempts);

sep("the same fix works when the wrapped function returns undefined legitimately");
let ran = 0;
const sideEffect = once(() => {
  ran += 1;
  return undefined;                 // a legitimate undefined
});
console.log("first      ", String(sideEffect()), "ran:", ran);
console.log("second     ", String(sideEffect()), "ran:", ran);
console.log("so the flag, not the result, is what marks it done");
```

```text

-- failures are retried, and the success is cached
call 1      Error: connection refused (attempt 1)
call 2      Error: connection refused (attempt 2)
call 3      connected on attempt 3
attempts made 3

-- after the success, later calls do not call the underlying function again
call 4      connected on attempt 3
call 5      connected on attempt 3
attempts made 3

-- the same fix works when the wrapped function returns undefined legitimately
first       undefined ran: 1
second      undefined ran: 1
so the flag, not the result, is what marks it done
```

Now `call 1` and `call 2` both throw — with the attempt number in the message, so the retry is visible —
and `call 3` returns `connected on attempt 3`. `attempts made` is `3`. The difference is that
`const value = fn(...args)` runs first, so a throw leaves `called` still `false` and the next call
tries again.

The second group is the other half of the contract. `call 4` and `call 5` both return
`connected on attempt 3` and `attempts made` is *still* `3`, so once the call has succeeded the result
is cached and the underlying function is never entered again. Retry until success, then never again —
that is what a one-time initialiser should mean.

The last group closes the hole the `undefined` in the scenario came from. A function that legitimately
returns `undefined` — `sideEffect` increments `ran` and returns nothing — still runs exactly once:
`first undefined ran: 1` and `second undefined ran: 1`. The flag is what marks the call as done, and
the returned value is never consulted. Any implementation that tests the *result* instead of the flag
will re-run a function that returns `undefined`, `0` or `""` every single time.
:::

## What the checker knows about closures

```ts bad
// A closure captures the variable, so the checker knows the type of that
// variable everywhere the closure touches it.
function makeLogger(): (msg: string) => void {
  let count = 0;
  return (msg) => {
    count = msg;
    console.log(count);
  };
}

const log = makeLogger();
log("hello");
```

```text
Main.ts(6,5): error TS2322: Type 'string' is not assignable to type 'number'.
```

The checker knows the type of every variable a closure touches, and it enforces that inside the closure
body: `Main.ts(6,5): error TS2322: Type 'string' is not assignable to type 'number'.` The `let count =
0` makes `count` a `number`, and the closure's `count = msg` is rejected where it is written.

This is a stronger guarantee than the closure itself provides. At runtime the assignment succeeds and
the function logs `hello`, which is what the program would print if you ignored the error — so the
closure's private state can hold a value of a type the author never intended, and nothing stops it. The
annotation is what turns "the closure remembers a variable" into "the closure remembers a variable of
a stated type".

```ts run
// Typing the state a closure holds, and a generic memoize whose cache
// keeps the return type instead of widening to `unknown`.
interface Counter {
  inc(): number;
  readonly value: number;
}

function makeCounter(start = 0): Counter {
  let n = start;
  return {
    inc: () => ++n,
    get value(): number {
      return n;
    },
  };
}

const c = makeCounter(10);
c.inc();
console.log("counter", c.value);

// A generic memoize: the cache is a Map<K, V>, so the result keeps its type.
function memoize<K, V>(fn: (key: K) => V): (key: K) => V {
  const cache = new Map<K, V>();
  return (key: K): V => {
    const hit = cache.get(key);
    if (hit !== undefined) {
      return hit;
    }
    const value = fn(key);
    cache.set(key, value);
    return value;
  };
}

let calls = 0;
const square = memoize((n: number): number => {
  calls += 1;
  return n * n;
});
console.log("square 4 then 4:", square(4), square(4), "calls:", calls);

// `readonly` on the captured array stops the closure mutating it, and the
// checker enforces that inside the closure body.
function summer(values: readonly number[]): () => number {
  return () => values.reduce((acc, n) => acc + n, 0);
}
console.log("summer", summer([1, 2, 3])());

// A closure returned from a generic function keeps the type parameter.
function firstOf<T>(items: readonly T[]): () => T | undefined {
  return () => items[0];
}
const first = firstOf(["a", "b"]);
console.log("firstOf", first(), typeof first());
```

```text
counter 11
square 4 then 4: 16 16 calls: 1
summer 6
firstOf a string
```

The passing version shows three things TypeScript adds to the pattern. `makeCounter` returns an
`interface Counter` with an `inc()` method and a `readonly value` getter, so `c.value` is `11` and
assigning to it would be refused. A `get value()` in an object literal is an accessor, exactly as in
chapter 10, and `readonly` is a compile-time promise about it.

The second group is the generic memoise, and it is the reason generics earn their place here.
`memoize<K, V>` keeps a `Map<K, V>`, so the returned function has the same signature as the one it
wraps: `square(4)` twice gives `16 16` with `calls: 1`, and the type of the result is `number` rather
than `unknown`. Without the type parameters a cache is exactly where a type checker gives up, because
the map holds values of every type at once.

The last two groups are `readonly` and generics working together. `summer(values: readonly number[])`
returns a closure that sums the array, and `readonly` is enforced *inside the closure body* — the
closure cannot `push` to what it captured. And `firstOf<T>` returns `() => T | undefined`, so
`firstOf(["a","b"])` is typed as a function returning `string | undefined`, and the output
`firstOf a string` shows the type parameter survived into the returned closure. A closure that loses
its type parameter is a closure whose result you cannot use.

## Key takeaways

- **A closure is a function plus the bindings it was written among.** Any function declared inside
  another one is a closure; there is no special syntax.
- **A closure captures the binding, not the value.** A later reassignment is visible to it, which is
  the whole reason the last chapter's `for (var i ...)` loop printed `[3,3,3]`.
- **Captured state is private because it is not a property.** `Object.keys` does not show it,
  `"count" in obj` is `false`, and there is no other route in.
- **The binding outlives the call that created it**, and each call to a factory creates a fresh one —
  so two counters do not share state.
- **An object captured by reference can still be changed by the caller.** Copy it inside the factory —
  `const own = [...items]` — if the closure's behaviour must not depend on what the caller does next.
- **Partial application and currying are closures over arguments.** `bind` does the same and also
  fixes `this`, and it removes the bound arguments from `fn.length`.
- **Currying needs a visible arity.** A rest parameter reports `fn.length` of `0`, so a currier cannot
  tell when it has enough arguments.
- **Memoisation is a closure holding a cache**, so every memoisation problem is a cache problem: the
  key, the bound, and the eviction policy.
- **An object used as a cache key misses every time and is never freed.** `Map` holds keys strongly;
  key on a canonical string, or use a `WeakMap` and give up the ability to see the size.
- **A one-time initialiser must commit its flag *after* the call succeeds.** Setting it first turns a
  recoverable failure into a permanent silent `undefined`.
- **Test the flag, not the result.** A function that legitimately returns `undefined` would otherwise
  run on every call.
- **A memoised or wrapped function is a different function.** `wrapped === original` is `false` and
  `wrapped.name` is `"wrapped"`, which matters for identity checks and log lines.

## Practice

- [ ] Write a `makeCounter` factory and prove from outside that its number is not a property. Then
  build two counters and show they do not share state.
- [ ] Write a closure over a `let` and reassign that variable afterwards. Then write the same thing
  with an IIFE and show the value is frozen.
- [ ] Write a closure over an array, mutate the array from outside, and then fix it with a copy taken
  inside the factory.
- [ ] Write `partial` and `curry` yourself. Show which of them works on a function with a rest
  parameter, and explain why.
- [ ] Write a memoised function, print its hit/miss/size stats, then call it with two structurally
  equal objects and explain the miss.
- [ ] Write a `once` that commits its flag too early, reproduce the silent `undefined`, and fix it by
  moving one line.

## Solutions

:::solution Exercise 1
A closure, and the proof that its state is unreachable.

```js run
// Exercise 1: a closure is a function plus the bindings it was written among.
const sep = (t) => console.log("\n-- " + t);

sep("an inner function sees the outer function's bindings");
function outer(x) {
  function inner(y) {
    return x + y;
  }
  return inner;
}
const add10 = outer(10);
console.log("add10(5)      ", add10(5));
console.log("add10(1)      ", add10(1), "(x is still 10 after outer returned)");

sep("two calls to the factory make two independent bindings");
function makeWallet(opening) {
  let amount = opening;
  return {
    deposit: (n) => (amount += n),
    balance: () => amount,
  };
}
const w1 = makeWallet(100);
const w2 = makeWallet(0);
w1.deposit(50);
console.log("w1 balance    ", w1.balance());
console.log("w2 balance    ", w2.balance(), "(untouched by w1)");

sep("the binding is invisible from outside -- it is not a property");
console.log("Object.keys(w1)", JSON.stringify(Object.keys(w1)));
console.log("'amount' in w1", "amount" in w1, "(the private binding is not a key)");
console.log("w1.amount     ", w1.amount, "(unreachable from out here)");

sep("several closures made in one call share one binding");
function makePair() {
  let n = 0;
  return { inc: () => ++n, read: () => n };
}
const pair = makePair();
pair.inc();
pair.inc();
console.log("after 2 incs  ", pair.read());
const detachedInc = pair.inc;
detachedInc();
console.log("after detached", pair.read(), "(the binding is shared, not copied)");

sep("and the binding outlives the call that created it");
function counterFrom(start) {
  let n = start;
  return () => ++n;
}
const tick = counterFrom(0);
console.log("tick() x3     ", tick(), tick(), tick());
console.log("a fresh one   ", counterFrom(100)(), "(a separate binding)");
```

```text

-- an inner function sees the outer function's bindings
add10(5)       15
add10(1)       11 (x is still 10 after outer returned)

-- two calls to the factory make two independent bindings
w1 balance     150
w2 balance     0 (untouched by w1)

-- the binding is invisible from outside -- it is not a property
Object.keys(w1) ["deposit","balance"]
'amount' in w1 false (the private binding is not a key)
w1.amount      undefined (unreachable from out here)

-- several closures made in one call share one binding
after 2 incs   2
after detached 3 (the binding is shared, not copied)

-- and the binding outlives the call that created it
tick() x3      1 2 3
a fresh one    101 (a separate binding)
```

`add10` is `outer(10)`, and `add10(5)` is `15` while `add10(1)` is `11` — `x` is still `10` after
`outer` returned. That is the smallest possible closure: one parameter, captured.

The wallet group shows two factories make two bindings. `w1` opens at `100` and takes a `50` deposit,
so `w1 balance 150`; `w2` opens at `0` and is `0`, untouched. The privacy group is the claim from the
chapter made concrete: `Object.keys(w1)` is `["deposit","balance"]`, `'amount' in w1` is `false`, and
`w1.amount` is `undefined`. Note the private binding is named `amount` rather than `balance`, so the
test is not accidentally measuring the *method* of that name.

The last two groups are sharing and lifetime. `pair.inc()` twice leaves `after 2 incs 2`, and then a
*detached* reference — `const detachedInc = pair.inc` — still works, giving `after detached 3`,
because an arrow closure needs no receiver. Finally `tick()` returns `1 2 3` across three calls while a
fresh `counterFrom(100)()` returns `101`: the binding persists between calls, and a second call to the
factory gets its own.
:::

:::solution Exercise 2
What is captured, and when a copy is required.

```js run
// Exercise 2: what a closure captures, and when a copy is needed.
const sep = (t) => console.log("\n-- " + t);

sep("the closure sees the variable, so a later write is visible");
let mode = "light";
const readMode = () => mode;
console.log("now            ", readMode());
mode = "dark";
console.log("after the write", readMode());

sep("a snapshot copies the value at creation time instead");
let theme = "light";
const snapshot = ((v) => () => v)(theme);
theme = "dark";
console.log("variable now   ", theme);
console.log("snapshot says  ", snapshot(), "(it kept the old value)");

sep("an object is captured by reference, so the caller can still change it");
function sumOf(nums) {
  return () => nums.reduce((a, b) => a + b, 0);
}
const nums = [1, 2];
const shared = sumOf(nums);
console.log("sum()          ", shared());

sep("copying inside the factory is the fix");
function sumOfCopy(nums) {
  const own = [...nums];
  return () => own.reduce((a, b) => a + b, 0);
}
const nums2 = [1, 2];
const shared2 = sumOf(nums2);
const copied = sumOfCopy(nums2);
nums2.push(3);
console.log("nums2 is now   ", JSON.stringify(nums2));
console.log("shared2        ", shared2(), "(the array changed under it)");
console.log("copied         ", copied(), "(the snapshot did not)");

sep("a `const` binding stops reassignment, not the change of a field");
const cfg = { debug: false };
const isDebug = () => cfg.debug;
cfg.debug = true;
console.log("isDebug()      ", isDebug(), "(the field changed)");
console.log("const forbids `cfg = ...`, not `cfg.debug = ...`");
```

```text

-- the closure sees the variable, so a later write is visible
now             light
after the write dark

-- a snapshot copies the value at creation time instead
variable now    dark
snapshot says   light (it kept the old value)

-- an object is captured by reference, so the caller can still change it
sum()           3

-- copying inside the factory is the fix
nums2 is now    [1,2,3]
shared2         6 (the array changed under it)
copied          3 (the snapshot did not)

-- a `const` binding stops reassignment, not the change of a field
isDebug()       true (the field changed)
const forbids `cfg = ...`, not `cfg.debug = ...`
```

`readMode()` is `light` and then, after `mode = "dark"`, it is `dark`. The closure is reading the
variable. The `snapshot` beside it uses an IIFE to take a copy of the value at creation time, so it
still says `light` while `variable now` is `dark`. Those two lines are the whole chapter's distinction
in eight words each.

The middle groups are the reference case. `sum()` over `[1,2]` is `3`; then the caller pushes and the
two versions diverge — `shared2 6` against `copied 3` — because only one of them copied. The point is
not that sharing is wrong, it is that it must be a decision: a closure that reads a collection the
caller still owns will change behaviour when the caller changes the collection.

The last group is the `const` reminder. `isDebug()` reports `true` after `cfg.debug = true`, because
`const` constrains the binding and not the object the binding points at. Chapter 9 made the same
distinction about `Object.freeze`, and chapter 10 made it about a `const` array.
:::

:::solution Exercise 3
Partial application, currying, and the arity limit.

```js run
// Exercise 3: closures that remember arguments -- partial application,
// currying, bind, and a pipeline built out of them.
const sep = (t) => console.log("\n-- " + t);

const mul = (a, b) => a * b;

sep("a hand-written partial closes over the first argument");
const triple = (b) => mul(3, b);
console.log("triple(7)     ", triple(7));

sep("a general partial remembers however many you bound");
function partial(fn, ...bound) {
  return (...rest) => fn(...bound, ...rest);
}
const timesTen = partial(mul, 10);
console.log("timesTen(4)   ", timesTen(4));
console.log("partial(mul, 2)(5)", partial(mul, 2)(5));

sep("currying takes one argument at a time and waits for enough");
const curry = (fn) => {
  const arity = fn.length;
  const step = (got) => (...next) => {
    const all = [...got, ...next];
    return all.length >= arity ? fn(...all) : step(all);
  };
  return step([]);
};
const curriedMul = curry(mul);
console.log("curriedMul(3)(7)", curriedMul(3)(7));
console.log("arity it saw  ", mul.length);

sep("but a rest parameter reports arity 0, so currying cannot tell when to stop");
const sumAll = (...ns) => ns.reduce((a, b) => a + b, 0);
console.log("sumAll.length ", sumAll.length);
console.log("curry(sumAll)(1, 2)", curry(sumAll)(1, 2), "(it stopped after one call)");

sep("bind does partial application and fixes the receiver");
const greet = function (greeting, name) {
  return `${greeting}, ${name}`;
};
const hi = greet.bind(null, "hi");
console.log("hi('Ada')     ", hi("Ada"));
console.log("greet.length  ", greet.length);
console.log("hi.length     ", hi.length, "(one argument was bound away)");

sep("and a pipeline is a list of these");
const pipe = (...fns) => (x) => fns.reduce((a, fn) => fn(a), x);
const inc = (n) => n + 1;
const double = (n) => n * 2;
console.log("pipe(inc, double)(3)", pipe(inc, double)(3));
console.log("pipe(double, inc)(3)", pipe(double, inc)(3), "(order matters)");
```

```text

-- a hand-written partial closes over the first argument
triple(7)      21

-- a general partial remembers however many you bound
timesTen(4)    40
partial(mul, 2)(5) 10

-- currying takes one argument at a time and waits for enough
curriedMul(3)(7) 21
arity it saw   2

-- but a rest parameter reports arity 0, so currying cannot tell when to stop
sumAll.length  0
curry(sumAll)(1, 2) 3 (it stopped after one call)

-- bind does partial application and fixes the receiver
hi('Ada')      hi, Ada
greet.length   2
hi.length      1 (one argument was bound away)

-- and a pipeline is a list of these
pipe(inc, double)(3) 8
pipe(double, inc)(3) 7 (order matters)
```

`triple(7)` is `21` from a hand-written partial, and `timesTen(4)` is `40` from the general one. The
general `partial` is a closure over `bound`, an array of the arguments it was given.

The curry group is the same idea one argument at a time. `curriedMul(3)(7)` is `21`, and `arity it saw`
is `2` — read from `mul.length`, which is why `curry` knows when to stop. The next group is where that
stops working: `sumAll.length` is `0` because a rest parameter contributes nothing to the declared
arity, so `curry(sumAll)(1, 2)` returns `3` — a number, because the currier believed it had enough
after the first call. `fn.length` is a property of the declaration, not of the function's intent.

The bind group is the same partial application with `this` handled too. `hi("Ada")` is `hi, Ada`,
`greet.length` is `2`, and `hi.length` is `1` — `bind` removes the bound arguments from the reported
arity. The last group composes two of these into a pipeline: `pipe(inc, double)(3)` is `8` while
`pipe(double, inc)(3)` is `7`, so a pipeline's order is part of its meaning.
:::

:::solution Exercise 4
A cache, its stats, and the two ways the key goes wrong.

```js run
// Exercise 4: a closure used as a cache.  Every problem with memoisation
// is a cache problem rather than a closure problem.
const sep = (t) => console.log("\n-- " + t);

function memoize(fn) {
  const cache = new Map();
  let hits = 0;
  let misses = 0;
  const wrapped = (key) => {
    if (cache.has(key)) {
      hits += 1;
      return cache.get(key);
    }
    misses += 1;
    const value = fn(key);
    cache.set(key, value);
    return value;
  };
  wrapped.stats = () => ({ hits, misses, size: cache.size });
  return wrapped;
}

let calls = 0;
const slowLen = (s) => {
  calls += 1;
  return s.length;
};
const fastLen = memoize(slowLen);

sep("a repeated argument does the work once");
console.log("fastLen('ab') ", fastLen("ab"), "calls:", calls);
console.log("fastLen('ab') ", fastLen("ab"), "calls:", calls);
console.log("fastLen('abc')", fastLen("abc"), "calls:", calls);
console.log("stats         ", JSON.stringify(fastLen.stats()));

sep("the key is whatever you pass, and Map compares objects by identity");
const byObj = memoize((o) => Object.keys(o).length);
console.log("byObj({a:1})  ", byObj({ a: 1 }));
console.log("byObj({a:1})  ", byObj({ a: 1 }), "(a new object, so a miss)");
console.log("stats         ", JSON.stringify(byObj.stats()));

sep("canonicalising the key first turns those into one entry");
const byKey = memoize((s) => s.length);
const canon = (o) => JSON.stringify(o, Object.keys(o).sort());
console.log("byKey(canon)  ", byKey(canon({ a: 1 })));
console.log("byKey(canon)  ", byKey(canon({ a: 1 })), "(a hit now)");
console.log("stats         ", JSON.stringify(byKey.stats()));

sep("the cache never shrinks, which is the half that bites in production");
const unbounded = memoize((n) => n);
for (let i = 0; i < 100; i++) unbounded(i);
console.log("100 distinct keys -> size", unbounded.stats().size);
console.log("a real cache needs a bound and an eviction policy");

sep("and the wrapped function is a different function");
console.log("fastLen === slowLen", fastLen === slowLen);
console.log("fastLen.name      ", JSON.stringify(fastLen.name));
```

```text

-- a repeated argument does the work once
fastLen('ab')  2 calls: 1
fastLen('ab')  2 calls: 1
fastLen('abc') 3 calls: 2
stats          {"hits":1,"misses":2,"size":2}

-- the key is whatever you pass, and Map compares objects by identity
byObj({a:1})   1
byObj({a:1})   1 (a new object, so a miss)
stats          {"hits":0,"misses":2,"size":2}

-- canonicalising the key first turns those into one entry
byKey(canon)   7
byKey(canon)   7 (a hit now)
stats          {"hits":1,"misses":1,"size":1}

-- the cache never shrinks, which is the half that bites in production
100 distinct keys -> size 100
a real cache needs a bound and an eviction policy

-- and the wrapped function is a different function
fastLen === slowLen false
fastLen.name       "wrapped"
```

`fastLen("ab")` runs the underlying function once and reports `calls: 1`; the second call is still
`calls: 1`. A third distinct key raises it to `2`, and the stats read
`{"hits":1,"misses":2,"size":2}` — the same shape as the chapter's example, on a different function.

The object-key group is the failure. `byObj({a:1})` twice leaves `{"hits":0,"misses":2,"size":2}`:
`Map` compares objects by identity, and two literals are two objects. Canonicalising first fixes it —
`byKey(canon)` twice gives `{"hits":1,"misses":1,"size":1}` — because the key is now the string
`{"a":1}` rather than the object.

The last two groups are the parts that matter in production. A hundred distinct keys leave the cache at
`size 100` and nothing evicts anything, which is why a real memoisation needs a bound and a policy. And
`fastLen === slowLen` is `false` while `fastLen.name` is `"wrapped"`: the memoised function is a
different function object, so identity comparisons and log lines see the wrapper.
:::

:::solution Exercise 5
The flag, and where it has to go.

```js run
// Exercise 5: a one-time initialiser, and where the flag belongs.
const sep = (t) => console.log("\n-- " + t);

function onceBroken(fn) {
  let done = false;
  let result;
  return (...a) => {
    if (!done) {
      done = true;                 // committed before we know it worked
      result = fn(...a);
    }
    return result;
  };
}

function onceFixed(fn) {
  let done = false;
  let result;
  return (...a) => {
    if (!done) {
      const value = fn(...a);      // if this throws, nothing was committed
      done = true;
      result = value;
    }
    return result;
  };
}

sep("the broken version gives up after the first failure");
let tries = 0;
const connectBroken = onceBroken(() => {
  tries += 1;
  if (tries < 3) throw new Error(`refused (attempt ${tries})`);
  return `connected on attempt ${tries}`;
});
for (let i = 1; i <= 3; i++) {
  try {
    console.log(`call ${i}      `, connectBroken());
  } catch (err) {
    console.log(`call ${i}      `, `${err.constructor.name}: ${err.message}`);
  }
}
console.log("attempts made ", tries, "(the retries never happened)");

sep("the fixed version retries, then caches the success");
let tries2 = 0;
const connectFixed = onceFixed(() => {
  tries2 += 1;
  if (tries2 < 3) throw new Error(`refused (attempt ${tries2})`);
  return `connected on attempt ${tries2}`;
});
for (let i = 1; i <= 4; i++) {
  try {
    console.log(`call ${i}      `, connectFixed());
  } catch (err) {
    console.log(`call ${i}      `, `${err.constructor.name}: ${err.message}`);
  }
}
console.log("attempts made ", tries2);

sep("the flag, not the returned value, is what marks it done");
let ran = 0;
const returnsUndefined = onceFixed(() => {
  ran += 1;
  return undefined;
});
console.log("first         ", String(returnsUndefined()), "ran:", ran);
console.log("second        ", String(returnsUndefined()), "ran:", ran);
console.log("so a legitimate undefined must not be read as 'not yet'");
```

```text

-- the broken version gives up after the first failure
call 1       Error: refused (attempt 1)
call 2       undefined
call 3       undefined
attempts made  1 (the retries never happened)

-- the fixed version retries, then caches the success
call 1       Error: refused (attempt 1)
call 2       Error: refused (attempt 2)
call 3       connected on attempt 3
call 4       connected on attempt 3
attempts made  3

-- the flag, not the returned value, is what marks it done
first          undefined ran: 1
second         undefined ran: 1
so a legitimate undefined must not be read as 'not yet'
```

The broken version reproduces the scenario exactly: `call 1` throws `Error: refused (attempt 1)`, then
`call 2` and `call 3` return `undefined`, and `attempts made` is `1`. The wrapper had already committed
before the throw, so the retries were never attempted.

The fixed version moves one line. `call 1` and `call 2` both throw — with the attempt number in the
message, so the retry is visible in the transcript — and `call 3` returns
`connected on attempt 3`. `call 4` returns the cached result and `attempts made` is still `3`.

The last group is the part that is easy to get wrong even after fixing the ordering. A function that
legitimately returns `undefined` still runs once: `first undefined ran: 1` and
`second undefined ran: 1`. The flag, not the result, is what marks the call as done — so a
`if (!result)` implementation would re-run this function on every call, which is the same class of bug
as the one the scenario described, arrived at from the other direction.
:::
