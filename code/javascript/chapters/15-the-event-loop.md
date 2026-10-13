---
chapter: 15
part: 2
title: The Event Loop, Timers and Callbacks
summary: Learn the order one turn of the event loop actually runs in, why a chain of microtasks can starve a timer, what the error-first callback convention does and does not guarantee, how a function can accidentally deliver both synchronously and asynchronously, and why `async`/`await` adds no second concurrency model.
minutes: 65
tags: [event-loop, microtasks, timers, callbacks, async-await]
---

JavaScript runs one thing at a time. There is no second thread, and a callback never interrupts the
code that is running — it waits in a queue until the stack is empty. That is the whole model, and it
makes concurrency in JavaScript much easier to reason about than it looks. It also produces three
specific behaviours that surprise people: a microtask can delay a timer indefinitely, a function can
deliver its result either synchronously or asynchronously depending on which branch it took, and an
exception thrown after the stack has unwound has nobody left to catch it.

This chapter is about the order things run in. Every example is built so that the order is *fixed* —
no timings, no sleeps, no measurements — because the ordering is the fact worth learning and a
duration is not.

## One turn of the loop, in order

```js run
// One turn of the event loop, in order.  Nothing here is a measurement:
// every line is a fixed ordering, so the transcript is reproducible.
console.log("1 sync start");

setTimeout(() => console.log("6 timer (macrotask)"), 0);

queueMicrotask(() => console.log("4 microtask via queueMicrotask"));

Promise.resolve().then(() => console.log("5 microtask via promise"));

process.nextTick(() => console.log("3 nextTick"));

console.log("2 sync end");

// The output is a fixed 1-to-6 ordering: every line of synchronous code
// first, then the nextTick queue, then the microtask queue, then timers.
// Nothing above or below this comment is a measurement.
```

```text
1 sync start
2 sync end
3 nextTick
4 microtask via queueMicrotask
5 microtask via promise
6 timer (macrotask)
```

The output is a fixed sequence, and the labels are numbered so the sequence is the point. Every line of
synchronous code runs first — `1 sync start` and `2 sync end` — even though `setTimeout` appears between
them in the source. Registering a timer does not run anything; it hands a callback to the runtime.

Then `3 nextTick` runs, from `process.nextTick`. Then the microtask queue: `4 microtask via
queueMicrotask` and `5 microtask via promise`, in the order they were registered. Then, last,
`6 timer (macrotask)`.

So one turn is: the whole synchronous script, then the `nextTick` queue, then the microtask queue
drained completely, then one macrotask. The ordering is not a matter of luck or of how busy the machine
is. Nothing in this file is a measurement.

The distinction that matters is between the two queues. `nextTick` and microtasks both run before any
timer, but `nextTick` runs first and has its own queue. That is a Node-specific detail — in a browser
there is no `process.nextTick`, and the microtask queue is the only one. What is portable is the shape:
**all synchronous code, then all pending microtasks, then one timer.**

## The microtask queue drains completely

```js run
// The microtask queue is drained completely before the loop moves on,
// and microtasks queued by microtasks join the same queue.
console.log("sync start");

setTimeout(() => console.log("timer, which is last"), 0);

queueMicrotask(() => {
  console.log("microtask A");
  queueMicrotask(() => console.log("  A queued another microtask"));
  Promise.resolve().then(() => console.log("  A queued a promise"));
});

queueMicrotask(() => console.log("microtask B"));

console.log("sync end");
```

```text
sync start
sync end
microtask A
microtask B
  A queued another microtask
  A queued a promise
timer, which is last
```

This is the rule that makes the previous section more than a curiosity. `sync start` and `sync end`
print, then `microtask A`, then `microtask B`, then A's two children, then the timer.

Read the middle of that again. A was queued before B, so A runs first. A queues two more microtasks.
Then B runs — *before* A's children — because B was already in the queue and A's children were appended
behind it. Then A's children run, in the order A queued them. Only then does `timer, which is last`
fire.

Two rules are visible in that ordering. The queue is **FIFO**, so a microtask queued by a microtask goes
behind everything already waiting. And the queue is **drained to empty** before the loop moves on — the
timer does not get a turn until there is nothing left in the microtask queue.

That second rule is the source of the chapter's one serious failure mode.

## Starvation

```js run
// A chain of microtasks keeps the queue non-empty, so the timer has to
// wait for the chain to finish.  The chain is bounded here on purpose:
// an unbounded one would hang the process, which is the real lesson.
console.log("sync start");

let ticks = 0;

function spin() {
  ticks += 1;
  if (ticks < 5) {
    queueMicrotask(spin);
  }
}

setTimeout(() => console.log(`timer ran, after ${ticks} microtask ticks`), 0);

queueMicrotask(spin);

console.log("sync end, ticks so far:", ticks);
```

```text
sync start
sync end, ticks so far: 0
timer ran, after 5 microtask ticks
```

