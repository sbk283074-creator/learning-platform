---
chapter: 54
part: 7
title: The Toolchain, Build and Debug Reference
summary: Follow one file through preprocess, compile, assemble and link, read what the linker actually joins with nm, prove that an ODR violation is invisible until the build flags change, and check assumptions at compile time with static_assert — plus an honest account of the three tools this machine does not have.
minutes: 75
tags: [toolchain, linker, nm, odr, translation-units, static_assert, sanitizers, cmake, lldb]
---

Every chapter so far has treated `clang++ hello.cpp -o hello` as a single step, and for most
work that is the right level of detail. It stops being the right level the first time a build
fails with a message about a symbol you can see in your own source, or a program behaves
differently in the debug build than in the release build, or two files that both look correct
produce a program that does not link. Those three failures are all the same failure: the
compiler and the linker are two programs with two different views of your code, and the gap
between them is where the confusing errors live. This chapter closes the gap by showing each
stage's actual output, and it ends with the tools this machine does not have, named rather
than skipped.

## The four stages, made visible

`clang++` is not a compiler. It is a **driver** — a program whose job is to run other programs
in the right order with the right flags. The four stages are preprocessing, compilation,
assembly and linking, and each one takes text or a file in and produces something you can look
at. The driver deletes the intermediate files unless you ask it not to, which is why most
people never see them:

| Stage | Flag | Input | Output |
|---|---|---|---|
| Preprocess | `-E` | one `.cpp` | expanded C++ text |
| Compile | `-S` | one `.cpp` | assembly for one translation unit |
| Assemble | `-c` | one `.cpp` | one object file |
| Link | (default) | every object file | one executable |

Run all four on the same file and the pipeline stops being a diagram:

```sh run
@@STAGES@@
```

```text
@@STAGES_OUT@@
```

Two things in that transcript are worth more than the rest. The first is that **stage 1 is
text-to-text**: `-E` writes C++ that still looks like C++, with every `#include` pasted in and
every macro replaced. That is why a syntax error inside a header is reported with the header's
line number and the includer's file name — by the time the compiler sees the code, the two are
one file. The second is stage 3: the object file is a real, complete artifact, and it is still
not a program. It carries a definition of `main` and an unresolved reference to `_printf`, and
only the link can settle the second one.

## What the linker is actually joining

Separate compilation is the reason C and C++ scale, and the mechanism is a symbol table. Each
translation unit is compiled in isolation, knowing nothing about the others; the compiler
records every name it defines and every name it needs, and the linker's whole job is to match
them up. This is the listing convention used throughout this book — each `/* ===== name ===== */`
banner is a file separator, not a line you would paste:

```cpp run-files
@@SRC@@
```

```text
@@SRC_OUT@@
```

Three files, one program. `square` is declared in the header and defined in `square.cpp`, so
`main.cpp` can call it without ever seeing the body. Ask the object files themselves what they
contain and the arrangement becomes concrete. `nm` prints a type letter before each name — `T`
for a definition in the text section, `U` for a reference to something defined elsewhere:

```sh run-project
@@SYMBOLS@@
```

```text
@@SYMBOLS_OUT@@
```

Read `main.o` against `square.o` and the link is a matching exercise: `U __Z6squarei` in one
list is answered by `T __Z6squarei` in the other. Two details in that output are worth naming.
The names are mangled — `__Z6squarei` is `square(int)` with the length of the name and the
parameter types encoded, which is how C++ supports overloading while the linker still sees
flat strings. And `main.o` defines `cube` as well as `main`, because `cube` is `inline` in the
header: each translation unit that includes the header gets its own copy, and the linker is
allowed to fold them into one.

One contrast is worth noticing here, because it trips people up when they go looking for the
symbol an error mentioned. `nm` prints the **mangled** name, `__Z6squarei`, because that is
literally what the object file stores. The linker's own error messages **demangle** it, so the
same symbol appears as `square(int)` in the message you are trying to grep for. Both spellings
are in this chapter, and they are the same thing.

## One definition, one program

That folding is the dangerous part of the arrangement, and it has a name: the **one definition
rule**. An entity may be defined once in a program; an `inline` function may be defined once
*per translation unit* provided every one of those definitions is identical. When they are not
identical, the program is ill-formed — and the standard says no diagnostic is required, which
is the sentence that costs people a weekend. Here is the version the linker does catch:

```cpp bad-files
@@DUP@@
```

```text
@@DUP_ERR@@
```

Two files, each defining `main`. Each compiles perfectly; the compiler has no way to know that
another translation unit exists. The linker sees two definitions of one symbol and stops. Note
which program reports this: the message comes from `ld`, and `clang++` only adds its own line
to say the link failed. A duplicate-symbol error is never a compiler error.

Now the version the linker does *not* catch. Two translation units define the same `inline`
function with different bodies:

```sh run
@@ODR@@
```

```text
@@ODR_OUT@@
```

There is no diagnostic anywhere in that transcript, and there is a much worse fact underneath
it: the same source, built three ways, does not agree with itself. At `-O0` the linker folds the
two `unit` functions into one and both callers get the same answer; at `-O1` and `-O2` the
optimiser inlines each translation unit's own copy before the linker ever sees it, and the two
callers get different answers. Nothing is undefined about the *syntax* — this is undefined
*behaviour*, so it is allowed to depend on the build flags. That is why the fix for an ODR
problem is never a flag: it is to put the definition in exactly one place and let every other
file see only the declaration.

:::pitfall The header that defines a non-inline function
A header with a plain, non-`inline` function body in it looks harmless and works perfectly
until a second translation unit includes it. Then every object file defines the same symbol
and the link fails with `duplicate symbol` — pointing at object files rather than at the header
that caused it. The same header included by *one* file gives no warning at all, which is how it
survives until the day someone adds a second `.cpp`. The rule is mechanical: a header may
declare anything and define only what is `inline`, `constexpr`, a template, a class member
defined inside the class, or an enumerator.
:::

## Assumptions the compiler can check

The linker checks names. It does not check what you assumed about the machine, and those
assumptions are where portable code breaks. `static_assert` moves an assumption to compile
time, where it costs nothing and cannot be skipped:

```cpp run
@@ASSERTS@@
```

```text
@@ASSERTS_OUT@@
```

`static_assert` needs a constant expression, so it cannot check anything that depends on a
value the program has not read yet — that is what a run-time check is for. What it *can* do is
turn a comment into a gate. When the assertion is false the file does not compile, and the
diagnostic quotes your own message:

```cpp bad
@@BADASSERT@@
```

```text
@@BADASSERT_ERR@@
```

Note the `note:` line under the error: `expression evaluates to '4 == 8'`. The compiler not
only reports the failed assertion, it shows the arithmetic, which is usually the fastest way to
see that your assumption and the target disagree. The habit worth taking from this section is
the one in `asserts.cpp`: name the assumption, assert it once, and use the name everywhere
instead of the number.

## The tool that catches what the compiler cannot

`static_assert` covers what can be known before the program runs. Almost everything else has to
be measured while it runs, and the tool for that on this platform is the sanitizer. `-fsanitize=address`
adds checks around every allocation and every memory access, and it is the difference between a
bug that corrupts something quietly and a bug with a line number:

```cpp run-san-catch
@@OOB@@
```

```text
@@OOB_ERR@@
```

`std::vector::operator[]` does not check its index. It is a pointer addition, and it is the
fastest way to reach memory the allocator did not give you. The sanitizer does not prevent the
write — nothing can, once the code has been written that way — but it names the operation, the
size, and how far past the end the address was. Use `at()` when an out-of-range index is a
programming error you want thrown, and the sanitizer when you want to find the ones you did not
think of.

## What this machine cannot verify

The rest of this Part's tooling is named here for completeness, and every claim in this section
is a fact about *this* machine rather than a promise about yours. Three of the usual tools are
not installed, and pretending otherwise would be worse than saying so.

**CMake is not installed here**, so nothing in this chapter builds with it. The chapter teaches
`make` instead, which is present and therefore verifiable — Chapter 21's `make-files` block runs
a real recipe and then runs the program it produced. CMake earns its place on larger projects
because it generates the build files rather than being them, and it knows where the compiler
and the libraries are on each platform. If you install it, the file below is the smallest
honest starting point; it is a fragment in this book's sense, not a claim this machine checked:

```cmake
cmake_minimum_required(VERSION 3.20)
project(greet CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)

add_executable(greet main.cpp square.cpp)
target_compile_options(greet PRIVATE -Wall -Wextra -Werror)
```

**Valgrind is not installed here either.** It is the tool to reach for on Linux, and it finds
what the sanitizer finds without needing the program to be rebuilt — which matters when you
cannot rebuild the binary. On macOS the sanitizer is the one that works, and Chapter 16 uses it.

**`gdb` is not installed; `lldb` is**, and it is the debugger that ships with the toolchain on
this platform. A debugger transcript is not something this book can put in a `text` fence,
because it prints absolute paths and addresses, and both change between runs. So the debugger
gets a rule instead of a transcript: **compile with `-g` when you intend to debug, and compile
with `-g -O0` when you intend to debug something that only happens sometimes.** Optimised code
reorders and inlines statements, so a breakpoint on a line can land somewhere you did not
expect and a variable you are watching can have no location at all. That is the same mechanism
the ODR block above ran into: the optimiser is allowed to change what your source means, and
`-O0` is how you ask it not to.

:::scenario The build that works on your machine

A colleague adds a helper to `util.hpp` — a small function with a body, not marked `inline`,
because it is four lines and "inline" sounds like an optimisation hint. It builds, runs, and
passes review. Two weeks later someone writes the first test file that includes `util.hpp`, and
the link fails with `duplicate symbol 'helper(int)'` naming two object files. The message
mentions neither the header nor the test file, and the person who sees it has never looked at
`util.hpp`.

:::solution

Two changes, in this order. First, make the definition legal in a header — `inline int
helper(...)`, or move the body into `util.cpp` and leave the declaration behind. `inline` here
means "this may appear in many translation units, and they will all be identical", which is a
statement about linkage, not about speed; the compiler decides on its own whether to actually
inline it. Second, if the header defines a *non*-inline function deliberately, that is fine too
— but then exactly one translation unit must include it, and the cleanest way to enforce that
is to rename the file to `.cpp` and declare the function in a header instead.

Then read the error properly. `duplicate symbol` always names the *object* files, so the useful
question is "which source produced each object", and the answer is in the build command. When
two translation units are implicated and only one of them is new, the new file is not the
cause: it is the file that made a pre-existing mistake visible. Exercise 4 builds exactly this
case, and the pitfall above is the same mistake caught earlier, by writing the header correctly
the first time.

:::

## Key takeaways

- `clang++` is a driver: `-E` preprocesses, `-S` emits assembly, `-c` emits an object, and the
  default links. Each stage's output is inspectable, and each stage can fail on its own.
- A translation unit is one `.cpp` plus everything it includes. The compiler sees one at a
  time; only the linker sees all of them, which is why some errors cannot be compiler errors.
- `nm` prints `T` for a definition and `U` for an unresolved reference. Reading those two lists
  against each other is the whole of what the linker does.
- Names are mangled, so `square(int)` reaches the linker as `__Z6squarei`. `nm` shows the
  mangled form and the linker's errors show the demangled one; both are the same symbol.
- The one definition rule is the price of separate compilation. An `inline` function must have
  the same body in every translation unit, and a violation is ill-formed with no diagnostic
  required — the program may build, and its behaviour may depend on the optimisation level.
- A duplicate *definition* across translation units is caught by the linker, not the compiler,
  and the message names object files rather than sources.
- `static_assert` checks a constant expression at compile time and quotes your own message when
  it fails, plus a `note:` line showing the arithmetic it performed.
- The sanitizer finds what `static_assert` cannot. `-fsanitize=address` names the operation, the
  access size, and the distance past the end of the allocation.

## Practice

- [ ] Split the `greet.cpp` from the first block into a header and two translation units, and
      confirm with `nm` that one defines what the other needs.
- [ ] Add a second `square` overload taking a `double`, then run `nm` again and explain what
      changed in the mangled names.
- [ ] Delete the definition of `square` from `square.cpp`, rebuild, and read the linker's
      message. Then put it back and confirm the build is clean.
- [ ] Write a header that defines a non-`inline` function, include it from two translation
      units, and quote the linker's error. Then fix it two ways: `inline`, and a `.cpp` file.
