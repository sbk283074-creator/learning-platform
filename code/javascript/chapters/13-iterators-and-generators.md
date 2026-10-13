---
chapter: 13
part: 2
title: Iterators and Generators
summary: Learn the one method `for..of` actually looks for, why a generator is a function that can pause, how laziness makes an infinite sequence usable, what `yield*` delegates, and why an iterator is a cursor rather than a collection.
minutes: 60
tags: [iterators, generators, lazy-evaluation, yield-delegation, symbol-iterator]
---

`for..of` does not know about arrays. It knows about a single method name — `Symbol.iterator` — and
anything that has one can be iterated. That is the whole protocol, and it is why `for..of`, spread,
`Array.from` and destructuring all work on the same objects without any of them being special-cased.

Generators are the second half. A generator function returns an iterator, and its body runs *lazily* —
one step per request, pausing at each `yield`. That single property is what makes an infinite sequence
usable, a pipeline process one element at a time instead of one stage at a time, and a tree walk a
four-line function. It is also where the chapter's one serious bug lives, because an iterator is a
cursor that moves, and a cursor stored in a field is a cursor that will be empty the second time.

## The iteration protocol is one method

```js run
// for..of does not know about arrays.  It knows about one method name.
const sep = (t) => console.log("\n-- " + t);

const range = {
  from: 1,
  to: 4,
  [Symbol.iterator]() {
    let current = this.from;
    const last = this.to;
    return {
      next() {
        return current <= last
          ? { value: current++, done: false }
          : { value: undefined, done: true };
      },
      // An iterator must itself be iterable, or `for..of` cannot use it.
      [Symbol.iterator]() {
        return this;
      },
    };
  },
};

sep("an object with Symbol.iterator works everywhere an array does");
console.log("[...range]        ", JSON.stringify([...range]));
const collected = [];
for (const n of range) collected.push(n * 10);
console.log("for..of           ", JSON.stringify(collected));
console.log("Array.from        ", JSON.stringify(Array.from(range)));
const [first, second] = range;
console.log("destructuring     ", JSON.stringify([first, second]));

sep("the iterator is stateful, so it is used up");
const it = range[Symbol.iterator]();
console.log("first next()      ", JSON.stringify(it.next()));
console.log("second next()     ", JSON.stringify(it.next()));

sep("spreading twice starts over, because each spread asks for a new iterator");
console.log("again             ", JSON.stringify([...range]));
console.log("and again         ", JSON.stringify([...range]));

sep("array-like is not iterable -- the two are different questions");
const arrayLike = { 0: "a", 1: "b", length: 2 };
console.log("Array.from works  ", JSON.stringify(Array.from(arrayLike)));
try {
  [...arrayLike];
} catch (err) {
  console.log("spread does not   ", `${err.constructor.name}: ${err.message}`);
}
console.log("typeof arrayLike[Symbol.iterator]", typeof arrayLike[Symbol.iterator]);

sep("what already has Symbol.iterator");
for (const name of ["Array", "String", "Set", "Map"]) {
  const ctor = globalThis[name];
  console.log(`  ${name.padEnd(7)}`, typeof ctor.prototype[Symbol.iterator]);
}
console.log("  Object ", typeof Object.prototype[Symbol.iterator], "(and that is why `for..of` on a plain object throws)");
try {
  for (const x of { a: 1 }) void x;
} catch (err) {
  console.log("for..of on {}     ", `${err.constructor.name}: ${err.message}`);
}

sep("a string iterates by code point, not by code unit");
const emoji = "a\u{1F600}b";
console.log("length            ", emoji.length);
console.log("[...emoji].length ", [...emoji].length);
console.log("[...emoji]        ", JSON.stringify([...emoji]));
```

```text

-- an object with Symbol.iterator works everywhere an array does
[...range]         [1,2,3,4]
for..of            [10,20,30,40]
Array.from         [1,2,3,4]
destructuring      [1,2]

-- the iterator is stateful, so it is used up
first next()       {"value":1,"done":false}
second next()      {"value":2,"done":false}

-- spreading twice starts over, because each spread asks for a new iterator
again              [1,2,3,4]
and again          [1,2,3,4]

-- array-like is not iterable -- the two are different questions
Array.from works   ["a","b"]
spread does not    TypeError: arrayLike is not iterable
typeof arrayLike[Symbol.iterator] undefined

-- what already has Symbol.iterator
  Array   function
  String  function
  Set     function
  Map     function
  Object  undefined (and that is why `for..of` on a plain object throws)
for..of on {}      TypeError: {(intermediate value)} is not iterable

-- a string iterates by code point, not by code unit
length             4
[...emoji].length  3
[...emoji]         ["a","😀","b"]
```

`range` is a plain object with a `from`, a `to` and one computed method. That method returns an object
with a `next()`, and `next()` returns `{ value, done }`. That is the entire contract, and the first
group is the proof that nothing else is needed: `[...range]` is `[1,2,3,4]`, `for..of` collects
`[10,20,30,40]`, `Array.from` gives `[1,2,3,4]`, and destructuring pulls `[1,2]`. Four different
features, one method.

Note the second `[Symbol.iterator]` on the *iterator* itself, returning `this`. That is not decoration:
the protocol requires an iterator to be iterable, or `for..of` cannot accept what `next()` came from.

The second group is the statefulness. Calling `next()` twice on one iterator gives
`{"value":1,"done":false}` and then `{"value":2,"done":false}` — the object remembers where it is. But
the third group shows that spreading twice starts over, because each spread asks the *object* for a new
iterator rather than reusing one. The distinction between "the object is iterable" and "the iterator is
a cursor" is the whole of the bug at the end of this chapter.

The fourth group separates two questions people conflate. `{ 0: "a", 1: "b", length: 2 }` is
*array-like*: `Array.from` handles it and gives `["a","b"]`, because it reads indices and a length.
Spread does not — `TypeError: arrayLike is not iterable` — and the line below explains why:
`typeof arrayLike[Symbol.iterator]` is `undefined`. Array-like and iterable are different
capabilities, and only one of them is a protocol.

The fifth group is the inventory. `Array`, `String`, `Set` and `Map` all have a `Symbol.iterator` on
their prototype. `Object.prototype` does not, which is exactly why `for..of` on `{ a: 1 }` throws
`TypeError: {(intermediate value)} is not iterable` — and why chapter 9 needed `Object.entries` to
iterate a plain object.

The last group is the payoff for chapter 4. The string `"a😀b"` has a `length` of `4` but spreads to
three elements, `["a","😀","b"]`. `length` counts UTF-16 code units; iteration walks *code points*. The
protocol is doing real work here, and it is the reason `[...str]` is the right way to split a string
into characters.

## Generators

