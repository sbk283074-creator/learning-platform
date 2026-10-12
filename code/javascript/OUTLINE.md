# JavaScript & TypeScript Mastery — the chapter outline

> **67 chapters (ch00–66).** ✅ = written and machine-verified · ★ = to write.
>
> Held to the same standard as `code/java/OUTLINE.md`. Written chapters keep their numbers, so
> nothing already published moves.
>
> **One harness, two languages.** `tools/verify_examples.py` reads every `js`, `ts` and `sh` fence,
> and the fence's language picks the toolchain: a `js` block runs under Node alone, a `ts` block is
> type-checked by `tsc` and then run as the JavaScript it emits. That split is the book's subject
> rather than a convenience — a `js` block genuinely cannot fail a type check, and a harness that
> pretended otherwise would hide the one thing TypeScript adds. Every ★ chapter arrives with its own
> `tools/gen/<NN>/` generator. No output in a `text` fence is typed by hand.

## Part 0 · Start Here — 00 (1)

- ✅ 00 How to Use This Book — *two languages in one track and why, how to run every example, what
  "verified" means here and what it does not*

## Part I · Foundations — 01–10 (10)

- ✅ 01 Your First Program — *`node`, the REPL, a file, `console.log`, exit codes, `argv`*
- ★ 02 Values and Types — *the primitives, `typeof`, `null` vs `undefined`, and the one lie `typeof` tells*
- ★ 03 Numbers — *IEEE 754, why `0.1 + 0.2` is not `0.3`, safe integers, `BigInt`, `NaN`*
- ★ 04 Strings — *UTF-16 and code points, template literals, the method set, immutability*
- ★ 05 Truthiness, Equality and `==` — *the coercion table, `Object.is`, why `===` is the default*
- ★ 06 Control Flow — *`if`, `switch`, the loops, `for..of` against `for..in`*
- ★ 07 Functions — *declarations, expressions, arrow functions, default and rest parameters, `this`*
- ★ 08 Arrays — *the mutating/non-mutating split, `map`/`filter`/`reduce`, `sort` and its comparator*
- ★ 09 Objects — *literals, shorthand, spread, destructuring, computed keys*
- ★ 10 Classes and Prototypes — *the prototype chain, `class`, private fields, `static`*

## Part II · The Language in Depth — 11–19 (9)

- ★ 11 Scope, Hoisting and the Temporal Dead Zone
- ★ 12 Closures — *and the loop-variable bug they exist to explain*
- ★ 13 Iterators and Generators
- ★ 14 Modules — *ESM, `import`/`export`, and how resolution actually works*
- ★ 15 The Event Loop, Timers and Callbacks
- ★ 16 Promises
- ★ 17 `async`/`await` and Error Handling
- ★ 18 Regular Expressions
- ★ 19 Dates, `Intl` and Formatting

## Part III · Project 1 · Tasker — 20–24 (5)

- ★ 20 The Project — Tasker, a Command-Line Vault — *exit codes as a contract, a command layer, an
  append-only vault, the CLI driven for real*
- ★ 21 Reading and Parsing Input
- ★ 22 Persistence — Files, JSON and a Real Format
- ★ 23 A Command Layer and Argument Parsing
- ★ 24 Assembling Tasker

## Part IV · TypeScript — Types That Earn Their Keep — 25–33 (9)

> TypeScript is not a different language; it is a **checker** that runs before the one you already
> have. Every chapter here is written so the reader sees what the checker catches *and* what it
> cannot — the emitted JavaScript is the same either way, and that is the whole lesson.

- ★ 25 Why TypeScript Exists — *and the four things it cannot do*
- ★ 26 Annotating Values and Functions
- ★ 27 Object Types, Interfaces and Type Aliases
- ★ 28 Unions, Narrowing and Exhaustiveness
- ★ 29 Generics
- ★ 30 `unknown` against `any`, and the Assertions You Should Not Write
- ★ 31 Classes, Access Modifiers, and the Part of the Type Layer That Survives to Runtime
- ★ 32 `tsconfig` and the Compiler — *what `--strict` turns on, `noUncheckedIndexedAccess`,
  `--noEmitOnError` and why it is off by default*
- ★ 33 Migrating JavaScript to TypeScript

## Part V · Track A · Dispatch, a Node Web Service — 34–41 (8)

