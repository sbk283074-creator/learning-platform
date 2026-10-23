# Author style guide — READ BEFORE WRITING ANY CHAPTER

You are writing chapters of **JavaScript & TypeScript Mastery**, a self-contained teaching book that
takes someone who has never run a line of JavaScript to building (a) a real command-line product,
(b) a real web service and (c) a complete game — all three with nothing but Node and the TypeScript
compiler.

Voice: a sharp, patient senior engineer sitting next to the learner. Direct. No filler, no
"Great question!", no emoji, no marketing language. Explain *why*, then show *how*.

This book is the **fourth track** of the CODE platform. `code/java/` is the reference for a compiled
language with a machine-checked fence contract; `code/python/` is the reference for structure, tone
and length. Read both `STYLE.md` files and one chapter of each before starting.

## The one rule that matters most

**Every piece of code you teach must be checked before it goes in.** A JavaScript book that teaches a
snippet which does not run is worse than no book: the learner blames themselves, then loses an hour,
then trusts nothing else in the chapter. Wrong code in a textbook is a bug with a human cost.

That rule is enforced mechanically, not by good intentions — see **The fence contract** below. You do
not get to decide that an example "obviously works".

## File format

Each chapter is one Markdown file in `chapters/`, named `NN-slug.md`.

Front matter (required, exact keys):

```
---
chapter: 1
part: 1
title: Your First Program
summary: One or two sentences saying what the reader will be able to DO after this chapter.
minutes: 45
tags: [node, console, argv, exit-codes]
---
```

Part numbers (`parts.json` is the source of truth; the layer audit in `_build/check-standard.py`
matches on the part *title*):

```
0  = Start Here                                              1  = I · Foundations
2  = II · The Language in Depth                              3  = III · Project 1 · Tasker
4  = IV · TypeScript — Types That Earn Their Keep             5  = V · Track A · Dispatch
6  = VI · Track A · Storage, Sessions and Hardening          7  = VII · Track B · Lumen
8  = VIII · Inside the Runtime                               9  = IX · Architecture, Patterns and Design
10 = X · Performance, Profiling and Scale                    11 = XI · Algorithms, Complexity and Data
12 = XII · Security and Hardening                            13 = XIII · Where Next
```

Two structural traps live in those titles, and both are cheap to avoid once you know:

- **A part title decides a chapter's role.** `_build/check-standard.py` grades a chapter as an
  *appendix* when its **part title** matches `appendices|where next`, and as *orientation* when it
  matches `start here`. Appendices are exempt from Practice, scenario and pitfall. So a teaching part
  must not be titled "Where Next", and Part 0 is the only place a chapter escapes the lesson
  template.
- **The layer audit matches part titles, not chapter content.** `internals` needs ≥ 3 chapters in a
  part whose title contains *internals / actually works / under the hood / runtime*; `cost` needs ≥ 4
  under *algorithms / complexity / data structures*; `security` ≥ 2 under *security / hardening*;
  `architecture` ≥ 2 under *architecture / patterns / design*; `performance` ≥ 2 under *performance /
  scale / profiling*. Parts VIII–XII exist to satisfy those five bars, so their titles are not
  decoration — renaming Part X would fail the track.

## The fence contract

The fence info string carries a **language** and, optionally, a **directive**. The directive is what
makes the example verifiable. `code/javascript/tools/verify_examples.py` reads them.

Two languages are taught here, and the language picks the toolchain:

| Language | Toolchain | Why |
|---|---|---|
| `js` | Node alone | A `.js` file has no types to check. There is nothing else to run. |
| `ts` | `tsc`, then Node on what it emitted | The checker is the point; the emitted JavaScript is what runs. |

| Fence | Meaning | What the harness does |
|---|---|---|
| ` ```js run ` | A complete JavaScript program. | Writes it to `Main.js`, runs `node Main.js`, and compares stdout against the `text` fence that immediately follows. **stderr must be empty.** |
| ` ```ts run ` | A complete TypeScript program. | Writes it to `Main.ts`, compiles with the strict flag set, runs `node out/Main.js`, compares stdout. A type error is a failure even though `tsc` still emits. |
| ` ```js compile ` | Must parse, must not run. | `node --check Main.js`. Exit 0 and no output. |
| ` ```ts compile ` | Must type-check, must not run. | `tsc --noEmit`. |
| ` ```js bad ` | Intentionally broken JavaScript. | Requires a **non-zero exit** from `node`. The `text` fence is verified: each quoted line must appear in the real stderr. |
| ` ```ts bad ` | Code `tsc` must reject. | Requires a **non-zero exit** from `tsc`. The `text` fence is verified against `tsc`'s diagnostic. If it compiles, the harness fails — the "don't do this" example was not actually wrong. |
| ` ```sh run ` | A shell script. | Runs with `sh` in an empty temp directory with `node` and `tsc` on `PATH`, and compares stdout. Use it when the evidence is a *command*. |
| ` ```sh run-project ` | A shell script that needs the chapter's project. | Same, but the directory is first seeded with the files of the most recent `run-files` listing in the same chapter, and that listing is compiled into `out/`. |
| ` ```js ` / ` ```ts ` / ` ```text ` | A fragment. | Not compiled. **Use sparingly** — see below. |

Any directive may take a `-files` suffix: `run-files`, `compile-files`, `bad-files`. A `-files` block
is a **multi-file listing**, each file introduced by a `// ===== Name.ts =====` banner, and its entry
file **must be named `Main.ts`** (`Main.js` for JavaScript) or the harness fails with that message.