```js run
// A generator function returns an iterator, and the body runs lazily.
const sep = (t) => console.log("\n-- " + t);

function* three() {
  console.log("  body started");
  yield 1;
  console.log("  between 1 and 2");
  yield 2;
  return "done";
}

sep("nothing in the body runs until the first next()");
const it = three();
console.log("created the iterator");
console.log("next()  ", JSON.stringify(it.next()));
console.log("next()  ", JSON.stringify(it.next()));
console.log("next()  ", JSON.stringify(it.next()));
console.log("next()  ", JSON.stringify(it.next()), "(stays done)");

sep("the returned value is not yielded, so for..of never sees it");
function* withReturn() {
  yield 1;
  yield 2;
  return "ignored by for..of";
}
console.log("for..of    ", JSON.stringify([...withReturn()]));
const manual = withReturn();
manual.next();
manual.next();
console.log("manual     ", JSON.stringify(manual.next()));

sep("a generator object is both an iterator and an iterable");
function* g() {
  yield "x";
}
const obj = g();
console.log("obj[Symbol.iterator]() === obj", obj[Symbol.iterator]() === obj);
console.log("so it can be spread           ", JSON.stringify([...obj]));

sep("yield is an expression, so the caller can send a value back in");
function* adder() {
  const a = yield "give me a";
  const b = yield "give me b";
  return a + b;
}
const conv = adder();
console.log("next()      ", JSON.stringify(conv.next()));
console.log("next(10)    ", JSON.stringify(conv.next(10)));
console.log("next(32)    ", JSON.stringify(conv.next(32)));

sep("the first next() argument is discarded -- there is nothing to receive it");
const conv2 = adder();
console.log("next(999)   ", JSON.stringify(conv2.next(999)));

sep("a yield inside a loop is one suspension point, used many times");
function* counted(limit) {
  for (let i = 1; i <= limit; i++) {
    yield i * i;
  }
}
console.log("counted(4)  ", JSON.stringify([...counted(4)]));

sep("and a generator can be closed early, which is what break does");
function* noisy() {
  try {
    yield 1;
    yield 2;
    yield 3;
  } finally {
    console.log("  finally ran");
  }
}
for (const v of noisy()) {
  console.log("saw", v);
  if (v === 2) break;
}
```

```text

-- nothing in the body runs until the first next()
created the iterator
  body started
next()   {"value":1,"done":false}
  between 1 and 2
next()   {"value":2,"done":false}
next()   {"value":"done","done":true}
next()   {"done":true} (stays done)

-- the returned value is not yielded, so for..of never sees it
for..of     [1,2]
manual      {"value":"ignored by for..of","done":true}

-- a generator object is both an iterator and an iterable
obj[Symbol.iterator]() === obj true
so it can be spread            ["x"]

-- yield is an expression, so the caller can send a value back in
next()       {"value":"give me a","done":false}
next(10)     {"value":"give me b","done":false}
next(32)     {"value":42,"done":true}

-- the first next() argument is discarded -- there is nothing to receive it
next(999)    {"value":"give me a","done":false}

-- a yield inside a loop is one suspension point, used many times
counted(4)   [1,4,9,16]

-- and a generator can be closed early, which is what break does
saw 1
saw 2
  finally ran
```

A `function*` is a function that can pause. The first group shows when it starts: creating the iterator
prints nothing from the body, and `body started` appears only when `next()` is called. The three
`next()` calls interleave with the body's own output — `between 1 and 2` prints *after* the first
`{"value":1,"done":false}` — because the body runs between the calls, not before them.

The second group is the rule that surprises everyone. `withReturn` yields `1` and `2` and then returns
`"ignored by for..of"`. Spreading it gives `[1,2]` — the return value is *not* yielded. Driving it by
hand shows where the value went: the third `next()` is
`{"value":"ignored by for..of","done":true}`, so the return value arrives on the call that reports
`done`. `for..of` stops at `done` and discards it, which is why the return value is only reachable from
a manual loop.

The third group is the identity that makes generators compose. `obj[Symbol.iterator]() === obj` is
`true`: a generator object is *both* an iterator and an iterable, because it has `next()` and it has
`Symbol.iterator` returning itself. So it can be spread — `["x"]` — and passed to anything expecting an
iterable, including another generator.

The fourth group is two-way communication. `yield` is an expression, not a statement, so its value is
whatever the caller passes to the *next* `next()`. `conv.next()` yields `"give me a"`; `conv.next(10)`
resumes with `a = 10`, yields `"give me b"`; `conv.next(32)` resumes with `b = 32` and returns `42`.
The fifth group is the exception that proves the asymmetry: `conv2.next(999)` still yields
`"give me a"`, because the first call has no paused `yield` to receive anything. The argument is
discarded.

The sixth and seventh groups are the two habits generators make possible. A `yield` inside a loop is one
suspension point used many times — `counted(4)` is `[1,4,9,16]` — so a generator can describe a sequence
with ordinary control flow. And a generator can be closed early: the `for..of` loop `break`s after `saw
2`, and the body's `finally` block runs, printing `finally ran`. A `break` out of a generator loop is a
cleanup guarantee, which the next-but-one section relies on.

## Laziness

```js run
// Generators are lazy, so an infinite one is usable as long as the
// consumer stops asking.
const sep = (t) => console.log("\n-- " + t);

let produced = 0;

function* naturals() {
  let n = 0;
  while (true) {
    produced += 1;
    yield n++;
  }
}

function* take(iterable, limit) {
  if (limit <= 0) return;
  let seen = 0;
  for (const value of iterable) {
    yield value;
    seen += 1;
    if (seen >= limit) return;      // stop before pulling one more
  }
}

sep("take asks for five and the infinite generator produces five");
console.log("take(naturals(), 5)", JSON.stringify([...take(naturals(), 5)]));
console.log("bodies run        ", produced);

sep("the same generator with a different limit costs a different amount");
produced = 0;
console.log("take(naturals(), 2)", JSON.stringify([...take(naturals(), 2)]));
console.log("bodies run        ", produced);

sep("a lazy pipeline does one element at a time, not one stage at a time");
produced = 0;
const pipeline = take(
  (function* () {
    for (const n of naturals()) {
      if (n % 2 === 0) yield n * 10;
    }
  })(),
  3
);
console.log("evens * 10        ", JSON.stringify([...pipeline]));
console.log("bodies run        ", produced, "(5 naturals for 3 evens)");

sep("by contrast, an eager version builds every intermediate array");
const eagerSource = Array.from({ length: 6 }, (_, i) => i);
const eager = eagerSource.filter((n) => n % 2 === 0).map((n) => n * 10).slice(0, 3);
console.log("eager result      ", JSON.stringify(eager));
console.log("and it had to know the length up front");

sep("takeWhile shows the other common shape");
function* takeWhile(iterable, keep) {
  for (const value of iterable) {
    if (!keep(value)) return;
    yield value;
  }
}
produced = 0;
console.log("takeWhile < 4     ", JSON.stringify([...takeWhile(naturals(), (n) => n < 4)]));
console.log("bodies run        ", produced, "(one extra, to discover the stop)");

sep("and a generator that is never consumed never runs at all");
produced = 0;
const unused = naturals();
console.log("bodies run        ", produced);
console.log("calling next() once makes it run once");
unused.next();
console.log("bodies run        ", produced);
```

```text

-- take asks for five and the infinite generator produces five
take(naturals(), 5) [0,1,2,3,4]
bodies run         5

-- the same generator with a different limit costs a different amount
take(naturals(), 2) [0,1]
bodies run         2

-- a lazy pipeline does one element at a time, not one stage at a time
evens * 10         [0,20,40]
bodies run         5 (5 naturals for 3 evens)

-- by contrast, an eager version builds every intermediate array
eager result       [0,20,40]
and it had to know the length up front

-- takeWhile shows the other common shape
takeWhile < 4      [0,1,2,3]
bodies run         5 (one extra, to discover the stop)

-- and a generator that is never consumed never runs at all
bodies run         0
calling next() once makes it run once
bodies run         1
```

