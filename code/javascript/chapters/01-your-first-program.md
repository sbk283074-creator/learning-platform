---
chapter: 1
part: 1
title: Your First Program
summary: Run a Node program, print from it, read the arguments it was given, and report success or failure to whatever called it — the four things every command-line tool depends on.
minutes: 45
tags: [node, console, typeof, argv, exit-codes]
---

A program that cannot be run is not a program. Everything else in this book — the web service, the
game, the command-line tools — is built on the same four things you will learn here: how to get code
in front of the runtime, how to get information out of it, how to receive information from whoever
ran you, and how to tell them whether you succeeded. They are unglamorous and they are the foundation,
and getting them right is most of the difference between a script and a tool.

## Running a file

Create a file called `hello.js` containing this:

```js run
// The smallest useful Node program.
console.log("Hello from Node.");
console.log("Several values on one line:", 1, true, null);
console.log("A template literal interpolates:", `${2 + 3}`);
```

```text
Hello from Node.
Several values on one line: 1 true null
A template literal interpolates: 5
```

Then run it:

```sh
node hello.js
```

Three lines appear. Nothing was compiled in advance and nothing was installed. `node` read the file,
parsed it, and executed it, top to bottom, in a single pass.

That is worth pausing on, because it is the most important structural difference between this track
and the compiled languages in this platform. There is no `javac` step, no `.class` file, no linker.
Node reads JavaScript as text and runs it. The consequence you will meet constantly is that **a
mistake in a line of code may not be discovered until that line executes**. In Java, a misspelled
method name stops the build; here, it stops the program, halfway through, in front of a user. Hold
that thought — it is exactly the gap TypeScript closes in Part IV.

### What `console.log` actually does

`console.log` takes any number of arguments, converts each to a string, joins them with a space, and
writes the result to standard output. It is not a `print` statement with special formatting rules; it
is a function call, and its arguments are evaluated before it is called.

That has two consequences you can see in the output above. Numbers, booleans and `null` print as
themselves rather than being rejected or converted to `0`/`1`. And the template literal — the
backtick string with `${...}` inside — is evaluated first, producing the string `5`, which is then
handed to `console.log` as one already-finished value.

:::tip `console.log` versus `process.stdout.write`
`console.log` appends a newline and is what you want almost always. When you need exact control over
the bytes written — no trailing newline, or a partial line you will finish later — `process.stdout.write`
is the lower-level call underneath it. It is also asynchronous in ways `console.log` hides, which
matters in Chapter 39 when you stream a large response.
:::

## Every value has a type, and `typeof` will tell you

JavaScript has a small, fixed set of types, and `typeof` reports which one a value is:

```js run
const samples = [
  ["a number", 42],
  ["a string", "text"],
  ["a boolean", true],
  ["undefined", undefined],
  ["null", null],
  ["a BigInt", 42n],
  ["a symbol", Symbol("tag")],
];

for (const [label, value] of samples) {
  console.log(`${label.padEnd(12)} typeof -> ${typeof value}`);
}
```

```text
a number     typeof -> number
a string     typeof -> string
a boolean    typeof -> boolean
undefined    typeof -> undefined
null         typeof -> object
a BigInt     typeof -> bigint
a symbol     typeof -> symbol
```

Read the table carefully, because two rows are the source of an enormous number of bugs.

**`null` reports `"object"`.** This is not a design decision anyone defends; it is a bug from the
first version of the language, in 1995, and it can never be fixed because too much code in the world
depends on it. When you check whether something is null, `typeof` will not help you — you have to
compare directly.

**`undefined` and `null` are different values**, both of which mean roughly "nothing here". The
distinction is conventional and worth learning early: `undefined` is what you get from a variable that
was declared but never given a value, a property that does not exist, or a function argument nobody
passed. `null` is a value a programmer assigned on purpose to mean "deliberately empty". Chapter 2
takes this apart properly.

`Symbol` and `BigInt` are the two types most readers have not met. `Symbol` produces a guaranteed-unique
value, used as a property key that cannot collide with anything else; `BigInt` is an integer of
arbitrary size, written with a trailing `n`, for the cases where 64-bit floating point is not enough.
You will meet both in this book.

## Arguments arrive through the process

A command-line tool receives its input as a list of strings. JavaScript does not put them in a
function parameter — there is no `main(String[] args)` here. They are a property of the running
process:

```sh run
cat > args.js <<'JS'
console.log("script :", process.argv[1].split("/").pop());
console.log("args   :", process.argv.slice(2));
console.log("count  :", process.argv.length - 2);
JS

node args.js alpha beta
node args.js
```

```text
script : args.js
args   : [ 'alpha', 'beta' ]
count  : 2
script : args.js
args   : []
count  : 0
```

