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

<<BLOCK:iterable>>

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

<<BLOCK:generator>>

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

<<BLOCK:lazy>>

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

<<BLOCK:delegate>>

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

<<BLOCK:close>>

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

<<BLOCK:consumed_bug>>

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

<<BLOCK:consumed_fix>>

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

<<BLOCK:foreach_trap>>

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

<<BLOCK:nominal>>

`for..of` needs a method the checker can see, and a plain object has none:
`Main.ts(4,21): error TS2488: Type '{ a: number; b: number; }' must have a '[Symbol.iterator]()' method
that returns an iterator.` The message names the requirement exactly, which is more than the runtime
does — at runtime the same program throws `TypeError: obj is not iterable` at the loop, with no
indication of what would fix it.

The difference is that the checker knows the *protocol* as a type. `Symbol.iterator` is not a magic
property name to it; it is a member of the `Iterable<T>` interface, and an object either satisfies that
interface or does not.

<<BLOCK:typed>>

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

<<BLOCK:sol1>>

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

<<BLOCK:sol2>>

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

<<BLOCK:sol3>>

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

<<BLOCK:sol4>>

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

<<BLOCK:sol5>>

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
