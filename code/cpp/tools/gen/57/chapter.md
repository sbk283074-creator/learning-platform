---
chapter: 57
part: 7
title: C/C++ Interop, Libraries and the Ecosystem
summary: Put a boundary between C and C++ that survives a version change — an opaque handle the caller cannot see inside, a header that works in both languages, ownership expressed as a destructor instead of a comment, a static library built with `ar`, and the two ways a C library breaks a C++ caller: a missing `extern "C"` guard and a name collision in the one namespace C has.
minutes: 80
tags: [interop, extern-c, opaque-handle, raii, abi-stability, static-library, ar, vendoring, name-collision, c-header]
---

Almost every C++ program is standing on C. The standard library is implemented
in C on some platforms, the system calls are C, and the database driver, the
compression codec and the crypto you should not write yourself are all C
libraries with C headers. Calling them is not hard — `extern "C"` and a link line
will do it — but *keeping* the boundary working across a version change is a
design problem, and it is the one this chapter is about. The tools are an opaque
handle, a header that compiles in both languages, and a destructor.

## An opaque handle is the whole of the interface

A C library that exposes its structs cannot change them. A caller compiled
against `struct Stack { int values[16]; size_t top; }` has that layout baked into
its object file, so adding a field is an ABI break — Chapter 55 measured exactly
that, and nothing diagnoses it. The fix is to never expose the struct: declare it
and stop, so the caller can hold a pointer and nothing more.

```cpp make-files
@@LIB@@
```

```text
@@LIB_OUT@@
```

The `Makefile` is where the boundary becomes concrete. `stack.c` is compiled by
`clang` and everything else by `clang++`; the two compilers never see each
other's work, and `ar rcs` packages the C object into an archive the linker can
search. The header is what both sides agree on, and it is only five function
declarations and an incomplete type.

The caller's object file says what it knows:

```sh run-project
@@SYMBOLS@@
```

```text
@@SYMBOLS_OUT@@
```

`main.o` refers to `_stack_new`, `_stack_push` and the rest — and mentions
`Stack` nowhere, because a pointer to an incomplete type is a pointer. The
`StackOwner` class's own functions are mangled, as C++ ones are, and the
`__gxx_personality_v0` and `__cxa_begin_catch` references are the exception
machinery a destructor brings with it. None of that crosses the boundary: the
five C symbols are the interface, and their spelling is fixed by the header.

## Changing the library without breaking the caller

Because the struct is private, the library can grow. The script below adds a
field to `struct Stack`, rebuilds only the library, and links the *same* caller
object file it built a moment ago:

```sh run-project
@@ABI_CHANGE@@
```

```text
@@ABI_CHANGE_OUT@@
```

The caller's symbols were recorded before the change and compared after; they are
identical, because the caller never encoded anything about the struct. That is
what "ABI-stable" means in practice: not that nothing changed, but that the
things the caller depends on did not. An exposed struct would have made the same
edit a silent corruption, and a virtual function in the interface would have
made it a vtable mismatch.

The limit of the technique is worth naming. Adding a *function* to the header is
fine for callers that recompile and unavailable to callers that do not — an old
binary cannot call a function that did not exist when it was built. Adding a
*parameter* to an existing function is worse: the caller passes what the old
signature said, and the callee reads what the new one says. The handle pattern
solves the layout problem; it does not solve the signature problem, and the only
answer to that one is a new function name.

## The header is the contract, in both languages

A header included from C++ is not automatically a C header. The `#ifdef
__cplusplus` guard around `extern "C"` is what makes one file work in both
languages, and leaving it out produces the failure that costs the most time to
diagnose, because the compiler is happy and only the linker objects:

:::pitfall A C header that compiles but does not link
The header is valid C and valid C++ — it simply declares the function, and the
declaration means something different in each language. The caller mangles the
name; the library does not.

```sh run
@@NO_GUARD@@
```

```text
@@NO_GUARD_OUT@@
```

Two object files, both correct, and one name that does not match. The caller
emitted `__Z12counter_nextv` and the library defines `_counter_next`. Nothing in
the error mentions `extern "C"`, because the compiler has no idea the two files
were meant to agree — this is the same gap between compiler and linker that
Chapter 54 opened, and it is why the guard is not optional.

:::

The guard has a second job, which is to stop the caller from being able to do
things the C side never promised:

```cpp bad
@@INCOMPLETE@@
```

```text
@@INCOMPLETE_ERR@@
```

An incomplete type cannot be sized, copied, or put on the stack — only pointed
at. That restriction is the mechanism, not a side effect: it is what stops the
caller from embedding a copy of the library's private layout in its own object
file, which is precisely the mistake that makes a version change dangerous.

## Libraries, archives and the ecosystem

Three artifacts ship a C library, and the difference matters at the link line:

| Artifact | How it is built | What the caller needs |
|---|---|---|
| Source, vendored | copied into your tree | the source and a build rule |
| Static archive (`.a`) | `ar rcs lib.a *.o` | the header and the archive |
| Shared library (`.so`/`.dylib`) | `cc -shared` / `cc -dynamiclib` | the header and the library at run time |