`spin` queues itself again until `ticks` reaches `5`. The output is `sync end, ticks so far: 0` — the
synchronous line runs before any microtask — and then, eventually,
`timer ran, after 5 microtask ticks`.

The timer was registered with a delay of `0`, and it still waited for the entire chain. That is the
drain-to-empty rule from the other side: a chain of microtasks keeps the queue non-empty, and the loop
cannot advance to timers while there is a microtask to run.

The chain is bounded at five **on purpose**, and the comment in the source says why: an unbounded one
would never let the process continue. A microtask that always queues another microtask is an infinite
loop that does not block the thread — it starves the event loop, so timers never fire, I/O callbacks
never run, and the process appears to hang while remaining responsive to nothing. It is worse than a
`while (true)` loop in one respect: a busy loop is visible in a profiler as one long frame, while
starvation looks like a program that is waiting.

The practical rule is that a recursive microtask needs a bound, and a retry loop belongs on a timer
rather than on a microtask.

## The error-first callback

```js run
// The error-first callback: one convention, and the reason it exists.
// Everything here is synchronous, so the transcript reads in order.
const sep = (t) => console.log("\n-- " + t);

const store = { ada: { id: 1, name: "Ada" } };

function findUser(name, cb) {
  if (typeof name !== "string") {
    cb(new TypeError("name must be a string"));
    return;
  }
  const user = store[name];
  if (!user) {
    cb(new Error(`no user named ${name}`));
    return;
  }
  cb(null, user);
}

sep("success passes null as the first argument");
findUser("ada", (err, user) => {
  if (err) {
    console.log("error path", err.message);
    return;
  }
  console.log("success    ", user.name);
});

sep("and failure passes the error, with no second argument");
findUser("bob", (err, user) => {
  console.log("err.message", err.message);
  console.log("user       ", String(user));
});
findUser(42, (err) => console.log("err.name   ", err.constructor.name));

sep("the convention is the whole protocol -- nothing enforces it");
function sloppy(name, cb) {
  cb(store[name]);            // no error slot at all
}
sloppy("nobody", (first) => console.log("first arg is", String(first), "(an error would be here)"));

sep("a synchronous callback is just a call, so its throw reaches the caller");
try {
  findUser("ada", () => {
    throw new Error("from inside the callback");
  });
} catch (err) {
  console.log("caught by the caller", err.message);
}

sep("and the callback runs before the next line, so nesting is the only order");
const order = [];
function step(label, next) {
  order.push(label);
  next();
}
step("first", () => step("second", () => step("third", () => {})));
console.log("order      ", JSON.stringify(order));

sep("the nesting is what becomes unreadable, not the callbacks themselves");
function readConfig(name, cb) {
  cb(null, { name, retries: 3 });
}
function connect(cfg, cb) {
  cb(null, `connected to ${cfg.name} with ${cfg.retries} retries`);
}
readConfig("db", (err, cfg) => {
  if (err) return;
  connect(cfg, (err2, message) => {
    if (err2) return;
    console.log("two levels deep:", message);
  });
});
console.log("(the nested callback above already ran, because these are synchronous)");
```

```text

-- success passes null as the first argument
success     Ada

-- and failure passes the error, with no second argument
err.message no user named bob
user        undefined
err.name    TypeError

-- the convention is the whole protocol -- nothing enforces it
first arg is undefined (an error would be here)

-- a synchronous callback is just a call, so its throw reaches the caller
caught by the caller from inside the callback

-- and the callback runs before the next line, so nesting is the only order
order       ["first","second","third"]

-- the nesting is what becomes unreadable, not the callbacks themselves
two levels deep: connected to db with 3 retries
(the nested callback above already ran, because these are synchronous)
```

Before promises, an asynchronous function reported failure through its callback, and the convention was
that the first argument is an error or `null`. The first group is the success path: `findUser("ada",
...)` calls back with `null` and the user, and the callback prints `success     Ada`.

The second group is the failure path, and it is worth reading the shape. `findUser("bob", ...)` calls
back with an `Error` and *no second argument*, so the callback prints
`err.message no user named bob` and `user        undefined`. A caller that forgets to check the first
argument gets `undefined` and a confusing crash somewhere else. And `findUser(42, ...)` passes a
`TypeError` — `err.name TypeError` — because the argument was the wrong type, which is a different kind
of failure from "not found".

The third group is the point about the convention itself. `sloppy` calls `cb(store[name])` with no error
slot at all, so the callback's first argument is `undefined` — indistinguishable from success. Nothing
enforces error-first; it is a protocol that every caller and every implementation has to agree to. That
is exactly the problem promises were designed to remove.

The fourth group is the most useful fact in the section. `findUser` here is **synchronous**, so the
callback runs on the caller's own stack, and a `throw` inside it propagates straight out to the
`try`/`catch` around the call: `caught by the caller from inside the callback`. That is not a property
of callbacks — it is a property of synchronous code.