### A `text` fence belongs to the block directly above it

The parser attaches an expected output only when the `text` fence is the **next fence in the file**.
Blank lines are skipped; prose and other fences are not. So this is verified:

````
```js run
console.log("hello");
```

```text
hello
```
````

and this is **not**:

````
```js run
console.log("hello");
```

A paragraph explaining what you just saw.

```text
hello
```
````

In the second form the block reports that it produced output with no fence to compare against, and
the transcript is unverified prose — while in the rendered book it looks exactly like a verified one.
Write the output immediately under its block; put the discussion after it.

### Multi-file listings

A chapter about modules cannot be verified by a single-file block. The convention is a **banner**
before each file, which is also a valid JavaScript comment so the listing is still exactly the code a
reader would type:

    ```ts run-files
    // ===== lib.ts =====
    export function double(n: number): number { return n * 2; }

    // ===== Main.ts =====
    import { double } from "./lib";
    console.log(double(21));
    ```

Rules for writing one:

- **Banners are listing separators, not file contents.** Say so in prose the first time a listing
  appears, because a `// ===== Makefile =====` line would be nonsense if pasted into one.
- Every file must be named, and **the entry file must be `Main.ts`**. The harness does not guess which
  file to run.
- **Relative imports need the real extension convention.** With `--module commonjs`, `./lib` resolves
  to `lib.js` in the emitted output, so write `import { double } from "./lib"` — not `"./lib.ts"`.
- All files are compiled in one `tsc` invocation, so a missing export is a **compile** error.

### Shell blocks

A quoted terminal transcript is a claim about what a command printed, and hand-copied transcripts are
wrong in exactly the way hand-copied anything is wrong. `sh run` exists so transcripts are checked
like everything else.

Rules for writing one:

- **The script must be self-contained and stop what it starts.** A block that leaves a server
  listening will fail the *next* run for a reason unrelated to the code. Start background processes
  with `trap 'kill $pid' EXIT`, redirect their output to a file, and `wait` for them.
- **Do not print anything that is not stable.** A temp path, a PID, a duration, a `Date`, a port
  number assigned by the OS, or `Math.random()` without a seed all change between runs. Print
  something derived and stable instead.
- **Remember what the harness compares**: stdout only. stderr is invisible, so a transcript that
  shows a diagnostic must fold the streams (`2>&1`) inside the script.
- **`sh run-project` seeds from the most recent `run-files` listing in the same chapter**, so the
  block must come after the listing it uses.

### Fragments and solutions are not verified, so you must verify them