`naturals()` is an infinite generator — `while (true) yield n++` — and it is perfectly usable because
nothing runs until it is asked. `take(naturals(), 5)` produces `[0,1,2,3,4]` and the body ran exactly
`5` times. Changing the limit to `2` changes the cost to `2`. A generator's cost is set by the
consumer, not by the producer.

The third group is the reason laziness matters beyond infinite sequences. The pipeline filters the
naturals to evens and multiplies by ten, and takes three: `[0,20,40]`. The counter says the source ran
`5` times — five naturals to find three evens. An *eager* version would have built the whole filtered
array first. The fourth group shows that version: the same result, `[0,20,40]`, from
`filter(...).map(...).slice(...)` — with the comment that it had to know the length up front. Eager
pipelines allocate an intermediate array per stage; a generator pipeline allocates nothing and stops as
soon as the consumer does.

The fifth group is the other common shape. `takeWhile` stops at the first element that fails the
predicate, so `takeWhile(naturals(), (n) => n < 4)` is `[0,1,2,3]` and the body ran `5` times — one
extra, to *discover* the stop. That extra pull is unavoidable in this design and worth knowing about,
because it is why a lazy pipeline can be one element ahead of what it has emitted.

The last group is the extreme case. Creating `naturals()` without consuming it leaves the body's run
count at `0`, and one `next()` makes it `1`. An unconsumed generator has done nothing at all — which is
also why a generator that is created and never used cannot leak resources the way an eager
initialisation can.

## Delegation with `yield*`

```js run
// yield* hands the whole iteration to another iterable and forwards its
// values, and its return value becomes the value of the yield* expression.
const sep = (t) => console.log("\n-- " + t);

function* inner() {
  yield 1;
  yield 2;
  return "inner return";
}

function* outer() {
  const got = yield* inner();
  console.log("  yield* produced", JSON.stringify(got));
  yield "after";
}

sep("yield* forwards values, and picks up the inner return value");
console.log("outer()           ", JSON.stringify([...outer()]));

sep("without yield*, the inner iterator is a single value, not its contents");
function* naive() {
  yield inner();
  yield "after";
}
console.log("naive()           ", JSON.stringify([...naive()].map((v) => (typeof v === "string" ? v : "<generator>"))));

sep("yield* works on any iterable, not only a generator");
function* mixed() {
  yield* [1, 2];
  yield* "ab";
  yield* new Set([3, 3, 4]);
}
console.log("mixed()           ", JSON.stringify([...mixed()]));

sep("so recursion is a yield* in a loop");
function* tree(node) {
  yield node.name;
  for (const child of node.children) {
    yield* tree(child);
  }
}
const root = {
  name: "root",
  children: [
    { name: "a", children: [{ name: "a1", children: [] }] },
    { name: "b", children: [] },
  ],
};
console.log("depth first       ", JSON.stringify([...tree(root)]));

sep("and delegation keeps the two-way channel open");
function* echo() {
  const first = yield "ready";
  yield `echo: ${first}`;
}
function* front() {
  yield* echo();
  yield "front is done";
}
const it = front();
console.log("next()            ", JSON.stringify(it.next()));
console.log("next('hi')        ", JSON.stringify(it.next("hi")));
console.log("next()            ", JSON.stringify(it.next()));
```

```text

-- yield* forwards values, and picks up the inner return value
  yield* produced "inner return"
outer()            [1,2,"after"]

-- without yield*, the inner iterator is a single value, not its contents
naive()            ["<generator>","after"]

-- yield* works on any iterable, not only a generator
mixed()            [1,2,"a","b",3,4]

-- so recursion is a yield* in a loop
depth first        ["root","a","a1","b"]

-- and delegation keeps the two-way channel open
next()             {"value":"ready","done":false}
next('hi')         {"value":"echo: hi","done":false}
next()             {"value":"front is done","done":false}
```

`yield* inner()` hands the iteration to another iterable and forwards every value. The first group shows
the part that is easy to miss: the value of the whole `yield*` expression is the inner generator's
*return* value, so `const got = yield* inner()` receives `"inner return"` and `outer()` yields
`[1,2,"after"]`.

The second group is the mistake this prevents. `yield inner()` — without the star — yields the
generator *object* as a single value, so `naive()` gives `["<generator>","after"]`. The star is the
difference between "hand over the iteration" and "hand over the thing that iterates".

The third group shows `yield*` is about the protocol rather than about generators: `mixed()` delegates
to an array, a string and a `Set`, giving `[1,2,"a","b",3,4]`. Anything with a `Symbol.iterator` will
do.

The fourth group is the idiom this buys. `tree` walks a node's name and then recurses into children
with `yield* tree(child)` inside a `for..of` — four lines, and the result is a proper depth-first
traversal, `["root","a","a1","b"]`. The recursion is ordinary recursion; `yield*` is what makes it
produce a flat sequence.

The fifth group is the guarantee that delegation is transparent in both directions. In `front()`, which
delegates to `echo()`, the caller's `next("hi")` reaches the inner generator's paused `yield` — it
returns `echo: hi` — and then `front`'s own `front is done` follows. Values travel back through the
delegation exactly as they would without it.

## Closing a generator

```js run
// Closing a generator early: return(), throw(), and the finally that
// makes cleanup reliable.
const sep = (t) => console.log("\n-- " + t);

const log = [];
function* resource() {
  log.push("acquire");
  try {
    yield 1;
    yield 2;
    yield 3;
  } finally {
    log.push("release");
  }
}

sep("return() stops the generator and runs the finally block");
const it = resource();
console.log("next()            ", JSON.stringify(it.next()));
console.log("return('stopped') ", JSON.stringify(it.return("stopped")));
console.log("log               ", JSON.stringify(log));

sep("a break in for..of calls return() for you");
log.length = 0;
for (const v of resource()) {
  log.push(`saw ${v}`);
  if (v === 1) break;
}
console.log("log               ", JSON.stringify(log));

sep("an exception thrown in from outside also runs the finally");
log.length = 0;
const it2 = resource();
it2.next();
try {
  it2.throw(new Error("from the caller"));
} catch (err) {
  console.log("caught            ", `${err.constructor.name}: ${err.message}`);
}
console.log("log               ", JSON.stringify(log));

sep("but a generator that catches it can keep going");
function* resilient() {
  try {
    yield 1;
    yield 2;
  } catch (err) {
    yield `recovered from ${err.message}`;
  } finally {
    log.push("resilient released");
  }
}
log.length = 0;
const it3 = resilient();
it3.next();
console.log("throw()           ", JSON.stringify(it3.throw(new Error("boom"))));
console.log("then next()       ", JSON.stringify(it3.next()));
console.log("log               ", JSON.stringify(log));

sep("an error thrown in the loop body closes the generator too");
log.length = 0;
function* simple() {
  try {
    yield 1;
    yield 2;
  } finally {
    log.push("simple released");
  }
}
try {
  for (const v of simple()) {
    if (v === 1) throw new Error("body failed");
  }
} catch (err) {
  console.log("body error        ", err.message);
}
console.log("log               ", JSON.stringify(log), "(closed on the way out)");
```