- [ ] Add a `static_assert` that fails, read the `note:` line, and work out what the compiler
      evaluated before it gave up.
- [ ] Take the ODR program from this chapter and build it at `-O0`, `-O1` and `-O2`. Record
      which builds agree and explain the pattern in one sentence.

## Solutions

:::solution Exercise 1

The header declares, one `.cpp` defines, the other uses it. The listing is a complete program,
so the split is checked rather than described:

```cpp run-files
@@SPLIT@@
```

```text
@@SPLIT_OUT@@
```

`greet.hpp` defines nothing, which is exactly what lets both `.cpp` files include it. Ask the
object files and the arrangement is visible:

```sh run-project
@@SPLIT_NM@@
```

```text
@@SPLIT_NM_OUT@@
```

One object holds `T __Z6squarei`, the other holds `U __Z6squarei` and `T _main`. The header is
the seam; the linker is what closes it.

:::

:::solution Exercise 2

An overload adds a parameter type to the mangled name, so one source name becomes two linker
names and both are defined in the same object file:

```cpp run-files
@@OVERLOAD@@
```

```text
@@OVERLOAD_OUT@@
```

`nm` shows it directly — and this is the clearest place to see that the mangled name is what the
*object file* holds, while the linker's errors demangle it back:

```sh run-project
@@OVERLOAD_NM@@
```

```text
@@OVERLOAD_NM_OUT@@
```

`T __Z6squarei` and `T __Z6squared` are the same source name with two signatures encoded. That
is the mechanism overloading is built on: the language puts the signature into the symbol so a
flat-namespace linker can tell them apart. `main.o` then holds one `U` for each, because it calls
both.

:::

:::solution Exercise 3

The declaration in `main.cpp` is a promise; removing the definition breaks the promise, and only
the linker can notice. The compiler is happy, because `main.cpp` sees a declaration and that is
all it needs:

```cpp bad-files
@@MISSING@@
```

```text
@@MISSING_ERR@@
```

The shape to remember is `"name", referenced from: _main in <object>`: the linker names the
missing symbol first and then says which object file asked for it. Look at what it printed —
`square(int)`, not `__Z6squarei`. `ld` demangled it, so the name in the error is the one you
wrote, which is why grepping a build log for a mangled name finds nothing. With one missing
symbol that line is the whole answer; with fifty it is a map of what you forgot to compile.

:::

:::solution Exercise 4

The mistake is a definition in a header that is not `inline`. Both translation units include it,
so both define `helper`, and the linker refuses to choose between them:

```cpp bad-files
@@DUPHDR@@
```

```text
@@DUPHDR_ERR@@
```

Two fixes, and the choice between them is a design decision rather than a style one. `inline int
helper(...)` in the header says "this definition is identical everywhere, fold it" — right for a
small function that belongs with the header. Moving the body into `util.cpp` and leaving the
declaration behind says "this is one function, defined once" — right when the function has state,
will grow, or should not be recompiled into every translation unit that touches the header.

Note that `main.cpp` never mentions `helper` as a definition; it just includes a header. That is
the whole trap: the mistake is invisible in the file that causes it and reported in the files
that do not.

:::

:::solution Exercise 5

A failing assertion reports the expression, and then the `note:` line reports what the compiler
actually computed. The message is whatever the author typed; the note is the arithmetic:

```cpp bad
@@ASSERTNOTE@@
```

```text
@@ASSERTNOTE_ERR@@
```

`slots * 4` evaluated to `40` and was compared against `64`. Reading the note rather than the
message is the faster habit, because the message can be vague or even wrong and the note cannot —
it is the value the compiler substituted, and the substitution is the reason the assertion
failed.

:::

:::solution Exercise 6

At `-O0` the two translation units agree, and at `-O1` and `-O2` they do not. The reason is
*where* the folding happens. With no optimisation the compiler emits a call to `unit` and leaves
one copy of the body per translation unit for the linker, which keeps one and discards the rest,
so every call reaches the same definition. With optimisation the compiler inlines `unit` at the
call site, before the linker is involved at all, so each translation unit's caller gets the body
it was compiled against. Both builds are conforming, because the program was ill-formed to begin
with; the difference is not a compiler bug but the freedom the standard gives an optimiser when
it is handed undefined behaviour.

:::
