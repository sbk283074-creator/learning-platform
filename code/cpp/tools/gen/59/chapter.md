---
chapter: 59
part: 8
title: Structuring and Evolving a Large Program
summary: Make the dependency arrows point one way and check that they do, see a build that quietly does nothing when a header changes and the two flags that fix it, watch the compiler catch a cycle that a code review would miss, put an interface at the seam so a whole layer can be replaced, version a public API so both versions live in one binary, and keep an old name working while telling callers what to write instead.
minutes: 85
tags: [architecture, layering, dependency-direction, build-systems, make, header-dependencies, seams, interfaces, versioning, inline-namespaces, deprecation, backwards-compatibility]
---

A program of five hundred lines fits in one head. A program of fifty thousand
does not, and what keeps the second one workable is not cleverness — it is the
direction the dependencies point and what a change costs. Both of those are
measurable, and this chapter measures them rather than recommending them. By the
end you will have seen a build that silently does nothing when a header changes,
a check that catches a broken layer the compiler is happy with, and a version
bump that adds a second function to a binary without changing the first one's
symbol.

## A layer is a direction, not a folder

A directory called `core/` is not a layer. A layer is a rule about which files
may include which, and the rule is only worth stating if something can fail when
it is broken. This project has three layers and one rule: the arrows all point
inwards, towards `core`, and `core` points at nothing.

```cpp make-files
@@LAYERS@@
```

```text
@@LAYERS_PROG@@
```

`main.cpp` is the only file that names a concrete store. Everything above it
talks to `storage::ReadingStore`, and `core` does not know that `storage` exists.

That last sentence is the kind of claim that reads well and means nothing until
somebody checks it. The check is not a code review; it is the preprocessor,
which already knows the answer because it had to resolve every `#include` in
order to compile anything. `clang++ -MM` prints the *transitive* set of files a
translation unit needs, so a violation one hop away shows up even when the file
that caused it looks clean:

```sh run-project
@@SH_RUN@@
```

```text
@@LAYERS_RUN@@
```

```sh run-project
@@SH_DIRECTION@@
```

```text
@@LAYERS_DIRECTION@@
```

Read the column, not the files. `core` reaches no storage header, `storage`
reaches its own two, and `app` reaches one — through `storage/store.hpp`, which
it is entitled to include. The last row is the composition root, measured on its
own because it is the one file whose job is to name a concrete store: it reaches
two, and that is the exception rather than the rule. This is the whole of the
layering rule, expressed as a number that a script can compare against zero.

The reason it needs a check rather than care is that a broken direction usually
still compiles. Take the same project and give `core` one bad include:

```sh run-project
@@SH_VIOLATION@@
```

```text
@@LAYERS_VIOLATION@@
```

Nothing above `core` changed, no test fails, and the program produces the same
three readings it produced before. The only thing that is different is a number
that nobody was looking at — which is exactly the situation a check exists for.

## The build that lies

There is a second kind of cost, and it is the opposite problem. A change that
should rebuild four translation units and rebuilds none is not fast; it is
wrong, and it produces a binary that does not match the source. The Makefile
below knows that each object file comes from a source file. It has never been
told that a source file includes a header:

```sh run-project
@@SH_REBUILD@@
```

```text
@@LAYERS_REBUILD@@
```

`make` is telling the truth about what it knows. `prog` is up to date with
respect to everything in its dependency graph, and the header is not in that
graph, so editing it is invisible. This is the most expensive class of build bug
there is, because the failure is not a compile error — it is a program that runs
the old code while you read the new source, and the only symptom is confusion.

The fix is two flags and one line. `-MMD` writes a `.d` file beside each `.o`
listing the headers that object actually needed, and `-include` reads those files
back on the next run, so `make` learns the edges it was missing:

```sh run-project
@@SH_REBUILD_FIXED@@
```

```text
@@LAYERS_REBUILD_FIXED@@
```

Four is the honest answer, not a disappointing one. Every one of the four
translation units includes `core/domain.hpp`, directly or through `storage`, so
every one of them genuinely has to be rebuilt. The naive Makefile was not
building *less* — it was building *nothing*, and reporting success.