```text

-- return() stops the generator and runs the finally block
next()             {"value":1,"done":false}
return('stopped')  {"value":"stopped","done":true}
log                ["acquire","release"]

-- a break in for..of calls return() for you
log                ["acquire","saw 1","release"]

-- an exception thrown in from outside also runs the finally
caught             Error: from the caller
log                ["acquire","release"]

-- but a generator that catches it can keep going
throw()            {"value":"recovered from boom","done":false}
then next()        {"done":true}
log                ["resilient released"]

-- an error thrown in the loop body closes the generator too
body error         body failed
log                ["simple released"] (closed on the way out)
```

A generator that acquires something must be able to release it, and the mechanism is `finally`.
`resource()` pushes `"acquire"`, yields three values and pushes `"release"` in a `finally`. The first
group calls `return("stopped")` after one `next()`, and the log reads `["acquire","release"]` — the
cleanup ran even though the generator never reached its last `yield`.

The second group is the case you get for free. A `break` inside `for..of` calls `return()` on the
iterator for you, so the log is `["acquire","saw 1","release"]` without a single explicit call. That is
why `for..of` is preferable to a manual `next()` loop: it closes what it opened.

The third group is the exceptional path. `it2.throw(new Error("from the caller"))` injects an exception
at the paused `yield`, the `finally` runs, and the error propagates to the caller's `catch`, which
prints `caught Error: from the caller`. The log is `["acquire","release"]` again.

The fourth group is the difference between a generator that survives and one that does not. `resilient`
has a `catch` around its yields, so `throw()` is answered with
`{"value":"recovered from boom","done":false}` and the generator is still alive; the following `next()`
is `{"done":true}`. The log is `["resilient released"]` — one entry, because the `finally` ran once on
the way out. A `catch` inside a generator is how you decide whether an injected error is fatal.

The last group closes the loop with the second. A `throw` in the *loop body* — not injected, just an
error in your own code — also closes the generator on the way out, leaving
`["simple released"]`. Whether the generator is stopped by `return()`, by `break`, by an injected
`throw()` or by an ordinary exception, the `finally` runs. That is a stronger guarantee than a manual
open/close pair, and it is the reason generators are a reasonable way to write resource handling.

## The feed that worked exactly once

:::scenario The report that was right the first time

A `Feed` class builds its iterator once, in the constructor, and stores it. Three methods read from
that stored stream.

```js run
// A feed that builds its iterator once and stores it.  The first reader
// gets the data; every later reader gets an empty stream.
const sep = (t) => console.log("\n-- " + t);

class Feed {
  #items;
  #stream;

  constructor(items) {
    this.#items = items;
    this.#stream = this.#make();       // created once, here
  }

  *#make() {
    for (const n of this.#items) {
      yield n;
    }
  }

  total() {
    let sum = 0;
    for (const n of this.#stream) sum += n;
    return sum;
  }

  count() {
    let n = 0;
    for (const v of this.#stream) n += 1;
    return n;
  }

  first() {
    for (const v of this.#stream) return v;
    return undefined;
  }
}

const feed = new Feed([1, 2, 3]);

sep("the first reader gets everything, because the iterator is fresh");
console.log("total()           ", feed.total());

sep("the second reader gets nothing, and reports it without error");
console.log("count()           ", feed.count());
console.log("first()           ", String(feed.first()));
console.log("total() again     ", feed.total());

sep("nothing throws, so the failure is a wrong number in a report");
console.log("a count of 0 and a total of 0 are both perfectly plausible values");

sep("the same trap in its smallest form");
function* rows() {
  yield "a";
  yield "b";
}
const shared = rows();
console.log("first spread      ", JSON.stringify([...shared]));
console.log("second spread     ", JSON.stringify([...shared]));
console.log("an iterator is a cursor, not a collection");
```

```text

-- the first reader gets everything, because the iterator is fresh
total()            6

-- the second reader gets nothing, and reports it without error
count()            0
first()            undefined
total() again      0

-- nothing throws, so the failure is a wrong number in a report
a count of 0 and a total of 0 are both perfectly plausible values

-- the same trap in its smallest form
first spread       ["a","b"]
second spread      []
an iterator is a cursor, not a collection
```

`total()` returns `6`, which is correct for `[1,2,3]`. Then `count()` returns `0`, `first()` returns
`undefined`, and a second `total()` returns `0`. Nothing threw.

The third group is why this is expensive. A count of `0` and a total of `0` are both *plausible values*
— they are what you would get from an empty input — so the failure looks like missing data rather than
like a bug in the class. The first method to run consumes the stream and every later method sees an
empty one, which means the symptom depends on the call order.

The last group is the same trap with nothing else attached. `const shared = rows()` stores a generator;
the first `[...shared]` gives `["a","b"]` and the second gives `[]`. The comment says it plainly: an
iterator is a cursor, not a collection. Storing one is like storing a bookmark that has already been
read to the end.

:::solution

The fix is a rule: **never store an iterator; store the data and create an iterator per consumer.**

```js run
// The fix: never store an iterator.  Store the data, and produce a new
// iterator for each consumer.
const sep = (t) => console.log("\n-- " + t);

class Feed {
  #items;

  constructor(items) {
    this.#items = items;
  }

  *#make() {
    for (const n of this.#items) {
      yield n;
    }
  }

  // A new generator per call, so every call starts from the beginning.
  total() {
    let sum = 0;
    for (const n of this.#make()) sum += n;
    return sum;
  }

  count() {
    let n = 0;
    for (const v of this.#make()) n += 1;
    return n;
  }

  // Making the object itself iterable is what lets it compose with the
  // rest of the language.
  [Symbol.iterator]() {
    return this.#make();
  }
}

const feed = new Feed([1, 2, 3]);

sep("every reader gets the whole stream");
console.log("total()           ", feed.total());
console.log("count()           ", feed.count());
console.log("total() again     ", feed.total());

sep("and because it is iterable, it works with everything else");
console.log("[...feed]         ", JSON.stringify([...feed]));
console.log("[...feed] again   ", JSON.stringify([...feed]));
console.log("map               ", JSON.stringify([...feed].map((n) => n * 2)));
console.log("spread into Math  ", Math.max(...feed));

sep("the same fix in its smallest form: hand out a generator, not the cursor");
function* rows() {
  yield "a";
  yield "b";
}
const makeRows = () => rows();
console.log("first spread      ", JSON.stringify([...makeRows()]));
console.log("second spread     ", JSON.stringify([...makeRows()]));

sep("and if the underlying data is itself a stream, say so in the name");
class LiveFeed {
  #pages;
  constructor(pages) {
    this.#pages = pages;
  }
  *#make() {
    for (const p of this.#pages) yield p;
  }
  [Symbol.iterator]() {
    return this.#make();
  }
  take(n) {
    const out = [];
    for (const v of this.#make()) {
      if (out.length >= n) break;
      out.push(v);
    }
    return out;
  }
}
const live = new LiveFeed(["p1", "p2", "p3"]);
console.log("take(2)           ", JSON.stringify(live.take(2)));
console.log("take(2) again     ", JSON.stringify(live.take(2)));
console.log("each call restarts, which is what a caller expects from take()");
```