The first two entries are not yours. `process.argv[0]` is the path to the `node` executable and
`process.argv[1]` is the path to the script being run; your arguments start at index `2`. This is why
`process.argv.slice(2)` is such a common sight in real code — it is the idiom for "just the arguments".

Note the shape of what you get back: **an array of strings**. `node args.js 3` gives you the string
`"3"`, not the number `3`. Every argument is text until you convert it, and forgetting that is the
subject of the practice exercises below.

## Exit codes are a contract

When a process finishes it returns a number to whoever started it, and by universal convention **0
means success and anything else means failure**. This is not decoration: it is how `make` decides
whether to continue, how CI decides whether to turn red, and how a shell script decides whether to
run the next step.

```sh run
cat > exit.js <<'JS'
console.log("starting");
process.exitCode = 3;
console.log("finished, but the process will report failure");
JS

node exit.js
echo "exit code: $?"
```

```text
starting
finished, but the process will report failure
exit code: 3
```

The program printed three lines and reported failure. Those are independent facts, and keeping them
independent is the point: printing a message is for the human reading the log, and the exit code is
for the machine deciding what to do next. A program that prints `Error: build failed` and then exits
`0` has told the human one thing and the automation another.

`process.exitCode = 3` is the polite way to report failure — it lets the program finish naturally,
flushing whatever it was writing. `process.exit(3)` stops immediately, which can truncate output that
was still being written. Prefer the first unless you have a reason.

## When it goes wrong

Here is a program with a mistake in it — a function that needs an argument and does not get one:

```js bad
function greet(name) {
  return name.toUpperCase();
}

console.log(greet("Ada"));
console.log(greet());
```

```text
TypeError: Cannot read properties of undefined (reading 'toUpperCase')
```

`greet("Ada")` worked and printed `ADA`. The second call passed nothing, so `name` was `undefined`,
and `undefined.toUpperCase()` is not a function — it is `undefined`. Node printed a `TypeError` and
the process exited non-zero.

The important detail is *when* this was discovered: at the moment the second call executed. Node had
already run the first line happily. Nothing inspected the program before it started, so nothing could
have told you that `greet()` was called without an argument. That is the trade JavaScript makes —
enormous flexibility, at the cost of finding out late. It is also, precisely, the trade TypeScript
unwinds: the same program written in TypeScript does not compile at all, because the compiler can see
that `greet` takes one argument and is being called with none.

:::scenario The deploy script that always succeeded
A team's deploy script runs three steps — build, test, publish — and prints a line for each. It has
been in production for months. One Monday the tests fail, the script prints `FAIL tests`, and the
pipeline reports success and ships the build anyway. Nobody notices until a customer does.

The bug is that the script never told anyone it had failed. It logged the failure beautifully and
exited `0`, and the CI system — which reads exit codes, not log files — did exactly what it was told.

:::solution
The fix is one line per failure path:

```sh run
cat > deploy.js <<'JS'
const steps = [
  ["build", true],
  ["tests", false],
  ["publish", true],
];

for (const [name, ok] of steps) {
  console.log(`${ok ? "ok  " : "FAIL"} ${name}`);
  if (!ok) {
    process.exitCode = 1;
  }
}
JS

node deploy.js
echo "exit code: $?"
```

```text
ok   build
FAIL tests
ok   publish
exit code: 1
```

The step that failed now sets a non-zero exit code, and the process reports failure to whoever
started it. Note that it does not `exit(1)` at the moment of failure: it records the failure and
carries on, so the log shows all three steps rather than stopping at the first problem. For a
three-step deploy that is the right trade; for a thirty-step one you would stop early, because
running later steps against a broken build causes damage rather than producing information.
:::

:::pitfall Assuming `typeof` can tell you whether a value is usable
Because `typeof null` is `"object"`, a check like `if (typeof value === "object")` accepts `null`.
The correct test names both cases:

```js run
function isPlainObject(value) {
  return value !== null && typeof value === "object";
}

const samples = [
  ["null", null],
  ["{}", {}],
  ["[]", []],
  ["'text'", "text"],
];

for (const [label, value] of samples) {
  console.log(`${label.padEnd(8)} -> ${isPlainObject(value)}`);
}
```

```text
null     -> false
{}       -> true
[]       -> true
'text'   -> false
```

Note that `[]` passes too, because an array *is* an object — there is no separate `"array"` type for
`typeof` to report. If you need to exclude arrays, `Array.isArray(value)` is the function that asks
that question, and Chapter 8 covers when you would want to.

This is not a stylistic preference. `typeof value === "object"` followed by `value.name` throws the
moment `value` is `null`, which is the single most common runtime error in JavaScript — the very
`TypeError` you saw above.
:::

## Key takeaways