The last two groups are the readability argument. `step("first", () => step("second", ...))` runs in
order, giving `order ["first","second","third"]`, and two nested `readConfig`/`connect` callbacks print
`two levels deep: connected to db with 3 retries` followed by the program's own note that the nested
callback already ran. The nesting is what becomes unreadable as the depth grows — not the callbacks
themselves, which are just functions.

## The exception with no caller

:::pitfall The throw that nobody can catch

```js bad
// An exception thrown from a timer callback has no caller to propagate
// to.  The surrounding try block is long gone by then, so the process
// dies instead.  This is why an async API must hand the error to the
// callback rather than throw it.
setTimeout(() => {
  throw new Error("from a timer, with nothing above it to catch it");
}, 0);

console.log("this line runs before the timer fires");
```

```text
this line runs before the timer fires
Error: from a timer, with nothing above it to catch it
```

`this line runs before the timer fires` prints — the synchronous code always runs first, as the first
section established. Then the timer callback throws, and the process dies with
`Error: from a timer, with nothing above it to catch it`.

The important word is *nothing*. By the time the timer fires, the stack that registered it has long
since unwound. A `try`/`catch` around the `setTimeout` call would not help, because the call has already
returned successfully — the callback is running in a later turn, on an empty stack, with no caller to
propagate to. There is no handler anywhere up the stack because there is no stack.

That is why an asynchronous API must hand its error to the callback or reject a promise rather than
throw it. The previous section's `findUser` could throw, precisely because it was synchronous. The same
function written with a `setTimeout` could not, and the `Error` would be lost.

The general rule: **a `try`/`catch` only covers the synchronous part of a function.** Anything that
runs after an `await`, or inside a timer, or in a callback the runtime invokes later, is outside the
`try` that surrounds the call. Chapter 16 will make this concrete for promises, where an unhandled
rejection is the same problem with a different name.
:::

## Releasing Zalgo

:::scenario The function that answered twice, two different ways

`getUser` serves a cache hit synchronously and a cache miss through a timer. The caller sets a flag on
the line after the call and records what the callback saw.

```js run
// A function that sometimes calls back synchronously and sometimes does
// not.  This is the bug known as releasing Zalgo, and it is a data race
// you can write by accident.
const sep = (t) => console.log("\n-- " + t);

const cache = new Map();

function getUser(id, cb) {
  if (cache.has(id)) {
    cb(null, cache.get(id));            // cache hit: synchronous
    return;
  }
  setTimeout(() => {                    // cache miss: asynchronous
    const user = { id, name: `user${id}` };
    cache.set(id, user);
    cb(null, user);
  }, 0);
}

// `ready` is set on the line after the call.  Whether the callback sees
// false or true is decided by which branch getUser took.
function call(id) {
  return new Promise((resolve) => {
    let ready = false;
    getUser(id, (err, user) => resolve({ user, ready }));
    ready = true;
    console.log("  after the call returned, ready =", ready);
  });
}

(async () => {
  sep("the first call misses the cache, so the callback runs later");
  const first = await call(1);
  console.log("  the callback saw ready =", first.ready);

  sep("the second call hits the cache, so the callback runs immediately");
  const second = await call(1);
  console.log("  the callback saw ready =", second.ready);

  sep("the same function, the same argument, two different orders");
  console.log("so any code after the call has to be correct both ways, and usually is not");
})();
```

```text

-- the first call misses the cache, so the callback runs later
  after the call returned, ready = true
  the callback saw ready = true

-- the second call hits the cache, so the callback runs immediately
  after the call returned, ready = true
  the callback saw ready = false

-- the same function, the same argument, two different orders
so any code after the call has to be correct both ways, and usually is not
```

The two runs disagree. On the first call — a miss — the callback saw `ready = true`. On the second call
— a hit — the callback saw `ready = false`. The same function, the same argument, two different orders.

The mechanism is entirely in the branches. A cache hit calls `cb(...)` directly, so the callback runs on
the caller's stack and *before* the `ready = true` line. A cache miss goes through `setTimeout`, so the
callback runs in a later turn, after that line. The caller wrote one line of code and got two different
worlds depending on whether the data happened to be cached.

This is a data race that requires no concurrency to produce, and it is known as *releasing Zalgo* — the
monster that eats your invariants. The caller's code is correct under one branch and incorrect under
the other, and which branch it gets is decided by a cache the caller cannot see. The label at the end
of the program states the consequence exactly: any code after the call has to be correct both ways, and
usually is not.

:::solution

The fix is not "always call back asynchronously" or "always call back synchronously" — it is **one
mechanism for every path.**