```text

-- every reader gets the whole stream
total()            6
count()            3
total() again      6

-- and because it is iterable, it works with everything else
[...feed]          [1,2,3]
[...feed] again    [1,2,3]
map                [2,4,6]
spread into Math   3

-- the same fix in its smallest form: hand out a generator, not the cursor
first spread       ["a","b"]
second spread      ["a","b"]

-- and if the underlying data is itself a stream, say so in the name
take(2)            ["p1","p2"]
take(2) again      ["p1","p2"]
each call restarts, which is what a caller expects from take()
```

`Feed` now keeps only `#items`, and each method calls `this.#make()` — a fresh generator — so `total()`,
`count()` and a second `total()` all return `6`, `3` and `6`. The stream is not a resource being
shared; it is a description of how to walk the data, and it can be re-created as often as it is needed.

The second group is the bonus the fix unlocks. `Feed` also defines `[Symbol.iterator]()`, so it *is* an
iterable, and the rest of the language works on it: `[...feed]` is `[1,2,3]` twice, `map` produces
`[2,4,6]`, and `Math.max(...feed)` is `3`. Fixing the bug and implementing the protocol are the same
piece of work, because both say "ask me and I will give you a fresh iterator".

The third group is the fix in its smallest form: `const makeRows = () => rows()` hands out a generator
instead of the generator, and both spreads give `["a","b"]`.

The last group is the naming lesson, and it is worth taking seriously. If the underlying data really is
a stream — pages arriving one at a time, rows from a cursor that cannot be re-read — then `take(n)`
cannot honestly restart. `LiveFeed.take(2)` returns `["p1","p2"]` and does so again, because it walks a
stored array. When it could not, the method name would have to say so. A method called `take` that
silently consumes is the same bug with a friendlier surface.
:::

## A generator is not a callback

:::pitfall The iterator nobody spreads

```js run
// The pitfall: a generator function is still a function.  Passing one as a
// callback does not yield values into the caller -- it returns an iterator.
const sep = (t) => console.log("\n-- " + t);

const items = [1, 2, 3];

sep("a generator passed to map produces generators, not values");
const wrong = items.map(function* (n) {
  yield n * 2;
});
console.log("typeof wrong[0]", typeof wrong[0]);
console.log("wrong.length   ", wrong.length, "(three iterators, not three values)");
console.log("JSON sees      ", JSON.stringify(wrong), "(an iterator has no properties)");

sep("the values are inside those iterators, one spread away");
console.log("spread each    ", JSON.stringify(wrong.map((g) => [...g])));
console.log("spread again   ", JSON.stringify(wrong.map((g) => [...g])), "(used up)");

sep("yield in an ordinary callback is a parse error, not a runtime bug");
console.log("items.forEach(function (n) { yield n; })  // SyntaxError, before anything runs");

sep("a for..of inside the generator body is the shape that works");
function* doubled(list) {
  for (const n of list) {
    yield n * 2;
  }
}
console.log("doubled        ", JSON.stringify([...doubled(items)]));
```

```text

-- a generator passed to map produces generators, not values
typeof wrong[0] object
wrong.length    3 (three iterators, not three values)
JSON sees       [{},{},{}] (an iterator has no properties)

-- the values are inside those iterators, one spread away
spread each     [[2],[4],[6]]
spread again    [[],[],[]] (used up)

-- yield in an ordinary callback is a parse error, not a runtime bug
items.forEach(function (n) { yield n; })  // SyntaxError, before anything runs

-- a for..of inside the generator body is the shape that works
doubled         [2,4,6]
```

`items.map(function* (n) { yield n * 2; })` looks like it doubles every element. It does not:
`typeof wrong[0]` is `object`, `wrong.length` is `3` — three iterators rather than three values — and
`JSON.stringify` sees `[{},{},{}]`, because a generator object has no enumerable properties at all.

The values are in there, one spread away: `spread each` gives `[[2],[4],[6]]`. But the line after it is
the warning — `spread again` gives `[[],[],[]]`, `used up`. The act of reading the values consumed the
iterators, which is the previous section's bug in miniature.

The third group is the sharper edge. `yield` inside an ordinary function is not a runtime error to be
caught; it is a parse error. `items.forEach(function (n) { yield n; })` fails with
`SyntaxError: Unexpected identifier 'n'` before a single statement runs, so no `try`/`catch` and no
amount of testing will help. The only defence is that the parser tells you immediately — which it does,
loudly.

The last group is the shape that works. A `for..of` *inside* a generator body produces a real sequence
of values: `doubled(items)` is `[2,4,6]`. The rule is that `yield` belongs in the generator's own body
and never in a callback handed to something else.
:::

## What the checker knows about iteration

```ts bad
// for..of needs a method the checker can see.  A plain object has none.
const obj = { a: 1, b: 2 };

for (const value of obj) {
  console.log(value);
}
```

```text
Main.ts(4,21): error TS2488: Type '{ a: number; b: number; }' must have a '[Symbol.iterator]()' method that returns an iterator.
```

`for..of` needs a method the checker can see, and a plain object has none:
`Main.ts(4,21): error TS2488: Type '{ a: number; b: number; }' must have a '[Symbol.iterator]()' method
that returns an iterator.` The message names the requirement exactly, which is more than the runtime
does — at runtime the same program throws `TypeError: obj is not iterable` at the loop, with no
indication of what would fix it.

The difference is that the checker knows the *protocol* as a type. `Symbol.iterator` is not a magic
property name to it; it is a member of the `Iterable<T>` interface, and an object either satisfies that
interface or does not.

```ts run
// Typing iterators and generators: the yielded type, the returned type
// and the type the caller sends in are three separate parameters.
function* range(from: number, to: number): Generator<number, string, void> {
  for (let n = from; n <= to; n++) {
    yield n;
  }
  return "exhausted";
}

const it = range(1, 3);
console.log("first next()", JSON.stringify(it.next()));
const all: number[] = [...range(1, 3)];
console.log("spread", all.join(" "));

// `Iterable<T>` is the interface a `for..of` needs, so a function can
// accept an array, a Set or a generator without caring which.
function sum(values: Iterable<number>): number {
  let total = 0;
  for (const v of values) {
    total += v;
  }
  return total;
}
console.log("sum array", sum([1, 2, 3]));
console.log("sum set", sum(new Set([1, 1, 2])));
console.log("sum generator", sum(range(1, 4)));

// A generator that never returns is typed `Generator<T, never, void>`.
function* repeat<T>(value: T): Generator<T, never, void> {
  while (true) {
    yield value;
  }
}

function take<T>(source: Iterable<T>, n: number): T[] {
  const out: T[] = [];
  for (const v of source) {
    if (out.length >= n) break;
    out.push(v);
  }
  return out;
}
console.log("take from an infinite generator", take(repeat("x"), 3).join(""));
console.log("take from an array", take([1, 2, 3, 4], 2).join(" "));

// A readonly array is still iterable, so it satisfies Iterable<number>.
const frozen: readonly number[] = [10, 20];
console.log("sum readonly", sum(frozen));

// And the generator's return value has its own type, which the checker
// only gives you when you drive it by hand.
const driven = range(1, 1);
driven.next();
const finished: IteratorResult<number, string> = driven.next();
console.log("finished", finished.done, finished.value);
```