The number to watch is not four; it is the ratio between four and whatever you
can get it down to. That is a design question, and the last section of this
chapter is the answer that matters most.

## The compiler catches a cycle, not a wrong direction

Point an arrow the wrong way and you eventually get two arrows between the same
pair of layers, in opposite directions. That shape has a signature, and the
compiler produces it for you:

```cpp bad-files
@@VIOLATION@@
```

```text
@@VIOLATION_ERR@@
```

:::pitfall The error names a type you can see declared
`core::Reading` is declared in `domain.hpp`, so the message reads like a missing
include. It is not. `domain.hpp` includes `store.hpp` *before* it declares
anything, so when `store.hpp` asks for `core::Reading` the name does not exist
yet. The include guard that stops the recursion is the same guard that hides the
declaration: `domain.hpp` has already been seen, so the second attempt to include
it is skipped and nothing it declares is ever reached. Adding an include makes it
worse; breaking the cycle is the fix.
:::

So there are two different failures, and they need two different defences. A
**cycle** is caught by the compiler, eventually, with a message that does not
mention layering. A **one-way violation** — `core` reaching up into `storage` —
compiles cleanly and is caught by nothing at all unless you check for it. The
number in the first section is that check.

## Interfaces are the seams

The reason to put an interface at a layer boundary rather than inside a class is
that it lets an entire layer be replaced. `app::render` was written against
`storage::ReadingStore` and has never heard of `MemoryStore`, so it cannot tell
it apart from a stand-in that was written in three lines:

```cpp run
@@SEAM@@
```

```text
@@SEAM_OUT@@
```

Two things are worth noticing. The stand-in needed no file system, no clock and
no network, and it produced a case that the real store cannot easily be made to
produce: an empty reading set. And `render` did not change by one character to
serve it, because it never named a concrete type in the first place. That is
what a seam is — a place where the program is designed to be taken apart, chosen
before the test existed rather than carved afterwards.

## Versioning a public API

The header is a contract, and a contract that cannot change is not a contract,
it is a fossil. C++ has a mechanism for changing one without breaking the
callers who already depend on it, and it is a namespace:

```cpp make-files
@@VERSION@@
```

```text
@@VERSION_PROG@@
```

```sh run-project
@@SH_SYMBOLS@@
```

```text
@@VERSION_SYMBOLS@@
```

The program's output and the linker's view agree, and the linker's view is the
one that matters. `api::scale` and `api::v1::scale` are the *same function* —
they both print 42 — because `inline` means "you may leave this namespace out of
the name", not "this namespace does not exist". The symbol is still
`__ZN3api2v15scaleEi`, with the version in it.

That is the property that makes a version bump safe. Adding `v2` created a
second symbol and changed nothing about the first, so a caller compiled against
`v1` last year keeps resolving to `v1` today. Had `v2` replaced `v1` in place,
the same caller would silently start calling the new code — which is the same
failure as the stale build, arriving through a different door.

## Deprecation and backwards compatibility

Knowing that an old function is still out there is not the same as knowing who
calls it. `[[deprecated]]` is how you ask the compiler to tell you:

```cpp warn
@@DEPRECATED@@
```

```text
@@DEPRECATED_ERR@@
```

Every caller still compiles, and every caller says so in the build log until
somebody fixes it. That is the right shape for a deprecation: it does not break
the build, it makes the work visible and assigns it to whoever owns the call
site, who is the only person who knows what the replacement should be.

:::scenario The signature that callers already depend on
`scale(int)` is called from code you do not own. It needs to take a factor as
well. Changing the signature in place is correct in isolation and breaks every
call site at once, and those callers cannot all be fixed in the same commit.

:::solution
Add the two-argument overload, and keep the one-argument name as a forwarding
function that calls it. The old spelling keeps compiling, the new spelling is
available, and there is exactly one copy of the behaviour.
:::

```cpp run
@@SHIM@@
```

```text
@@SHIM_OUT@@
```

One forwarding line, and no second copy of the behaviour to drift away from the
first. The tempting alternative — copy the old implementation into the old name
and leave both — is the failure mode worth naming: two implementations of the
same rule start identical, and six months later one of them has a bug fix the
other does not, and nothing tells you which callers got which.

## Key takeaways