```js run
// The fix: one delivery mechanism for every path, so the caller can
// reason about the order without knowing which branch was taken.
const sep = (t) => console.log("\n-- " + t);

const cache = new Map();

// Every result is delivered through this, and only through this.
function defer(fn) {
  queueMicrotask(fn);
}

function getUser(id, cb) {
  const deliver = (err, user) => defer(() => cb(err, user));

  if (cache.has(id)) {
    deliver(null, cache.get(id));       // still deferred
    return;
  }
  setTimeout(() => {
    const user = { id, name: `user${id}` };
    cache.set(id, user);
    deliver(null, user);
  }, 0);
}

function call(id) {
  return new Promise((resolve) => {
    let ready = false;
    getUser(id, (err, user) => resolve({ user, ready }));
    ready = true;
    console.log("  after the call returned, ready =", ready);
  });
}

(async () => {
  sep("a cache miss, deferred");
  const first = await call(7);
  console.log("  the callback saw ready =", first.ready);

  sep("a cache hit, deferred the same way");
  const second = await call(7);
  console.log("  the callback saw ready =", second.ready);

  sep("both callbacks now see the same world");
  console.log("which mechanism you pick matters less than using only one of them");
})();
```

```text

-- a cache miss, deferred
  after the call returned, ready = true
  the callback saw ready = true

-- a cache hit, deferred the same way
  after the call returned, ready = true
  the callback saw ready = true

-- both callbacks now see the same world
which mechanism you pick matters less than using only one of them
```

`getUser` now funnels every result through `deliver`, which is `defer(() => cb(err, user))`, and `defer`
is `queueMicrotask`. A cache hit is deferred like everything else; a cache miss is deferred after its
timer fires.

Both callbacks now see `ready = true`. The inconsistency is gone, and it did not require the caller to
change a line — which is the point. The function's contract is now "the callback runs in a later turn,
always", and a caller can reason about the order without knowing which branch was taken.

Which mechanism you choose matters less than choosing one. `queueMicrotask`, `Promise.resolve().then`
and `setImmediate` all give a consistent answer; mixing them would reintroduce the problem in a subtler
form, because they are not the same queue. The last line of the program says it: which mechanism you
pick matters less than using only one of them.

The reason this is a real bug rather than a curiosity is that the synchronous branch is the *fast* path.
A cache hit, a memoised value, an already-resolved promise — these are exactly the cases where an
implementation is tempted to return immediately, and exactly the cases a test suite is least likely to
exercise, because a test usually warms the cache or does not.
:::

## `async` and `await` are the same thing

```js run
// async and await do not add a second concurrency model.  They are the
// promise chain, written so it reads top to bottom.  Everything here is
// awaited in order, so the transcript reads in the order it is written.
//
// A bare .js file is CommonJS, where top-level await is a syntax error,
// so the whole thing runs inside one async function.
const sep = (t) => console.log("\n-- " + t);

async function withAwait() {
  console.log("  f: before await");
  await null;                       // suspends, and resumes in a microtask
  console.log("  f: after await");
  return "f result";
}

function withThen() {
  console.log("  g: before then");
  return Promise.resolve(null)
    .then(() => console.log("  g: after then"))
    .then(() => "g result");
}

async function plain() {
  return 42;
}

async function failing() {
  throw new Error("rejected, not thrown");
}

async function guarded() {
  try {
    await failing();
  } catch (err) {
    return `recovered from ${err.message}`;
  }
}

process.on("unhandledRejection", (reason) => {
  console.log("  unhandledRejection:", reason.message);
});

(async () => {
  sep("await suspends the function, not the program");
  console.log("before calling f");
  const p = withAwait();
  console.log("after calling f, before awaiting");
  console.log("  resolved:", await p);

  sep("the same function written as a chain, for comparison");
  const q = withThen();
  console.log("after calling g");
  console.log("  resolved:", await q);

  sep("an async function always returns a promise, even for a plain value");
  console.log("plain() instanceof Promise", plain() instanceof Promise);
  console.log("  and it resolves to", await plain());

  sep("and a throw becomes a rejection, which is the whole error story");
  console.log("  caught:", await failing().catch((err) => err.message));

  sep("a try/catch around an await catches a rejection like any other error");
  console.log("  ", await guarded());

  sep("but a rejection nobody awaits has no caller to catch it");
  failing();                       // no await, no catch, no handler
  console.log("(the rejection above is reported after this line)");
})();
```

```text

-- await suspends the function, not the program
before calling f
  f: before await
after calling f, before awaiting
  f: after await
  resolved: f result

-- the same function written as a chain, for comparison
  g: before then
after calling g
  g: after then
  resolved: g result

-- an async function always returns a promise, even for a plain value
plain() instanceof Promise true
  and it resolves to 42

-- and a throw becomes a rejection, which is the whole error story
  caught: rejected, not thrown

-- a try/catch around an await catches a rejection like any other error
   recovered from rejected, not thrown

-- but a rejection nobody awaits has no caller to catch it
(the rejection above is reported after this line)
  unhandledRejection: rejected, not thrown
```