```text
first next() {"value":1,"done":false}
spread 1 2 3
sum array 6
sum set 3
sum generator 10
take from an infinite generator xxx
take from an array 1 2
sum readonly 30
finished true exhausted
```

The passing version shows how the protocol is typed. `range` is declared
`Generator<number, string, void>`: the first parameter is what it yields, the second is what it
*returns*, and the third is what the caller may send in. All three are visible in the output —
`first next() {"value":1,"done":false}` comes from the first, `spread 1 2 3` from the first again, and
`finished true exhausted` is the second, where `finished` is typed `IteratorResult<number, string>` and
its `value` is the `"exhausted"` the generator returned.

The second group is the interface that makes laziness usable across types. `sum(values:
Iterable<number>)` accepts anything with the protocol, so it works on an array (`sum array 6`), on a
`Set` — where the duplicate is dropped and `sum set 3` — and on a generator, where `sum generator 10`
walks `range(1, 4)` lazily. One signature, three kinds of source, no conversion in between.

The third group is the infinite case, typed honestly. `repeat<T>` is declared
`Generator<T, never, void>` — `never` as the return type says the body never finishes normally, which
is true of `while (true)`. That is what lets `take(repeat("x"), 3)` type-check and produce `xxx` while
`take([1,2,3,4], 2)` produces `1 2` from an ordinary array.

The last two groups are the two ways the type flows outward. `const frozen: readonly number[] = [10,20]`
is still iterable, so `sum readonly` is `30` — `readonly` restricts mutation, not iteration. And a
generator's return type only reaches you when you drive it by hand, which is why the program's final
line assigns the result of `next()` to an `IteratorResult<number, string>` explicitly: `for..of` throws
that information away, and a manual loop is how you get it back.

## Key takeaways

- **`for..of` looks for one thing: `Symbol.iterator`.** Implement it and spread, `Array.from`,
  destructuring and `for..of` all work at once.
- **An iterator must itself be iterable.** Its `Symbol.iterator` should return `this`, or `for..of`
  cannot use it.
- **An iterator is a cursor, not a collection.** It is consumed as it is read, and a second reader sees
  nothing.
- **Array-like is not iterable.** `Array.from` reads indices and a `length`; spread requires the
  protocol, and `Object.prototype` has none.
- **Strings iterate by code point.** `"a😀b".length` is `4` but it spreads to three elements, which is
  why `[...str]` is the correct way to split a string.
- **A generator's body runs lazily**, one step per `next()`, and a generator that is never consumed
  never runs at all.
- **A `return` in a generator is not a `yield`.** Its value arrives on the call that reports `done`, and
  `for..of` discards it.
- **`yield` is an expression.** The caller can send a value back in through `next(value)`, and the first
  call's argument is discarded because nothing is paused yet.
- **`yield*` delegates to any iterable** and evaluates to the inner generator's return value. Without
  the star you yield the iterator itself.
- **`finally` in a generator always runs** — on `return()`, on `break`, on an injected `throw()` and on
  an ordinary exception. That makes generators a real cleanup mechanism.
- **Never store an iterator.** Store the data and create an iterator per consumer, or the first reader
  gets everything and every later reader silently gets nothing.
- **`yield` inside a callback is a parse error**, not a runtime one. It belongs in the generator's own
  body.
- **`Iterable<T>` is the type a `for..of` needs**, so one function signature can accept an array, a
  `Set` and a generator. `Generator<T, TReturn, TNext>` types all three channels.

## Practice

- [ ] Write an object with a `Symbol.iterator` that counts down from `n` to `1`. Show it works with
  `for..of`, spread, `Array.from` and destructuring.
- [ ] Store that object's iterator and read it twice. Explain why the second read is empty, and what
  the difference is between the object and the iterator.
- [ ] Write an infinite generator of Fibonacci numbers and take the first ten. Then explain what would
  happen without laziness.
- [ ] Write a lazy `map` and `filter` over a generator, and count how many times the source ran for
  three output elements.
- [ ] Write a `yield*` tree walk. Then write the same traversal without `yield*` and explain why it is
  longer.
- [ ] Write a generator that opens and closes a resource in a `try`/`finally`. Close it three ways —
  `return()`, `break` and an injected `throw()` — and print the log each time.
- [ ] Write a class that stores its iterator in the constructor, reproduce the empty-second-reader bug,
  and fix it by creating a new iterator per method.

## Solutions

:::solution Exercise 1
The protocol, and everything it unlocks.

```js run
// Exercise 1: an object that is iterable, and what that buys.
const sep = (t) => console.log("\n-- " + t);

function makeRange(from, to, step = 1) {
  return {
    from,
    to,
    step,
    [Symbol.iterator]() {
      let current = from;
      const last = to;
      const stride = step;
      return {
        next() {
          const past = stride > 0 ? current > last : current < last;
          if (past) {
            return { value: undefined, done: true };
          }
          const value = current;
          current += stride;
          return { value, done: false };
        },
        [Symbol.iterator]() {
          return this;
        },
      };
    },
  };
}

sep("for..of, spread, Array.from and destructuring all work");
console.log("[...range]      ", JSON.stringify([...makeRange(1, 4)]));
console.log("Array.from      ", JSON.stringify(Array.from(makeRange(1, 4))));
const [a, b] = makeRange(5, 9);
console.log("destructuring   ", a, b);

sep("a step is just arithmetic inside the iterator");
console.log("step 2          ", JSON.stringify([...makeRange(0, 6, 2)]));
console.log("step -1         ", JSON.stringify([...makeRange(3, 1, -1)]));

sep("each iteration asks for a fresh iterator, so nothing is used up");
console.log("first pass      ", JSON.stringify([...makeRange(1, 3)]));
console.log("second pass     ", JSON.stringify([...makeRange(1, 3)]));

sep("but a stored iterator is a cursor, and a cursor moves");
const cursor = makeRange(1, 3)[Symbol.iterator]();
console.log("next()          ", JSON.stringify(cursor.next()));
console.log("next()          ", JSON.stringify(cursor.next()));
console.log("spread the rest ", JSON.stringify([...cursor]), "(it continued)");

sep("an iterator must be iterable itself, or for..of cannot use it");
const it = makeRange(1, 2)[Symbol.iterator]();
console.log("it[Symbol.iterator]() === it", it[Symbol.iterator]() === it);
```

```text

-- for..of, spread, Array.from and destructuring all work
[...range]       [1,2,3,4]
Array.from       [1,2,3,4]
destructuring    5 6

-- a step is just arithmetic inside the iterator
step 2           [0,2,4,6]
step -1          [3,2,1]

-- each iteration asks for a fresh iterator, so nothing is used up
first pass       [1,2,3]
second pass      [1,2,3]

-- but a stored iterator is a cursor, and a cursor moves
next()           {"value":1,"done":false}
next()           {"value":2,"done":false}
spread the rest  [3] (it continued)

-- an iterator must be iterable itself, or for..of cannot use it
it[Symbol.iterator]() === it true
```

`makeRange(1, 4)` spreads to `[1,2,3,4]`, `Array.from` gives the same, and destructuring
`makeRange(5, 9)` gives `5 6`. One method, four consumers.

The step group shows the iterator is just arithmetic: `makeRange(0, 6, 2)` is `[0,2,4,6]` and
`makeRange(3, 1, -1)` is `[3,2,1]`, so a descending range needs no new code, only a signed stride.