A bare ` ```ts ` fence is never compiled, and neither is anything inside a `:::solution` callout
unless it carries a directive. That is the largest unverified surface in a chapter, and the
`N/N blocks` line says nothing about it — a chapter can report every block green while a solution
teaches code that does not build.

Two habits, both cheap:

- **Apply every solution to a copy of the module and compile it.** Extract the code, patch it in with
  a script, build with the same flags, run it.
- **State the measurement next to the fragment.** If a solution's result was observed, put the
  observed values in the prose or a table. A fragment with no evidence is a claim.

## What the toolchain can and cannot prove

Measured on **Node 22.22.2** and **TypeScript 7.0.2**, with **`@types/node` 22.20.5**, all installed
under `~/.workbuddy-ai/binaries/node/` — outside the repository, alongside Node, so the toolchain
never becomes a tracked dependency. The harness **probes** for both and reports `SKIPPED` (never
"passed") when it cannot run something. Do not assume these hold elsewhere.

| Capability | Status | Consequence for writing |
|---|---|---|
| `node` | **present**, 22.22.2 | Everything runs on Node's own standard library. No package is ever installed for a chapter. |
| `node file.ts` | **runs, but does not type-check** | Node 22 strips types and executes. `const n: number = "hello"` runs happily and prints `hello`. This is why the harness always compiles with `tsc` first: Node alone would certify broken code. |
| `enum`, `namespace`, parameter properties under `node file.ts` | **rejected** — `ERR_UNSUPPORTED_TYPESCRIPT_SYNTAX` | Strip-only mode accepts *erasable* syntax only. The harness sidesteps this by running the JavaScript `tsc` emits, so `enum` is available — but say in prose that Node's built-in stripping is narrower than TypeScript. |
| `tsc` | **present**, 7.0.2 | The strict flag set below is the default for every `ts` block. |
| `tsc` diagnostic stream | **stdout**, not stderr | A `bad` block's transcript is matched against `tsc`'s stdout. The Java track's rule is the opposite, and copying it here would make every `bad` block pass vacuously. |
| `tsc` exit codes | **0** clean · **1** type error under `--noEmit` · **2** type error while emitting | The harness treats *any* non-zero as "rejected" rather than testing for a specific code, because the code depends on the flags. |
| `tsc` on a type error | **still emits the `.js`** | `--noEmitOnError` is off by default. A build can type-check red and ship working JavaScript — that is a chapter topic in Part IV, not a bug. |
| `--moduleResolution node` | **removed in TS 7** — `error TS5108` | Do not pass it. `--module commonjs` alone resolves relative imports. |
| `@types/node` | **required**, 22.20.5 | A temp directory cannot see the workspace's `@types`, so the harness passes `--typeRoots` and `--types node` explicitly. An older `@types/node` (10.x) fails with `error TS2591: Cannot find name 'node:fs'`. |
| `--noUnusedLocals` | fires in **functions** and in **modules** | It does **not** fire for a top-level `const` in a *script* (a file with no `import`/`export`), because such declarations are globals. Worth teaching; do not build a `bad` block on the script case. |
| `--noUncheckedIndexedAccess` | on | `arr[0]` and `record["k"]` are `T \| undefined`, so a chapter that indexes must narrow or assert. This is the flag that catches the most common real JavaScript bug, and the book's position is that it stays on. |
| `node --check` | parses, never runs | `js compile` blocks. Exit 1 and a stderr message on a syntax error. |
| Node runtime error | **exit 1**, message on **stderr**, with an **absolute path** | The harness strips the location prefix before matching a transcript, so a quoted `TypeError: Cannot read properties of null (reading 'name')` stays portable. |
| `console.log` of an object | `util.inspect`, depth-limited | Stable for plain data. Never print a class instance without a `toString`, and never print a `Promise`, a `Symbol`, or a function — the last two are stable but the first is not. |
| `JSON.stringify` | key order = insertion order | Deterministic for string keys, **except** integer-like keys, which sort first. A block that relies on key order should say so or sort. |
| `Date`, `Math.random`, `performance.now`, `process.hrtime` | **unstable** | Never in a `text` fence. This is the rule the Python and C++ tracks paid for twice. |
| Ports, PIDs, temp paths, `os.hostname()` | **unstable** | Bind port `0` and print the number only if the script derives it; otherwise avoid. |
| Third-party packages | **none installed, and none used** | No Express, no bundler, no test framework. Name them in prose and say what they save you. |

The strict flag set, which every `ts` block is compiled with:

```
--strict --noUncheckedIndexedAccess --noUnusedLocals --noUnusedParameters
--target es2022 --module commonjs --typeRoots <workspace>/node_modules/@types --types node
```

Each flag is there because it catches a real defect. `--strict` is the headline — null safety, no
implicit `any`, no unchecked `this`. `--noUncheckedIndexedAccess` closes the largest remaining hole.
The two unused-checks keep dead code out of a teaching example. If a flag turns out to fire on
content that is actually fine, fix the *flag list* and say so — a standard that flags conforming work
trains people to ignore it.

### The diagnostics this book quotes

Every one measured, so a `bad` block's transcript is a real line rather than a plausible one:

| Trigger | Diagnostic |
|---|---|
| assigning the wrong type | `error TS2322: Type 'string' is not assignable to type 'number'.` |
| calling with the wrong argument | `error TS2345: Argument of type 'number' is not assignable to parameter of type 'string'.` |
| reading a property that is not there | `error TS2339: Property 'age' does not exist on type '{ name: string; }'.` |
| using a possibly-`undefined` value | `error TS18048: 'v' is possibly 'undefined'.` |
| an unannotated parameter under `--strict` | `error TS7006: Parameter 'x' implicitly has an 'any' type.` |
| a function that can fall off its end | `error TS2366: Function lacks ending return statement and return type does not include 'undefined'.` |
| writing a `readonly` property | `error TS2540: Cannot assign to 'x' because it is a read-only property.` |
| indexing under `--noUncheckedIndexedAccess` | `error TS2532: Object is possibly 'undefined'.` |
| an unused local or parameter | `error TS6133: 'neverUsed' is declared but its value is never read.` |

Diagnostic text is **quoted from real runs**. If you show a compiler error, paste the one you actually
got, not a paraphrase. The `bad` directive exists to keep that honest.

**Output fences must be exact.** The harness diffs them literally, because a reader copying your code
and getting different output is exactly the failure this book cannot afford.

## Required chapter skeleton

1. Opening paragraph — no heading. 3–5 sentences: what problem this chapter solves and why it
   matters in real code.
2. `##` sections teaching the material (use `###` for sub-topics). Order: concept → smallest
   working example → what changed → when you'd use it.