An `async` function is a function that returns a promise, and `await` is `.then` written so it reads top
to bottom. It adds no second concurrency model — the two blocks produce the same ordering.

The first group shows the suspension. `before calling f` prints, then calling `withAwait()` runs the body
up to its `await` and returns a pending promise — so `after calling f, before awaiting` prints *before*
`f: after await`. The `await` suspended the **function**, not the program; the caller kept going.

The second group is the same function as a chain. `withThen()` prints `g: before then` and returns a
promise; the caller's line prints; then `g: after then`. The interleaving is identical to the `await`
version, because it *is* the `await` version — `await` is sugar over exactly this.

The third group is the rule that makes `async` uniform: `plain()` returns `42` but
`plain() instanceof Promise` is `true`. An `async` function always returns a promise, even when the body
has no `await` and the value is a plain number, which is why `await plain()` gives `42`.

The fourth and fifth groups are the error story. `failing()` throws inside an `async` body, and the
caller sees a *rejection* rather than an exception: `caught: rejected, not thrown`. And a `try`/`catch`
around an `await` catches it like any other error —
`recovered from rejected, not thrown`. That is the big win over callbacks: a rejected promise can be
handled by the same `try`/`catch` you already write, because `await` turns a rejection back into a
throw *at the point of the await*, where a `try` can see it.

The last group is the limit of that win, and it is the pitfall from earlier in a new costume.
`failing()` is called with no `await` and no `catch`, so nothing handles the rejection. The program's
own note says the rejection is reported after the line, and then
`unhandledRejection: rejected, not thrown` arrives through the process handler. A rejection nobody
awaits has no caller — exactly like a throw inside a timer.

## What the checker knows about promises

```ts bad
// An async function always returns a promise, so the result needs an
// await before it is the value.  Forgetting one is a type error.
async function load(): Promise<number> {
  return 21;
}

const value: number = load();

console.log(value * 2);
```

```text
Main.ts(7,7): error TS2322: Type 'Promise<number>' is not assignable to type 'number'.
```

An `async` function returns a promise, so forgetting an `await` is a type error:
`Main.ts(7,7): error TS2322: Type 'Promise<number>' is not assignable to type 'number'.` The declaration
says `const value: number`, and `load()` produces a `Promise<number>`, and the checker refuses the
assignment.

This is the single most common async mistake, and it is invisible at runtime in the worst way: the
emitted JavaScript runs, `value` is a promise, and `value * 2` is `NaN` — which the program would print
if you ignored the error. A wrong number with no exception, from a missing keyword. The annotation is
what turns it into a diagnostic.

```ts run
// Typed async: the return type is a Promise, `Awaited<T>` names what an
// await produces, and the combinators keep the element types.
async function delay<T>(value: T): Promise<T> {
  await null;
  return value;
}

async function main(): Promise<void> {
  const n = await delay(21);
  console.log("awaited", n * 2);

  // Promise.all over a tuple keeps the tuple, so nothing widens to any.
  const [a, b, c] = await Promise.all([delay(1), delay("two"), delay(true)]);
  console.log("all", typeof a, typeof b, typeof c);

  // Awaited<T> is the type an await would give you, which is handy in a
  // signature that passes the promise through.
  type Resolved = Awaited<Promise<number>>;
  const r: Resolved = await delay(3);
  console.log("resolved", r);

  // allSettled never rejects, so each result is a union the checker makes
  // you narrow before you can read the value.
  const settled = await Promise.allSettled([
    delay(1),
    Promise.reject(new Error("nope")),
  ]);
  for (const s of settled) {
    if (s.status === "fulfilled") {
      console.log("fulfilled", s.value);
    } else {
      console.log("rejected", s.reason instanceof Error ? s.reason.message : s.reason);
    }
  }

  // An async function is a Promise<void>, and the checker enforces that a
  // non-void return has to be dealt with.
  const sideEffect: () => Promise<void> = async () => {
    console.log("side effect ran");
  };
  await sideEffect();
}

void main();
```

```text
awaited 42
all number string boolean
resolved 3
fulfilled 1
rejected nope
side effect ran
```

The passing version shows how the types follow the values. `delay<T>` returns `Promise<T>`, so
`await delay(21)` is a `number` and `awaited 42` is `21 * 2`. The second group is the one worth
remembering: `Promise.all([delay(1), delay("two"), delay(true)])` is destructured into three variables
whose types are `number`, `string` and `boolean` — `all number string boolean`. The tuple is preserved,
so nothing widens to `any` and each element keeps its own type.

The third group is the utility type that names the pattern. `Awaited<Promise<number>>` is `number`, so
`Resolved` can be used in a signature that passes a promise through and needs to say what comes out.
`resolved 3` is the value.