The last three groups are the distinction the chapter keeps returning to. Two spreads of *fresh*
ranges both give `[1,2,3]` — nothing is used up, because each spread asked the object for a new
iterator. But a *stored* cursor behaves differently: after two `next()` calls it has consumed `1` and
`2`, so spreading what remains gives `[3]`. And `it[Symbol.iterator]() === it` is `true`, which is the
requirement that lets `for..of` accept the iterator itself rather than only the object.
:::

:::solution Exercise 2
A generator's body, its return value, and the two-way channel.

```js run
// Exercise 2: what a generator function actually does.
const sep = (t) => console.log("\n-- " + t);

sep("the body does not start until the first next()");
function* lazy() {
  console.log("  started");
  yield 1;
  console.log("  resumed");
  yield 2;
  console.log("  finished");
}
const it = lazy();
console.log("created");
console.log("next()", JSON.stringify(it.next()));
console.log("next()", JSON.stringify(it.next()));
console.log("next()", JSON.stringify(it.next()));

sep("a return value ends the generator and is not yielded");
function* withReturn() {
  yield 1;
  return 99;
}
console.log("for..of         ", JSON.stringify([...withReturn()]));
const manual = withReturn();
manual.next();
console.log("manual next()   ", JSON.stringify(manual.next()));
console.log("and it stays done", JSON.stringify(manual.next()));

sep("an infinite generator is fine as long as the consumer stops");
function* naturals() {
  let n = 0;
  while (true) {
    yield n++;
  }
}
const taken = [];
for (const n of naturals()) {
  if (n >= 5) break;
  taken.push(n);
}
console.log("first five      ", JSON.stringify(taken));

sep("yield is an expression, so values travel in both directions");
function* accumulator() {
  let total = 0;
  while (true) {
    const add = yield total;
    if (add === undefined) {
      return total;
    }
    total += add;
  }
}
const acc = accumulator();
console.log("next()          ", JSON.stringify(acc.next()));
console.log("next(5)         ", JSON.stringify(acc.next(5)));
console.log("next(7)         ", JSON.stringify(acc.next(7)));
console.log("next()          ", JSON.stringify(acc.next()));

sep("and the first argument to next() is thrown away");
const acc2 = accumulator();
console.log("next(1000)      ", JSON.stringify(acc2.next(1000)), "(the 1000 is discarded)");
```

```text

-- the body does not start until the first next()
created
  started
next() {"value":1,"done":false}
  resumed
next() {"value":2,"done":false}
  finished
next() {"done":true}

-- a return value ends the generator and is not yielded
for..of          [1]
manual next()    {"value":99,"done":true}
and it stays done {"done":true}

-- an infinite generator is fine as long as the consumer stops
first five       [0,1,2,3,4]

-- yield is an expression, so values travel in both directions
next()           {"value":0,"done":false}
next(5)          {"value":5,"done":false}
next(7)          {"value":12,"done":false}
next()           {"value":12,"done":true}

-- and the first argument to next() is thrown away
next(1000)       {"value":0,"done":false} (the 1000 is discarded)
```

`created` prints with nothing else, so the body has not started. Then `started` appears before the first
`next()` result and `resumed` between the second and third — the body is running *between* the calls,
which is what "lazy" means in practice.

The second group separates `yield` from `return`. `withReturn` yields `1` and returns `99`, so
`for..of` sees only `[1]` while a manual `next()` reaches `{"value":99,"done":true}`. The value is
there; `for..of` is what discards it. And a fourth `next()` is `{"done":true}` — a finished generator
stays finished.

The third group is an infinite generator consumed by a `break`: `naturals()` runs forever and the loop
stops at `n >= 5`, giving `[0,1,2,3,4]`. The fourth and fifth groups are the two-way channel.
`acc.next()` yields `0`, `acc.next(5)` resumes with `5` and yields `5`, `acc.next(7)` yields `12`, and
`acc.next()` returns the total because no value arrived. The last line is the asymmetry: `next(1000)`
on a fresh generator still yields `0`, because the first call has no paused `yield` to receive it.
:::

:::solution Exercise 3
Delegation, and what the star does.

```js run
// Exercise 3: handing an iteration to something else with `yield*`.
const sep = (t) => console.log("\n-- " + t);

function* letters() {
  yield "a";
  yield "b";
}
function* digits() {
  yield 1;
  yield 2;
}

sep("yield* forwards every value from the inner iterable");
function* combined() {
  yield* letters();
  yield* digits();
}
console.log("combined()      ", JSON.stringify([...combined()]));

sep("without yield* the inner iterator is one value, not its contents");
function* naive() {
  yield letters();
  yield* digits();
}
console.log("naive()         ",
  JSON.stringify([...naive()].map((v) => (typeof v === "object" ? "<generator>" : v))));

sep("the inner return value becomes the value of the yield* expression");
function* withReturn() {
  yield 1;
  return "inner done";
}
function* outer() {
  const got = yield* withReturn();
  yield `inner said ${got}`;
}
console.log("outer()         ", JSON.stringify([...outer()]));

sep("yield* takes any iterable, including an array and a string");
function* mixed() {
  yield* [1, 2];
  yield* "ab";
  yield* new Set([3, 3]);
}
console.log("mixed()         ", JSON.stringify([...mixed()]));

sep("which makes recursion a one-line tree walk");
function* walk(node) {
  yield node.name;
  for (const child of node.children) {
    yield* walk(child);
  }
}
const tree = {
  name: "root",
  children: [
    { name: "x", children: [{ name: "x1", children: [] }] },
    { name: "y", children: [] },
  ],
};
console.log("depth first     ", JSON.stringify([...walk(tree)]));

sep("and the caller can still send values through the delegation");
function* echo() {
  const v = yield "ready";
  yield `got ${v}`;
}
function* front() {
  yield* echo();
  yield "done";
}
const it = front();
console.log("next()          ", JSON.stringify(it.next()));
console.log("next('ping')    ", JSON.stringify(it.next("ping")));
console.log("next()          ", JSON.stringify(it.next()));
```

```text

-- yield* forwards every value from the inner iterable
combined()       ["a","b",1,2]

-- without yield* the inner iterator is one value, not its contents
naive()          ["<generator>",1,2]

-- the inner return value becomes the value of the yield* expression
outer()          [1,"inner said inner done"]

-- yield* takes any iterable, including an array and a string
mixed()          [1,2,"a","b",3]

-- which makes recursion a one-line tree walk
depth first      ["root","x","x1","y"]

-- and the caller can still send values through the delegation
next()           {"value":"ready","done":false}
next('ping')     {"value":"got ping","done":false}
next()           {"value":"done","done":false}
```

`combined()` yields `["a","b",1,2]` from two delegated generators, in order. `naive()`, which uses
`yield` instead of `yield*` for the first one, gives `["<generator>",1,2]` — the label is applied by the
program's own `map`, which replaces any object with the string `<generator>`, so what it really
demonstrates is that a generator object was yielded as one value.

The third group is the return channel. `outer()` delegates to `withReturn()`, captures its return value
as `"inner done"`, and yields `inner said inner done` — so `outer()` is
`[1,"inner said inner done"]`. The star does not just forward values; it produces a value of its own
when the inner generator finishes.

