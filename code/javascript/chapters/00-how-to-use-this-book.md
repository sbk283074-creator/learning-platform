---
chapter: 0
part: 0
title: How to Use This Book
summary: What this track teaches, why it teaches two languages instead of one, how to run every example, and what the word "verified" means on every page that follows.
minutes: 30
tags: [orientation, node, typescript, toolchain]
---

Most programming books ask you to trust them. This one asks you to check them, and then hands you
the means to do it: every piece of code in the chapters ahead was compiled and run before it was
printed, and the output you see under each example is the output the program actually produced, not
a transcription of what the author remembered it producing. That distinction sounds pedantic until
you have lost an afternoon to a tutorial whose example does not compile — and then it stops sounding
pedantic very quickly. The purpose of this opening chapter is to explain what you are about to learn,
how to run it yourself, and precisely how far the guarantee goes.

## What you need

Two things, both free, both already on most machines:

- **Node.js 22 or newer.** Node is the JavaScript runtime: it is the program that reads your code and
  executes it. Before Node existed, JavaScript ran only inside a web browser, which made it useless
  for the command-line tools and servers you will build here.
- **The TypeScript compiler**, which arrives as a single package called `typescript`. You will install
  it in the next chapter.

That is the entire list. There is no framework to install, no build system to configure, no package
registry to reach across the network for. This is a deliberate choice and it shapes the whole book:
every web service you write in Part V runs on the HTTP server built into Node, and every game in
Part VII draws to the Canvas API that the browser has shipped for a decade. When a chapter mentions
Express or Vite or Phaser — and some will, because you will meet them at work — it is telling you what
a real project adds on top, not asking you to install it.

:::note Why no frameworks
A framework is a large amount of code you did not write and cannot see. That is often a good trade:
Express saves you a week of routing code. But a book cannot verify what it does not contain, and a
reader cannot learn from a library whose internals are opaque. Everything here is built from the
runtime upward, so every line is something you could have written yourself — and, more importantly,
something the harness can check.
:::

## Two languages, one track

The title says JavaScript *and* TypeScript, and that is not marketing. They are genuinely two
different things, and the relationship between them is the single most useful fact in this book.

Here is a complete JavaScript program. It builds an array of three strings and prints them two ways:

```js run
const tasks = ["write", "check", "ship"];

console.log("JavaScript says:", tasks.length, "tasks");
console.log(tasks.join(" -> "));
```

```text
JavaScript says: 3 tasks
write -> check -> ship
```

Here is the same idea in TypeScript. Read it before you read the explanation; the difference is
smaller than you might expect:

```ts run
type Task = { title: string; done: boolean };

const tasks: Task[] = [
  { title: "write", done: true },
  { title: "check", done: false },
  { title: "ship", done: false },
];

const done = tasks.filter((t) => t.done).length;
console.log("TypeScript says:", done, "of", tasks.length, "done");
```

```text
TypeScript says: 1 of 3 done
```

Both programs print one or two lines and exit. The second one is longer, and the extra length is
entirely made of things that vanish.

That `type Task = ...` line is not a value. It is not stored anywhere, it is not sent anywhere, and at
runtime it does not exist. Neither does `: Task[]`, nor the `: string` and `: boolean` inside the
object literals. The TypeScript compiler reads all of them, checks that the program is consistent
with them, and then **deletes them**. What actually runs is JavaScript, and it is close to
byte-for-byte the first program with the annotations stripped out.

So why write them? Because of what the checker does with them before deleting them.

## What "verified" means here

Consider a small mistake. Someone writes a task object and then reads a property that was never
defined on it — `owner` instead of `title`, say. In JavaScript this is not an error. The property
simply does not exist, the expression evaluates to `undefined`, and the program prints `undefined` and
carries on. You discover the problem later, in production, from a user.

TypeScript refuses to compile it:

```ts bad
type Task = { title: string; done: boolean };

const task: Task = { title: "write", done: true };

console.log(task.owner);
```

```text
error TS2339: Property 'owner' does not exist on type 'Task'.
```

That message is quoted from a real run of the compiler, produced by the program directly above it. It
is not a paraphrase and it is not typed from memory — the harness that builds this book compiles every
TypeScript example and compares the diagnostic it gets against the one printed here. If they differ by
a character, the chapter fails its build.

That is what "verified" means on these pages:

- Every `js run` block is executed by Node, and its printed output is compared to the transcript
  underneath it, exactly.
- Every `ts run` block is compiled by `tsc` first — a type error is a failure even though the compiler
  would happily emit JavaScript anyway — and then executed.
- Every `bad` block is required to *fail*, in the way the surrounding prose claims it fails.

Nothing in a `text` fence was typed by a human. The transcripts are captured from the programs.

:::warning What the guarantee does not cover
A verified example is one that compiles and produces the output shown. That is all. It is not a claim
that the code is good style, that it is fast, or that it is the approach you should take at work — the
prose around it argues those points, and you are free to disagree. And code inside a `:::solution`
callout is not run unless it carries a directive of its own; where a solution's result matters, the
chapter states the observed values so you can check them yourself.
:::

## Running the examples yourself

Every block you can run is a complete program. Copy it into a file and run it — you never have to
reconstruct the missing parts.

For a JavaScript block, save it as `main.js` and run:

```sh
node main.js
```

For a TypeScript block, save it as `main.ts` and run:

```sh
tsc main.ts && node main.js
```

The first command type-checks and emits `main.js`; the second runs it. If `tsc` prints anything at
all, the program has a type error and you should read it before running — though note that it will
still have produced a `main.js`, because refusing to emit is off by default. Chapter 32 explains why
that default is what it is, and how to change it.

:::tip The REPL is the fastest way to answer a question
Run `node` with no arguments and you get a prompt where you can type JavaScript and see the result
immediately. It is the right tool for "what does this expression actually evaluate to?" — which is a
question you will ask constantly, because JavaScript's answers are frequently surprising. Every claim
in this book that surprised me was checked this way first.
:::

## How a chapter is built

Every chapter from here follows the same shape, so you always know where to look:

- Prose and worked examples, in the order you need them.
- A **scenario** — a realistic situation at work, with a solution you can read after trying it.
- A **pitfall** — a mistake people actually make, named plainly.
- **Key takeaways**, as short checkable statements rather than encouragement.
- **Practice** exercises, easiest first, solvable with what you have been taught so far.
- **Solutions**, with reasoning, not just code.

The exercises are not optional decoration. Reading code and writing code are different skills, and the
second one is the one you are here for.

## Key takeaways

- This track teaches **two languages in one order**: JavaScript for ten chapters, then TypeScript on
  top of it. You cannot understand what the type checker adds until you have seen the language without
  it.
- **Node is the runtime.** It is what turns a `.js` file into a running program outside a browser.
- **TypeScript is a checker, not a runtime.** Its annotations are deleted before your code runs. Every
  TypeScript program is a JavaScript program that was inspected first.
- The compiler catches **whole classes of mistake before the program starts** — a misspelled property,
  a wrong argument type, a value that might be missing — and is entirely silent about everything else.
- **Every example in this book is executed before it is printed**, and the transcript under each block
  is captured from that run rather than typed.
- **No third-party packages are used anywhere.** Everything runs on Node's own standard library, which
  is why every example is reproducible on your machine.
- A `bad` block is a promise that the code fails in the stated way — and the build fails if it does
  not, so a "don't do this" example is never accidentally a working example.