The fourth group is `allSettled`, which never rejects — so each result is a union the checker makes you
*narrow* before you can read the value. The `for` loop checks `s.status === "fulfilled"` before touching
`s.value`, which is why the output is `fulfilled 1` and `rejected nope`. With `Promise.all` the same
array would have rejected on the first failure and the second result would never be seen; `allSettled`
is the tool for "I want every outcome, including the failures".

The last group is the small discipline the checker enforces at the top level. `sideEffect` is typed
`() => Promise<void>`, so `await sideEffect()` is what runs it, and the program ends with
`void main();` — a promise that is deliberately discarded, with `void` saying so. An un-awaited
`main()` would still run, and the `void` is how the source records that the discard was intended rather
than forgotten.

## Key takeaways

- **All synchronous code runs before any queued callback.** Registering a timer or a microtask does not
  run anything.
- **One turn is: the whole script, then `nextTick`, then microtasks drained to empty, then one timer.**
- **The microtask queue is FIFO and drains completely**, so a microtask queued by a microtask goes
  behind everything already waiting.
- **A microtask chain starves the event loop.** Timers and I/O never get a turn while microtasks remain;
  a recursive microtask needs a bound.
- **The error-first convention is a convention.** `cb(err)` and `cb(null, value)` are agreed by
  everyone and enforced by nothing.
- **A `try`/`catch` covers only the synchronous part of a call.** A throw in a timer callback has no
  caller and no stack to propagate through.
- **A function must not deliver both synchronously and asynchronously.** Pick one mechanism for every
  path, or the caller's code is correct on one branch and wrong on the other.
- **`async`/`await` is the promise chain.** It adds no second concurrency model, and the ordering is
  identical to the equivalent `.then` chain.
- **An `async` function always returns a promise**, even when the body returns a plain value with no
  `await` in it.
- **A `throw` in an `async` body becomes a rejection**, and a `try`/`catch` around an `await` catches it
  at the point of the `await`.
- **An unhandled rejection has no caller.** A promise nobody awaits reports its failure to the process,
  not to your `try`.
- **A missing `await` is a type error and a silent wrong answer.** At runtime it is a promise where you
  expected a value; the annotation is what catches it.
- **`Promise.all` rejects on the first failure; `allSettled` never rejects.** Use `allSettled` when you
  need every outcome, and narrow the union before reading it.

## Practice

- [ ] Write a script with a `console.log`, a `setTimeout`, a `queueMicrotask` and a `Promise.then`, and
  predict the order before running it.
- [ ] Queue two microtasks, where the first queues two more. Predict the order of all four and explain
  why the second original microtask runs before the first one's children.
- [ ] Write a bounded chain of ten microtasks and a `setTimeout(0)`. Show that the timer waits, and
  explain what an unbounded chain would do.
- [ ] Write an error-first function with success and failure paths, and a caller that ignores the error
  argument. Explain what the caller sees.
- [ ] Write a function that reads a cache synchronously on a hit and asynchronously on a miss. Show that
  a flag set after the call is observed differently by the two paths, then fix it with one delivery
  mechanism.
- [ ] Write an `async` function and the same thing with `.then`. Show that the interleaving is the same,
  and that the `async` version is a promise even for a plain return value.
- [ ] Write a rejected promise that nobody awaits and register an `unhandledRejection` handler. Explain
  why no `try`/`catch` could have caught it.

## Solutions

:::solution Exercise 1
The order, with every label numbered.

```js run
// Exercise 1: the order one turn of the event loop runs things in.
// Every line here is a fixed ordering, not a measurement.
const log = (t) => console.log(t);

log("A sync 1");
setTimeout(() => log("F timer 1"), 0);
queueMicrotask(() => log("C queueMicrotask"));
Promise.resolve().then(() => log("D promise then"));
process.nextTick(() => log("B nextTick"));
log("A sync 2");

// Timers keep their registration order, and a microtask queued inside a
// timer runs before the next timer.
setTimeout(() => {
  log("G timer 2");
  Promise.resolve().then(() => log("H microtask inside a timer"));
}, 0);
```

```text
A sync 1
A sync 2
B nextTick
C queueMicrotask
D promise then
F timer 1
G timer 2
H microtask inside a timer
```

`A sync 1` and `A sync 2` print first, in source order, around a `setTimeout` that has not run. Then
`B nextTick`, then `C queueMicrotask`, then `D promise then`, then `F timer 1`, then `G timer 2`, then
`H microtask inside a timer`.

Three details are worth pulling out. The two microtasks run in *registration* order — `queueMicrotask`
was called before `Promise.resolve().then`, so C precedes D — which is the FIFO rule. The two timers run
in registration order as well, F before G. And `H` runs after G but before anything else, because a
microtask queued by a timer is drained at the checkpoint immediately following that timer, not at the
start of the next turn.