The fourth and fifth groups are reach and recursion. `mixed()` delegates to an array, a string and a
`Set`, giving `[1,2,"a","b",3]` — note the `Set` contributed one element because the duplicate was
dropped. And `walk` recurses with `yield* walk(child)` to produce a flat depth-first order,
`["root","x","x1","y"]`.

The last group is the guarantee that delegation is transparent. `next("ping")` reaches the *inner*
generator's paused `yield` through the delegation, returning `got ping`, and only then does the outer
generator's own `done` follow.
:::

:::solution Exercise 4
Four ways to stop, one cleanup.

```js run
// Exercise 4: stopping a generator, and the cleanup that has to run.
const sep = (t) => console.log("\n-- " + t);

const events = [];

function* tracked(name) {
  events.push(`${name}: open`);
  try {
    yield 1;
    yield 2;
    yield 3;
  } finally {
    events.push(`${name}: close`);
  }
}

sep("return() ends the generator and runs the finally block");
const it = tracked("manual");
console.log("next()      ", JSON.stringify(it.next()));
console.log("return()    ", JSON.stringify(it.return("stopped")));
console.log("events      ", JSON.stringify(events));

sep("break inside for..of does the same without calling return()");
events.length = 0;
for (const v of tracked("break")) {
  events.push(`saw ${v}`);
  if (v === 1) break;
}
console.log("events      ", JSON.stringify(events));

sep("an exception from the caller also runs the finally");
events.length = 0;
const it2 = tracked("thrown");
it2.next();
try {
  it2.throw(new Error("from outside"));
} catch (err) {
  console.log("caught      ", `${err.constructor.name}: ${err.message}`);
}
console.log("events      ", JSON.stringify(events));

sep("a generator that catches it can carry on instead");
events.length = 0;
function* resilient() {
  try {
    yield 1;
    yield 2;
  } catch (err) {
    yield `caught ${err.message}`;
  } finally {
    events.push("resilient: close");
  }
}
const it3 = resilient();
it3.next();
console.log("throw()     ", JSON.stringify(it3.throw(new Error("boom"))));
console.log("next()      ", JSON.stringify(it3.next()));
console.log("events      ", JSON.stringify(events));

sep("and a throw in the loop body closes it on the way out");
events.length = 0;
try {
  for (const v of tracked("body")) {
    if (v === 1) throw new Error("body failed");
  }
} catch (err) {
  console.log("body error  ", err.message);
}
console.log("events      ", JSON.stringify(events));
```

```text

-- return() ends the generator and runs the finally block
next()       {"value":1,"done":false}
return()     {"value":"stopped","done":true}
events       ["manual: open","manual: close"]

-- break inside for..of does the same without calling return()
events       ["break: open","saw 1","break: close"]

-- an exception from the caller also runs the finally
caught       Error: from outside
events       ["thrown: open","thrown: close"]

-- a generator that catches it can carry on instead
throw()      {"value":"caught boom","done":false}
next()       {"done":true}
events       ["resilient: close"]

-- and a throw in the loop body closes it on the way out
body error   body failed
events       ["body: open","body: close"]
```

`return("stopped")` after a single `next()` gives `{"value":"stopped","done":true}` and the events are
`["manual: open","manual: close"]` — the `finally` ran without the body ever finishing.

The second group is the free case: a `break` inside `for..of` produces
`["break: open","saw 1","break: close"]` with no explicit `return()` anywhere. That is the argument for
`for..of` over a manual loop.

The third group injects an error with `throw()`, and the `finally` still runs —
`["thrown: open","thrown: close"]` — with the error surfacing in the caller's `catch` as
`Error: from outside`. The fourth group is the contrast that matters: a generator with its own `catch`
answers the injected error with `{"value":"caught boom","done":false}` and is still alive, so the next
`next()` is `{"done":true}` and the events show a single `resilient: close`. Whether an injected error
is fatal is a decision the generator's own body gets to make.

The last group is the ordinary case. An exception thrown in the *loop body* closes the generator on the
way out, leaving `["body: open","body: close"]`. Four different endings, and the cleanup ran in all
four.
:::

:::solution Exercise 5
The stored iterator, reproduced and fixed.

```js run
// Exercise 5: the iterator that was stored instead of created.
const sep = (t) => console.log("\n-- " + t);

class Broken {
  #items;
  #stream;

  constructor(items) {
    this.#items = items;
    this.#stream = this.#make();       // created once, at construction
  }

  *#make() {
    for (const n of this.#items) {
      yield n;
    }
  }

  sum() {
    let total = 0;
    for (const n of this.#stream) total += n;
    return total;
  }

  count() {
    let seen = 0;
    for (const _ of this.#stream) seen += 1;
    return seen;
  }
}

class Fixed {
  #items;

  constructor(items) {
    this.#items = items;
  }

  *#make() {
    for (const n of this.#items) {
      yield n;
    }
  }

  sum() {
    let total = 0;
    for (const n of this.#make()) total += n;
    return total;
  }

  count() {
    let seen = 0;
    for (const _ of this.#make()) seen += 1;
    return seen;
  }

  [Symbol.iterator]() {
    return this.#make();
  }
}

sep("a stored iterator is consumed by the first reader");
const broken = new Broken([1, 2, 3]);
console.log("sum()        ", broken.sum());
console.log("count()      ", broken.count());
console.log("sum() again  ", broken.sum(), "(0, and nothing threw)");

sep("creating one per call fixes it");
const fixed = new Fixed([1, 2, 3]);
console.log("sum()        ", fixed.sum());
console.log("count()      ", fixed.count());
console.log("sum() again  ", fixed.sum());

sep("and being iterable lets it compose with the rest of the language");
console.log("[...fixed]   ", JSON.stringify([...fixed]));
console.log("Math.max     ", Math.max(...fixed));

sep("the bug is invisible because both readers return plausible numbers");
console.log("a count of 0 and a sum of 0 look like empty input, not like a bug");
```

```text

-- a stored iterator is consumed by the first reader
sum()         6
count()       0
sum() again   0 (0, and nothing threw)

-- creating one per call fixes it
sum()         6
count()       3
sum() again   6

-- and being iterable lets it compose with the rest of the language
[...fixed]    [1,2,3]
Math.max      3

-- the bug is invisible because both readers return plausible numbers
a count of 0 and a sum of 0 look like empty input, not like a bug
```

`Broken` builds its stream in the constructor, so `sum()` returns `6`, `count()` returns `0`, and a
second `sum()` returns `0`. Nothing threw — the readers simply disagree with each other, and the order
in which they are called decides which one is right.

`Fixed` keeps only the items and calls `#make()` in each method, so `sum()`, `count()` and `sum()` again
return `6`, `3` and `6`. The stream was never a resource to be shared; it is a description of how to
walk the data, and re-creating it is free.

The third group is the bonus. Because `Fixed` also implements `Symbol.iterator`, it composes with the
rest of the language: `[...fixed]` is `[1,2,3]` and `Math.max(...fixed)` is `3`. Implementing the
protocol and fixing the bug are the same act.

The last group is the reason this bug survives review. A count of `0` and a sum of `0` are exactly what
an empty input produces, so the wrong answer looks like missing data. If a stream genuinely cannot be
restarted, the method name has to say so — a `take` that silently consumes is the same bug with a
friendlier surface.
:::