> The service is built on `node:http` and nothing else, so **the whole track is verifiable offline
> with zero third-party packages** — no Express, no bundler. That is the single biggest difference
> from a typical Node tutorial, and it is what makes this track gate-able.

- ★ 34 How the Web Works
- ★ 35 The Node HTTP Server
- ★ 36 Requests, Responses and Routing
- ★ 37 JSON — Parsing and Generating
- ★ 38 HTML Templates and Escaping
- ★ 39 Streams and Backpressure
- ★ 40 Configuration, Logging and Graceful Shutdown
- ★ 41 CAPSTONE A — Dispatch, the Complete Web Service

## Part VI · Track A · Storage, Sessions and Hardening — 42–45 (4)

- ★ 42 A File-Backed Store
- ★ 43 Sessions, Cookies and Authentication
- ★ 44 Testing the Service End to End
- ★ 45 Packaging and Deployment

## Part VII · Track B · Lumen, a Canvas Game — 46–52 (7)

- ★ 46 The Game Loop and the Canvas — *and how to verify a renderer with no browser*
- ★ 47 Sprites, Animation and Double Buffering
- ★ 48 Input and Timing
- ★ 49 Collision Detection and Response
- ★ 50 Vectors and Physics
- ★ 51 Scenes, Game State and the State Machine
- ★ 52 CAPSTONE B — Lumen, the Complete Canvas Game

## Part VIII · Inside the Runtime — How Node and the Engine Actually Work — 53–55 (3)

- ★ 53 The V8 Engine — *hidden classes, inline caches, and why object shape matters*
- ★ 54 The Heap, the Garbage Collector and Memory in Practice
- ★ 55 The Module Loader, `package.json` and Resolution

## Part IX · Architecture, Patterns and Design — 56–57 (2)

- ★ 56 Design Patterns That Earn Their Keep in JavaScript
- ★ 57 Architecture — Layers, Ports and the Shape of a Service

## Part X · Performance, Profiling and Scale — 58–59 (2)

- ★ 58 Profiling Node — *`--cpu-prof`, flame graphs, and the event loop as the real bottleneck*
- ★ 59 Throughput, Backpressure and Load Shedding

## Part XI · Algorithms, Complexity and Data Structures — 60–63 (4)

- ★ 60 Complexity as a Measurement, Not a Guess
- ★ 61 The Arrays and Objects You Already Use, Measured
- ★ 62 Sorting, Searching and Hashing in the Real World
- ★ 63 Graphs, Priority Queues and Pathfinding as Data Structures

## Part XII · Security and Hardening — 64–65 (2)

- ★ 64 Injection, Escaping, and the Limits That Measure the Wrong Thing
- ★ 65 Secrets, Dependencies and the Supply Chain

## Part XIII · Where Next — 66 (1)

- ★ 66 Where Next — What to Read Afterwards, and Three Briefs to Build

---

## Deliberate choices

1. **Two languages, one track, in that order.** JavaScript first, for ten chapters, before a single
   type annotation appears. A reader who meets TypeScript first learns to confuse the checker's
   opinion with the language's behaviour; a reader who meets JavaScript first sees exactly what the
   checker adds when it arrives in Part IV.

2. **No third-party packages, anywhere.** No Express, no bundler, no test framework, no game engine.
   The web service is `node:http`; the game is the Canvas API with a hand-written loop. This is the
   same position the Java track takes with `com.sun.net.httpserver`, and for the same reason: every
   line stays verifiable on the reader's machine and on this one. The real-world library is named in
   prose and what it saves you is stated.

3. **The toolchain is a dependency, not a shortcut.** `tsc` is installed outside the repository
   (`~/.workbuddy-ai/binaries/node/workspace`), alongside Node, so the compiler never becomes a
   tracked dependency of the book. `@types/node` is types-only and ships no runtime code; every
   program in the book runs on Node's own standard library.

4. **A renderer is verified without a browser.** Track B cannot open a window in a gate, so it does
   not try. The game's *logic* — the loop, collision, physics, the state machine — is plain modules
   that run under Node, and the drawing is checked against a recording stub context that captures
   the draw calls. Same position as the Java track's offscreen `BufferedImage` and pixel assertions.

5. **Timing never reaches a `text` fence.** The rule the Python and C++ tracks paid for: a duration,
   a rate, or a band derived from either cannot be reproduced, so a chapter about performance counts
   something instead — operations, comparisons, bytes, allocations. Prose may discuss time; a fence
   may not print it.