The gap in the labels is deliberate: there is no `E`. The letters record the order the program was
written in, and the numbers in chapter's `order.js` record the order things run in. The two orders
differ, which is the whole subject.
:::

:::solution Exercise 2
A bounded chain, and what the timer is waiting for.

```js run
// Exercise 2: a microtask chain keeps the loop busy, so a timer has to
// wait for it.  The chain is bounded here on purpose -- an unbounded one
// would never let the process continue.
let ticks = 0;
const LIMIT = 4;

setTimeout(() => console.log(`timer finally ran after ${ticks} ticks`), 0);

function spin() {
  ticks += 1;
  if (ticks < LIMIT) {
    queueMicrotask(spin);
  } else {
    console.log(`chain finished at ${ticks} ticks`);
  }
}

queueMicrotask(spin);

console.log("sync done, ticks =", ticks);
```

```text
sync done, ticks = 0
chain finished at 4 ticks
timer finally ran after 4 ticks
```

`sync done, ticks = 0` prints first — no microtask has run yet. Then the chain runs to completion,
printing `chain finished at 4 ticks`, and only then does the timer print
`timer finally ran after 4 ticks`.

The timer's delay was `0` and it still waited. It was not delayed by time; it was delayed by the
microtask queue being non-empty at every checkpoint. The loop drains microtasks to empty before it
advances, so as long as `spin` keeps queueing itself the timer has no turn.

The bound is the lesson. `LIMIT` is `4`, so the chain ends and the process exits. Without it, `spin`
would queue itself forever, the microtask queue would never empty, and the timer would never fire —
while the process stayed alive and appeared to be doing nothing. That is starvation, and it is why a
retry loop belongs on a timer rather than on a microtask.
:::

:::solution Exercise 3
The convention, its failure modes, and one thing it gets right.

```js run
// Exercise 3: the error-first convention, and what it does not do.
const db = { ada: 1, grace: 2 };

function lookup(name, cb) {
  if (typeof name !== "string") {
    return cb(new TypeError("name must be a string"));
  }
  if (!(name in db)) {
    return cb(new Error(`no such name: ${name}`));
  }
  return cb(null, db[name]);
}

const results = [];
lookup("ada", (err, id) => results.push(err ? `err ${err.message}` : `id ${id}`));
lookup("nobody", (err, id) => results.push(err ? `err ${err.message}` : `id ${id}`));
lookup(42, (err, id) => results.push(err ? `${err.constructor.name}: ${err.message}` : `id ${id}`));
console.log("results", JSON.stringify(results));

// The error slot is a convention.  Nothing stops a caller ignoring it.
lookup("nobody", (err) => {
  console.log("reading on anyway:", err.message);
});

// A throw from a synchronous callback reaches the caller, because the
// callback is just a call on the same stack.
try {
  lookup("ada", () => {
    throw new Error("boom in the callback");
  });
} catch (err) {
  console.log("caught by the caller:", err.message);
}

console.log("a synchronous API can be wrapped in try/catch; an asynchronous one cannot");
```

```text
results ["id 1","err no such name: nobody","TypeError: name must be a string"]
reading on anyway: no such name: nobody
caught by the caller: boom in the callback
a synchronous API can be wrapped in try/catch; an asynchronous one cannot
```

`results` collects all three paths in order: `["id 1","err no such name: nobody","TypeError: name must
be a string"]`. A found name gives an id, a missing name gives an `Error`, and a non-string gives a
`TypeError` — three different outcomes through one callback signature.

The second group is the convention's weakness. A caller that ignores the error slot prints
`reading on anyway: no such name: nobody`, which is a caller choosing to proceed past a failure. The
convention works only because everyone agrees to check the first argument; the runtime does nothing to
help.

The third group is the part that surprises people, and it is a property of *synchronous* callbacks
rather than of callbacks in general. `lookup("ada", () => { throw ... })` runs the callback on the
caller's stack, so the `try`/`catch` around the call catches it:
`caught by the caller: boom in the callback`. The last line states the asymmetry — a synchronous API
can be wrapped in `try`/`catch`, and an asynchronous one cannot, which is why the error has to travel
through the callback in the first place.
:::

:::solution Exercise 4
Two versions of one function, and the flag that tells them apart.