- **Node executes JavaScript directly.** There is no compile step, so a mistake may not surface until
  the line containing it runs.
- **`console.log` is a function, not a statement.** Its arguments are evaluated first, which is why a
  template literal appears in the output as its finished value.
- **`typeof` returns one of a small fixed set of strings**, and `typeof null` is `"object"` — a bug
  that cannot be fixed and must be worked around.
- **`undefined` and `null` are different values.** `undefined` means "no value was ever supplied";
  `null` means "deliberately empty".
- **Arguments arrive in `process.argv` as strings**, with the interpreter path and script path in
  slots 0 and 1. Your arguments begin at index 2.
- **The exit code is a contract with the caller.** 0 means success; anything else means failure. A
  program that logs an error and exits 0 has lied to every automation that runs it.
- **Prefer `process.exitCode` to `process.exit()`**, so buffered output is not truncated.

## Practice

- [ ] Write a program that prints your name and the current chapter number using a template literal.
- [ ] Write a program that prints the type of each of these values: `0`, `""`, `[]`, `{}`, `NaN`,
  `typeof undefined`. Predict each answer before you run it, then check which predictions were wrong.
- [ ] Write a program that takes two arguments and prints their sum. Run it as
  `node main.js 2 3` and explain why the answer is not `5` until you fix something.
- [ ] Write a program that prints its own argument count, then exits with code `2` if it was given no
  arguments at all. Confirm the code with `echo $?`.
- [ ] Write a program that calls a function with too few arguments and catch the `TypeError`. Print
  the error's `message` property rather than letting the program crash.
- [ ] Explain, in two sentences, why `typeof null === "object"` cannot be corrected today even though
  everyone agrees it is wrong.

## Solutions

:::solution Exercise 1
A template literal is a backtick string with `${}` holes; the holes are evaluated and the results
inserted.

```js run
const name = "Ada";
console.log(`${name}, chapter ${0 + 1}`);
```

```text
Ada, chapter 1
```

`0 + 1` is written deliberately: it shows that the hole holds an expression, not just a variable name.
:::

:::solution Exercise 2
Four of these surprise most people: `[]` and `{}` are both `"object"` (arrays are objects), `NaN` is
`"number"` because it is a value of the number type that means "not a number", and `typeof undefined`
is `"undefined"` — a string, as every result of `typeof` is.

```js run
const samples = [0, "", [], {}, NaN, undefined];

for (const value of samples) {
  console.log(typeof value);
}
```

```text
number
string
object
object
number
undefined
```

The outputs are `number`, `string`, `object`, `object`, `number`, `undefined`.
:::

:::solution Exercise 3
The answer is not `5` because arguments are strings, and `"2" + "3"` is `"23"`. The `+` operator is
addition for numbers and concatenation for strings, and it decides based on the types it is given.

```sh run
cat > sol3.js <<'JS'
const [a, b] = process.argv.slice(2);
console.log(`${a} + ${b} = ${Number(a) + Number(b)}`);
JS

node sol3.js 2 3
```

```text
2 + 3 = 5
```

`Number("2")` is `2`. Chapter 3 explains exactly which strings `Number` accepts and which produce
`NaN`.
:::

:::solution Exercise 4
The count is `process.argv.length - 2`, and the failure path sets a non-zero exit code.

```sh run
cat > sol4.js <<'JS'
const args = process.argv.slice(2);

if (args.length === 0) {
  console.error("usage: node main.js <something>");
  process.exitCode = 2;
} else {
  console.log(`${args.length} argument(s)`);
}
JS

node sol4.js
echo "exit code: $?"

node sol4.js one two
echo "exit code: $?"
```

```text
exit code: 2
2 argument(s)
exit code: 0
```

`console.error` writes to stderr rather than stdout, which is where diagnostics belong — it keeps a
program's real output separate from its complaints, so `node main.js > out.txt` captures the data and
leaves the error visible on the terminal.
:::

:::solution Exercise 5
Wrap the call in `try`/`catch` and read `error.message`.

```js run
function greet(name) {
  return name.toUpperCase();
}

try {
  greet();
} catch (error) {
  console.log("caught:", error.message);
}
```

```text
caught: Cannot read properties of undefined (reading 'toUpperCase')
```

The message is `Cannot read properties of undefined (reading 'toUpperCase')`. Reading `.message`
rather than printing the whole error avoids the stack trace, which contains file paths and is not
stable between machines.
:::

:::solution Exercise 6
`typeof null` returns `"object"` because the original implementation stored a type tag in the low bits
of each value, and the tag for an object was `0` — which is also what a null pointer looks like. The
bug shipped in 1995. Fixing it now would change the behaviour of an enormous amount of code that
tests for objects this way, and a language cannot break working programs to correct a mistake in its
own history.
:::