A static archive is a bag of object files with an index, and the linker pulls out
only the members that answer a symbol it still needs. The convention is to put
the archive *last* on the link line, after the objects that need it, because a
linker that makes a single pass over its inputs has already gone past the archive
by the time it learns what `main.o` wanted. This machine's linker is more
forgiving than that — `clang++ -o prog libstack.a main.o` links here, which was
measured rather than assumed — but the convention costs nothing and single-pass
linkers are common, so write the archive last. A shared library is resolved at
run time instead, which is why it needs a version number, a search path and a
story about what happens when the installed copy is older than the header you
compiled against.

This machine has `ar`, `nm`, `otool` and `lldb`, and it does not have `cmake`,
`pkg-config`, `vcpkg`, `conan` or `brew` — so the chapter builds its archive by
hand rather than describing a package manager it cannot run. That is worth
saying plainly rather than sketching: a build system you have not run is a claim,
not a demonstration. What generalises from the listing above is the shape, not
the command — a package manager is a program that does `ar rcs` for you and
records which version it did it with.

:::scenario Two libraries, one name
You add a second C library to a project. It builds, the headers are clean, and
the link fails with a duplicate symbol for `init` — a name both libraries export,
because neither has any reason to think the other exists. C has one namespace and
no overloading, so there is no mangling to keep them apart and no way to rename
one without editing it.

:::solution
Two answers, and the choice is about who owns the library. If you can edit it,
give every exported function a library-specific prefix — `png_init`, `zlib_init`
— which is the convention every long-lived C library follows and the reason
`sqlite3_`, `SSL_` and `png_` exist. If you cannot, wrap the offending library
behind your own interface and link it into a static archive of your own, so the
colliding name never appears at your program's link line. What you must not do is
rely on the link order to pick a winner: the symbol that is chosen is the first
definition the linker happens to reach, which is a fact about your build script
rather than about your intent.
:::

## Key takeaways

- **An opaque handle is a `struct` that is declared and never defined.** The
  caller can hold a pointer to it and nothing else, which is what lets the
  library change its layout.
- **The `#ifdef __cplusplus` guard around `extern "C"` is what makes one header
  work in both languages**, and omitting it produces a link error that never
  mentions `extern "C"`.
- **An incomplete type cannot be sized or copied**, which is the restriction that
  protects the caller from embedding the library's layout.
- **Ownership across the boundary belongs in a destructor.** The C library frees
  on request; the C++ wrapper frees on scope exit, including the exit that
  happens by throwing.
- **`ar rcs` builds a static archive, and link order matters**: the archive must
  come after the objects that need it.
- **A private struct can grow without a rebuild; a public function signature
  cannot change without one.** The handle pattern fixes the first problem only.
- **C has one namespace.** Two libraries that both export `init` cannot be linked
  together, which is why exported C names carry a library prefix.

## Practice

- [ ] Wrap a C-style handle in a class whose destructor releases it, and show
      that the release happens on the path that leaves by throwing.
- [ ] Build a static archive by hand with `ar rcs`, list its members with `ar t`,
      and list the symbols it exports with `nm`.
- [ ] Open a handle by hand without a wrapper and let an exception skip the
      release. Count the opens and the closes and report the difference.
- [ ] Compile two C libraries that each define `init` and try to link them
      together. Explain the failure in terms of names rather than in terms of
      libraries.

## Solutions

:::solution Exercise 1

The release moves from a statement into a destructor, and a destructor runs on
every path out of the scope:

```cpp run
@@RAII@@
```

```text
@@RAII_OUT@@
```

The first handle is closed *before* the message is caught — the destructor runs
while the stack is unwinding, which is the whole reason RAII works with
exceptions and a `goto cleanup` does not. The second call takes the normal path
and behaves the same way, so there is one release path rather than two. Note the
deleted copy operations: an owning handle that can be copied can be freed twice,
and the second free is the bug that the wrapper exists to prevent.

:::

:::solution Exercise 2

Two commands do the work and the rest only look at the result. The archive is the
one new artifact:

```sh run
@@BUILD_ARCHIVE@@
```

```text
@@BUILD_ARCHIVE_OUT@@
```

`ar t` lists the members — `tiny.o`, and the `__.SYMDEF SORTED` entry, which is
the index the linker uses. `nm -g` on the archive shows `T _tiny_add`, the same
spelling the C compiler gives any exported function. The archive is not a
program and cannot run: it is a container, and the linker decides which members
of it end up in your executable.

:::

:::solution Exercise 3

The same handle, opened and closed by hand. The bug is a line that is not there:

```cpp run
@@LEAK@@
```

```text
@@LEAK_OUT@@
```

Two handles were opened and one was closed, and the difference is the release
that the throw skipped. Nothing in the program is wrong on the path that
returns normally, which is why this survives testing: the leak is on the path
that only runs when something else already went wrong. That is the argument for
the wrapper in Exercise 1, and it is the reason the wrapper's destructor is
called on the unwinding path — the one place a hand-written `close` at the end
of a function cannot reach.

:::

:::solution Exercise 4

Both libraries are correct, both object files are correct, and the link cannot
choose:

```sh run
@@COLLISION@@
```

```text
@@COLLISION_OUT@@
```

`nm` shows two `T _init` entries, one per object file, with nothing to
distinguish them — no namespace, no parameter types, no return type. C++ gets
away with the same situation because `__Z4initv` and `__Z4initi` are different
strings, which is the entire reason mangling exists and the reason a C library
must prefix its exported names instead.

:::