```js run
// Exercise 4: one function delivering synchronously and asynchronously,
// and the fix that makes both paths agree.
const cache = new Map();

function badGet(id, cb) {
  if (cache.has(id)) {
    return cb(null, `cached ${id}`);      // synchronous on a hit
  }
  setTimeout(() => {
    cache.set(id, `loaded ${id}`);
    cb(null, `loaded ${id}`);
  }, 0);
}

function goodGet(id, cb) {
  const deliver = (value) => queueMicrotask(() => cb(null, value));
  if (cache.has(id)) {
    return deliver(`cached ${id}`);       // deferred, like every other path
  }
  setTimeout(() => {
    cache.set(id, `loaded ${id}`);
    deliver(`loaded ${id}`);
  }, 0);
}

// `after` is set on the line following the call, so it records whether the
// callback had already run by then.
function probe(fn, id) {
  return new Promise((resolve) => {
    let after = false;
    fn(id, (err, value) => resolve({ value, after }));
    after = true;
  });
}

(async () => {
  console.log("-- the inconsistent version");
  console.log("  miss:", JSON.stringify(await probe(badGet, 1)));
  console.log("  hit :", JSON.stringify(await probe(badGet, 1)));

  console.log("-- the deferred version");
  console.log("  miss:", JSON.stringify(await probe(goodGet, 2)));
  console.log("  hit :", JSON.stringify(await probe(goodGet, 2)));

  console.log("the first pair disagrees with itself; the second pair does not");
})();
```

```text
-- the inconsistent version
  miss: {"value":"loaded 1","after":true}
  hit : {"value":"cached 1","after":false}
-- the deferred version
  miss: {"value":"loaded 2","after":true}
  hit : {"value":"cached 2","after":true}
the first pair disagrees with itself; the second pair does not
```

The inconsistent version prints `miss: {"value":"loaded 1","after":true}` and
`hit : {"value":"cached 1","after":false}`. The `after` field is the whole demonstration: on a miss the
callback ran after the caller's next line, and on a hit it ran before it. Same function, same argument,
two orders.

The deferred version prints `after: true` for both. `goodGet` funnels every result through
`queueMicrotask`, so a cache hit is delivered in a later turn exactly like a miss. The caller's
assumption — that the callback runs later — is now true unconditionally.

The last line is the summary: the first pair disagrees with itself, and the second pair does not. Note
that the fix costs one extra turn of the event loop on the hit path, and buys a contract that does not
depend on which branch was taken. That is the trade, and it is almost always worth making.
:::

:::solution Exercise 5
Sequential against concurrent, and three ways to handle a rejection.

```js run
// Exercise 5: await, sequential against concurrent, and the error story.
const sep = (t) => console.log("\n-- " + t);

// A "task" that resolves after one microtask, so the ordering is fixed
// and the transcript contains no timing values.
const task = (name) =>
  Promise.resolve().then(() => {
    console.log(`  ran ${name}`);
    return name;
  });

async function sequential() {
  const a = await task("a");
  const b = await task("b");
  return `${a}${b}`;
}

async function concurrent() {
  const [a, b] = await Promise.all([task("a"), task("b")]);
  return `${a}${b}`;
}

async function boom() {
  throw new Error("nope");
}

(async () => {
  sep("sequential: the second task starts only after the first resolves");
  console.log("  result", await sequential());

  sep("concurrent: both are started, then awaited together");
  console.log("  result", await concurrent());

  sep("an async function returns a promise, and a throw becomes a rejection");
  const p = boom();
  console.log("  returns a promise", p instanceof Promise);
  console.log("  caught:", await p.catch((err) => err.message));

  sep("and try/catch around await catches it like any other error");
  try {
    await boom();
  } catch (err) {
    console.log("  recovered from", err.message);
  }

  sep("Promise.all rejects on the first failure; allSettled never rejects");
  const settled = await Promise.allSettled([task("c"), boom()]);
  console.log("  statuses", JSON.stringify(settled.map((s) => s.status)));
})();
```

```text

-- sequential: the second task starts only after the first resolves
  ran a
  ran b
  result ab

-- concurrent: both are started, then awaited together
  ran a
  ran b
  result ab

-- an async function returns a promise, and a throw becomes a rejection
  returns a promise true
  caught: nope

-- and try/catch around await catches it like any other error
  recovered from nope

-- Promise.all rejects on the first failure; allSettled never rejects
  ran c
  statuses ["fulfilled","rejected"]
```

The sequential group prints `ran a`, `ran b`, `result ab` — `await` one task, then the next, so the
second does not start until the first has resolved. The concurrent group prints the same two `ran` lines
and the same result, but both tasks were started before either was awaited, so they overlap. The result
is identical; the amount of waiting is not.

The third group is the promise rule. `boom()` returns a promise — `returns a promise true` — and its
throw arrives as a rejection, caught here by `.catch`. Note the shape of the code: the promise is
created once and its rejection is handled, because calling `boom()` a second time just to test
`instanceof` would leave a rejection with no handler, which is the program's own version of the next
group's problem.

The fourth group is the idiom that replaces `.catch`. `try { await boom() } catch` recovers, printing
`recovered from nope`, because `await` turns the rejection back into a throw at the point of the
`await`.

The last group is `allSettled`. `task("c")` runs, the rejection is captured rather than propagated, and
`statuses` is `["fulfilled","rejected"]` — both outcomes, in order. `Promise.all` on the same array
would have rejected and the successful result would have been discarded, which is why the choice between
them is a question about what you need rather than about which is better.
:::