- **A layer is a direction, and it needs a check.** `clang++ -MM` gives you the
  transitive include set, so "core reaches no storage header" is a number.
- **A one-way violation compiles.** Only a cycle is caught by the compiler, and
  its message does not mention layering.
- **A Makefile without header dependencies rebuilds nothing** when a header
  changes, and reports success. `-MMD -MP` plus `-include $(DEPS)` is the fix.
- **Four rebuilds is the honest number.** The question is the ratio, and the
  answer is to move implementation details out of headers — the pimpl from
  Chapter 58 is a build-cost tool as much as an encapsulation one.
- **Put the interface at the seam.** Code written against an interface can be
  given a stand-in without changing a character.
- **Version with a namespace, not a replacement.** An `inline` namespace keeps
  the version in the symbol, so adding a version cannot change what an
  existing caller calls.
- **Deprecate loudly and forward quietly.** `[[deprecated]]` finds the call
  sites; a forwarding function keeps them working while they are found.

## Practice

- [ ] Promote `v2` to be the default in the versioned API, keeping `v1`
      reachable for callers that pinned it, and show that both symbols still
      exist.
- [ ] Move the implementation details of one class behind a pointer and report
      how many translation units a change to those details now rebuilds,
      against the number before.
- [ ] Write a second stand-in for `storage::ReadingStore` that returns readings
      the real store's data never produces, and show that `app::render` gives a
      different answer without changing by a character.
- [ ] Mark the old one-argument `scale` overload `[[deprecated]]` while it keeps
      forwarding to the new one, and show that the compiler names the call site
      and the program still prints the old answer.

## Solutions

:::solution Exercise 1

Promotion is one keyword. `v1` keeps its symbol and its behaviour; `v2` gains
`inline`, which is the whole of the change:

```cpp run
@@PROMOTE@@
```

```text
@@PROMOTE_OUT@@
```

`api::scale` now prints 63 and `api::v1::scale` still prints 42. Nothing was
renamed and nothing was removed: the unqualified name moved to a different
symbol, and every caller that pinned the old one is unaffected. This is why the
version lives in the symbol — a promotion is a change to *which* symbol the
short name means, and it cannot affect a caller that spelled the long name.

:::

:::solution Exercise 2

The two designs differ in where "how the class works" is written down. In the
first it is in the header, so it is part of every translation unit that includes
it. In the second it is in one `.cpp`, and the header carries a pointer:

```cpp make-files
@@FANOUT@@
```

```text
@@FANOUT_PROG@@
```

```sh run-project
@@SH_FANOUT@@
```

```text
@@FANOUT_OUT@@
```

Three against one. Editing the members of `Plain` rebuilds `plain.cpp` and both
of the files that use it; editing the members of `Pimpl` rebuilds `pimpl.cpp`
alone, because the struct is defined there and no other file has ever seen it.
That is the same trick as the pimpl in Chapter 58, and this is the second reason
for it: the first was that the caller recompiles when the interface changes and
not when the implementation does, and the second is that on a fifty-thousand-line
program the difference between three and one is the difference between a
two-second edit and a two-minute one.

:::

:::solution Exercise 3

The stand-in returns two readings, one of them negative. `render` was written
before this type existed and is byte-for-byte the function from the body of the
chapter; the only thing that changed is the object handed to it:

```cpp run
@@STANDIN@@
```

```text
@@STANDIN_OUT@@
```

The peak is 5 and the total is 2, because the second reading is negative — a
shape the real store's sample data never produces, and the reason a stand-in is
worth having at all. A seam is not "testability" in the abstract; it is the
ability to hand the same function an input the production code would never see.

:::

:::solution Exercise 4

Both halves at once: the attribute finds the call sites, and the forwarding keeps
them working. The build is allowed to succeed, which is the whole point of a
deprecation:

```cpp warn
@@DEPRECATE_FWD@@
```

```text
@@DEPRECATE_FWD_ERR@@
```

The warning names the line in `main` that still calls the old spelling, and the
program still prints 42 — `scale(21)` forwards to `scale(21, 2)`. Nothing is
broken and nothing is hidden: the work of migrating is visible in the build log
and assigned to whoever owns each call site.

:::
