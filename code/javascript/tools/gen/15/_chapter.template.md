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

<<BLOCK:order>>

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

<<BLOCK:micro>>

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

<<BLOCK:starve>>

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

<<BLOCK:callback>>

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

<<BLOCK:async_throw>>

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

<<BLOCK:zalgo_bug>>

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

<<BLOCK:zalgo_fix>>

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

<<BLOCK:await>>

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

<<BLOCK:nominal>>

An `async` function returns a promise, so forgetting an `await` is a type error:
`Main.ts(7,7): error TS2322: Type 'Promise<number>' is not assignable to type 'number'.` The declaration
says `const value: number`, and `load()` produces a `Promise<number>`, and the checker refuses the
assignment.

This is the single most common async mistake, and it is invisible at runtime in the worst way: the
emitted JavaScript runs, `value` is a promise, and `value * 2` is `NaN` — which the program would print
if you ignored the error. A wrong number with no exception, from a missing keyword. The annotation is
what turns it into a diagnostic.

<<BLOCK:typed>>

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

<<BLOCK:sol1>>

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

<<BLOCK:sol2>>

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

<<BLOCK:sol3>>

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

<<BLOCK:sol4>>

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

<<BLOCK:sol5>>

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