3. At least one `:::scenario` callout with a `:::solution` — a realistic workplace situation and how
   a JavaScript developer actually handles it.
4. At least one `:::pitfall` naming a mistake learners actually make.
5. `## Key takeaways` — 4–8 bullets (the gate wants **at least 6**), each a complete, checkable
   statement.
6. `## Practice` — 4–6 exercises as checkbox list items: `- [ ] Build a ...`
   Easiest → hardest. Doable with only what has been taught so far plus earlier chapters.
7. `## Solutions` — a `:::solution Exercise 1` block per exercise, with working code and 1–3
   sentences of reasoning.

### The callout closer is not optional

The scenario callout **nests**: a `:::scenario Title` opener contains a `:::solution` opener, and
**one** bare `:::` closes both, because the builder's opener consumes lines to the first bare `:::`.
The invariant the checker enforces is that **every opener has a `:::` somewhere after it**. A missing
closer swallows the rest of the chapter, and the harness — which validates fences, not callouts —
reports every block green while `check-standard.py` is the only thing that notices. Copy an existing
chapter's shape and confirm with `grep -n '^:::' chapters/NN-*.md`.

## Markdown conventions the build script understands

- Headings: `##`, `###`, `####` only. Never `#` (the title comes from front matter).
- Callouts — title after the kind:

  `:::note This is the heading`
  body text, may contain code fences, lists, paragraphs
  `:::`

  Kinds: `note`, `tip`, `warning`, `danger`, `pitfall`, `scenario`, `solution`, `try`.
- Inline code with single backticks; bold with `**`; links as `[text](https://...)`.
- Tables with standard pipe syntax.
- Lists: `-` for bullets, `1.` for ordered. Indent 2 spaces for nesting.
- Do **not** use raw HTML, `<details>`, footnotes, or emoji.

## Content rules for JavaScript and TypeScript

- **Target Node 22 and TypeScript 7**, and say so. Use `node:` prefixed imports (`node:fs`,
  `node:http`) — the prefix is the modern form and it makes the builtin impossible to shadow.
- **Teach the runtime, not just the syntax.** The reader should know why `0.1 + 0.2` is not `0.3`,
  why `typeof null` is `"object"`, what the event loop actually schedules, and what a hidden class
  is. That is this track's reason to exist next to Python's, Java's and C++'s.
- **Never teach `==` as if it were usable.** Show the coercion table under `run` with the measured
  results, then show `===`. "It happened to work" is not a lesson.
- **`var` is history, not a tool.** Mention it where a reader will meet it in old code; teach `const`
  first and `let` when reassignment is real.
- **TypeScript is a checker, not a runtime.** Every Part IV chapter must show both halves: what the
  checker rejects *and* the JavaScript that gets emitted anyway. A reader who thinks types exist at
  runtime has been misled, and `enum` is the counter-example worth showing.
- **No third-party dependencies anywhere in the book.** Every chapter — including the web service and
  the game — builds with Node and the TypeScript compiler alone. Mention the real-world library in
  prose when it matters, and say what it saves you.
- **Cross-reference chapters in prose** ("we'll need this in Chapter 36 when the router parses a
  path"). Do not link with URLs.
- Length: 1000–1800 words of prose plus code. Dense is fine; waffle is not.
- Never say "in this chapter we will learn". Just teach it.

## Definition of done for a chapter

1. Every `run` block type-checks clean under the strict flag set and its output matches the `text`
   fence; every `js run` block exits 0 with empty stderr.
2. Every `bad` block is rejected — by `tsc` for `ts`, by `node` for `js` — with the promised text.
3. `python3 tools/verify_examples.py <chapter-slug>` reports zero failures.
4. Front matter present with all six keys; part number matches the chapter's position.
5. One `:::scenario` + `:::solution`, one `:::pitfall`, `## Key takeaways` (≥ 6 bullets),
   `## Practice` (≥ 4 items), `## Solutions` all present, and every callout closed.
6. The chapter is ≥ 1500 words, and the track's median must stay ≥ 2400.

Before publishing a batch, run `python3 tools/verify_examples.py --self-test`. It must print
`self-test PASSED`, which means `fixtures/good.md` still passes **and** `fixtures/bad.md` still fails
with exactly `EXPECTED_BAD_FAILURES` failures. If the self-test fails, the harness has gone blind and
every chapter it has ever approved is suspect. When you add a directive, add a `must_pass` case to
`good.md` and a `must_fail` case to `bad.md`, and bump the count.
