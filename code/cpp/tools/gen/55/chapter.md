---
chapter: 55
part: 7
title: The Object Model, the ABI and the Linker
summary: See what a class costs in bytes, what one `virtual` keyword adds to every object of that class, how a compiler turns `geo::area(int)` into a linker symbol, how `extern "C"` bridges to C, and why an ABI break — including one in a header-only library — is a promise the toolchain has no way to keep.
minutes: 85
tags: [object-model, abi, linker, name-mangling, vtable, extern-c, padding, interop]
---

Chapter 54 showed that the compiler and the linker have different views of your
code. This chapter is about the thing they disagree about: the **object**, and
the **ABI** — the application binary interface — that says how one is laid out
and how its functions are called. None of it is visible in the source, which is
why it is worth measuring. Two structs that look equivalent can differ by eight
bytes each; one keyword can add a word to every instance of a class; a function
you can call by name has a different name in the object file. And a change that
keeps every line of source compiling can still break every binary built against
the old version, with no diagnostic anywhere.

## What a class actually costs in memory

A struct is a sequence of members, and the compiler is not allowed to reorder
them. It *is* allowed to leave gaps, because each member has to start at an
address the hardware can access efficiently — `int` at a multiple of 4, `double`
at a multiple of 8 on the targets this book uses. Those gaps are **padding**, and
`offsetof` reports where each member really sits:

```cpp run
@@LAYOUT@@
```

```text
@@LAYOUT_OUT@@
```

Three things in that output are worth reading carefully. `Naive` holds four
members worth 14 bytes and occupies 24, so 10 bytes of every instance are
padding. The members are at offsets 0, 4, 8 and 16 — note that `value` cannot
start at 12, because a `double` must be 8-aligned, so 4 bytes are skipped before
it. And `Ordered` holds the same four members in 16 bytes, because ordering them
by decreasing alignment removes every interior gap except the ones the alignment
rules require.

The last measurement is the one that surprises people: `Inner` is 8 bytes for a
`char` and an `int`, and `Outer` pays for that padding *again* when it embeds
one. A struct is laid out as a unit, so its tail padding is not available to the
outer type's next member.

**Reordering members is free and shrinking them is not.** Change a field's type
and you change the layout; change the *order* and you change the layout too. Both
are fine inside one program and both are an ABI break across two.

## What one `virtual` keyword adds to every object

A non-virtual member function is not part of the object at all. It is an ordinary
function with a hidden first argument, and the object holds only its data:

```cpp run
@@VTABLE@@
```

```text
@@VTABLE_OUT@@
```

`Plain` is 8 bytes for two `int`s; `Virtual` is 16, and the difference is exactly
`sizeof(void *)`. That word is the **vptr** — a pointer to the class's virtual
function table — and it is added to *every instance of every class that has a
virtual function*, including `Derived`, which adds no data of its own. Adding
one `virtual` to a base class changes the size of every object in the hierarchy,
and that is an ABI break for everything built against the old header.

The table itself is a real symbol in the object file, not a compiler-internal
fiction:

```sh run
@@VTABLE_NM@@
```

```text
@@VTABLE_NM_OUT@@
```

`S` is a symbol in a data section — the table is data, an array of function
pointers, and `nm` names it `vtable for Circle`. Next to it are `typeinfo for`
and `typeinfo name for`, which are what `dynamic_cast` and `typeid` consult; a
class with virtual functions pays for those too. The last three lines are the
same destructor under three names, and demangling hides that: `D0` is the
deleting destructor, `D1` the complete-object one and `D2` the base-object one.
They exist because destroying an object through a base pointer has to do two
jobs at once — run the destructor and free the right amount of memory — and the
compiler will not guess which one a call site wants.

:::pitfall A virtual call inside a constructor does not dispatch

A constructor that calls a virtual function is the mistake that looks like it
works, because it compiles, runs, and returns a plausible number.

```cpp run
@@CTOR@@
```

```text
@@CTOR_OUT@@
```

The constructor recorded `1`, the value `Base::describe` returns, even though the
object being built is a `Derived`. While a base constructor runs, the object's
dynamic type *is* the base type: the derived part has not been built yet, so a
call into it would read memory that does not exist. The same rule applies in a
destructor, in the other direction. If a base class needs to call an override,
give it a separate `init()` that the derived class calls after construction —
never call a virtual from a constructor and expect the most-derived override.

:::

## Names in a flat namespace

The linker has one namespace and no types. It matches strings. So every
overload, every namespace and every parameter type has to be encoded into the
symbol name — a process called **mangling**, and one that every C++ compiler on
this platform does the same way, because they all implement the Itanium C++ ABI:

```cpp run-files
@@MANGLE@@
```

```text
@@MANGLE_OUT@@
```

Three functions share the name `area`, and the compiler cannot tell which is
which by name alone. It encodes the parameter types instead:

```sh run-project
@@MANGLE_NM@@
```

```text
@@MANGLE_NM_OUT@@
```

Read `__ZN3geo9manhattanERKNS_5PointE` from left to right. `_Z` says "this is a
mangled name". `N3geo9manhattanE` is a nested name: the digit before each
identifier is its length, so `3geo` is `geo` and `9manhattan` is `manhattan`.
`RK` is a reference to something const. `NS_` is a substitution — "the enclosing
namespace again" — which is how the ABI avoids writing `geo` twice. `5PointE`
closes the nested name.

You will almost never write one of these, and you should not need to. But you
will read one in a build log, and the two facts that matter are that the symbol
in the object file is not the name you typed, and that a linker error demangles
it back — which is why Chapter 54's `"square(int)", referenced from:` names a
function, not a string.

### Calling C from C++

C has no overloading, so it needs none of this: a C function's symbol is its own
name. `extern "C"` tells the C++ compiler to stop mangling, and that single
change is the entire bridge between the two languages:

```cpp make-files
@@EXTERNC@@
```

```text
@@EXTERNC_OUT@@
```

One `Makefile`, two compilers, one program. The `.c` file goes to `clang` and the
`.cpp` files go to `clang++`, and neither compiler knows the other exists — the
linker is the only place they meet. The object files say exactly what happened:

```sh run-project
@@EXTERNC_NM@@
```

```text
@@EXTERNC_NM_OUT@@
```

`square.o` defines `_c_square` — one underscore, the name as written, because the
C compiler never heard of mangling. `main.o` defines `__Z10cpp_squarei` for the
function with C++ linkage and refers to `_c_square` for the one with C linkage.
If you forget the `extern "C"` on the declaration in `main.cpp`, the compiler
writes `__Z8c_squarei`, the linker finds no such symbol, and you get an
undefined-symbol error naming a function you can see in your own source.

Two rules follow. A C header included from C++ has to be C *syntax* —
`namespace` and overloading are not available — so the usual arrangement is a
plain C header, plus `extern "C"` guarded by `#ifdef __cplusplus` so the same
file works in both languages. And `extern "C"` cannot be overloaded:

```cpp bad
@@CLINKAGE@@
```

```text
@@CLINKAGE_ERR@@
```

The compiler rejects this at the declaration, because C linkage *means* "one
name, one function" — there is no mangled name left to tell the two apart.

:::scenario A library upgrade breaks a binary that still compiles
You maintain `libconfig`, a header-only C++ library. Version 2 widens a field in
`Config` from `int` to `long long`. Every downstream project rebuilds cleanly and
the release notes say "compatible". One team, however, ships a prebuilt plugin
compiled against version 1 and loads it into a host built against version 2. The
host hands the plugin a `Config`; the plugin reads a field from an offset the host
never wrote. Nothing fails to compile, nothing fails to link, and no sanitizer
says a word.

:::solution
The mistake is treating "header-only" as "no ABI". A header-only library has no
`.so` to version, but it has a layout, and the layout is compiled into every
object file that included the header. The fix is to make the boundary
version-aware: export the size and an explicit version number from the library,
have the host check both before handing anything across, and bump the version
whenever a public type's layout changes. The next section measures why nothing
else catches this.
:::

## An ABI break is a promise broken silently

Here is the version 1 header and the version 2 header of a small library, and
three translation units that disagree about it:

```cpp make-files
@@ABI@@
```

```text
@@ABI_OUT@@
```

Read what the build did. It compiled every file cleanly under `-Wall -Wextra
-Werror`. It linked. It produced a program. And `sizeof(Config)` is 16 in two of
the object files and 8 in the third, because `writer.cpp` was compiled against
`v1/config.hpp` and nobody rebuilt it. The symbol table shows why the linker had
nothing to say:

```sh run-project
@@ABI_NM@@
```

```text
@@ABI_NM_OUT@@
```

`writer.o` defines `__Z7consume6Config`; `reader.o` refers to
`__Z7consume6Config`. Same string, so the linker's job — match the strings — is
done. The name encodes `consume` and `Config`, and nothing about `Config`'s
size. **A mangled name is a name, not a type.** No amount of linker
sophistication can recover the layout from it.

The sanitizers do not catch it either, and the script above asks them rather
than assuming: it rebuilds all three object files with `-fsanitize=address,
undefined`, runs the result, and reports that no report came back. That is
correct behaviour on their part. ASan and UBSan watch memory that a single
translation unit allocates and touches; a disagreement about a struct's size is
a disagreement between two translation units, and neither tool is allowed to
invent a rule that says which one is right.

:::danger Why a header-only library is not immune
The usual argument is "there is no `.so`, so there is no ABI to break". The
argument is wrong, and the listing above is the proof. What makes a library's ABI
is not the artifact it ships but the *interface* compiled into its users: the
size and alignment of every public type, the layout of every public struct, the
order of a virtual table, and the calling convention of every exported function.
A header-only library puts all of those into each user's object files at compile
time — which makes its ABI *harder* to see, not absent. The version number you
must bump lives in the header, and the rebuild you must demand is of everything
that included it.
:::

## Key takeaways

- **Padding is real.** A struct's size is not the sum of its members, and
  reordering members by decreasing alignment is free. `offsetof` is how you see
  where a member actually sits.
- **A nested struct's tail padding is paid for again** by the type that embeds
  it.
- **One `virtual` adds a vptr to every object of the class and its descendants** —
  `sizeof(void *)` per instance, whether or not the class adds data.
- **A vtable is a symbol**, `vtable for X`, alongside `typeinfo for X`. A class
  with virtual functions pays for both, and for three destructor variants.
- **A virtual call in a constructor or destructor does not dispatch** to the most
  derived override, because that part of the object does not exist yet.
- **Mangled names encode names and parameter types, never layouts.** `nm` prints
  the mangled form; `c++filt` puts it back into C++.
- **`extern "C"` changes the symbol and nothing else** — it is the whole of the
  C/C++ bridge, and it removes overloading.
- **An ABI break is undiagnosed by construction**: the compiler sees one
  translation unit, the linker sees names, and the sanitizers see neither.

## Practice

- [ ] Measure `struct Packet { char kind; double timestamp; short length; };`
      with `sizeof` and `offsetof`, then reorder the members and measure again.
      Say how many bytes per instance the reordering saves.
- [ ] Compare a class with a virtual destructor against one without. Report both
      sizes, and show what the extra word buys by deleting a derived object
      through a base pointer.
- [ ] Write a function with `extern "C"` and an overloaded one beside it in the
      same file, compile to an object file, and list both symbols with `nm`.
      Explain why one is mangled and the other is not.
- [ ] Derive the mangled name of `geo::manhattan(const geo::Point &)` by hand
      from the rules above, then compile the function and compare your name with
      the one the compiler emitted.

## Solutions

:::solution Exercise 1

The declaration order is the protocol's order, and it is the expensive one:

```cpp run
@@PACKET@@
```

```text
@@PACKET_OUT@@
```

`Packet` is 24 bytes for 11 bytes of members: 7 bytes of padding after `kind`
so that `timestamp` can be 8-aligned, then 6 more at the end so the struct's own
size is a multiple of its alignment — `length` ends at byte 18, and 24 is the
next multiple of 8. Ordering the members by decreasing alignment puts
`timestamp` first, and the remaining two members fit in the bytes after it —
16 bytes, and no interior gap at all. On a program that sends a million packets
a second, that is 8 MB a second of padding.

:::

:::solution Exercise 2

The destructor is the function that most needs to be virtual, because `delete`
through a base pointer is the one place the wrong destructor frees the wrong
amount of memory:

```cpp run
@@DTOR@@
```

```text
@@DTOR_OUT@@
```

`VirtualBase` is 16 bytes against `PlainBase`'s 4, and the difference is the vptr
plus the padding its 8-byte alignment forces. What the word buys is the last two
lines: `VirtualDerived`'s destructor ran before `VirtualBase`'s, in that order,
because `delete pointer` consulted the object's table instead of the static type
of `pointer`. Had the destructor not been virtual, only `~VirtualBase` would
have run and the derived object's members would have been left unbuilt.

:::

:::solution Exercise 3

One file, two functions with the same name, and only one of them is mangled:

```sh run
@@EXTERNC_SYM@@
```

```text
@@EXTERNC_SYM_OUT@@
```

`greet` with C linkage became `_greet` — the name exactly as written, plus the
platform's leading underscore. The overloaded one became `__Z5greetPKci`: `_Z`,
then `5greet`, then `PKc` for a pointer to const `char`, then `i` for `int`. The
linker can now tell them apart, which is precisely what C linkage forbids, and
which is why `extern "C"` and overloading cannot be combined.

:::

:::solution Exercise 4

Read the name as segments, left to right:

- `_Z` — a mangled name begins.
- `N ... E` — everything between is one nested name, with the pieces in order.
- `3geo` — the identifier `geo`, three characters long.
- `9manhattan` — the identifier `manhattan`, nine characters.
- `RK` — a reference to something `const`.
- `NS_` — a substitution for the enclosing namespace, so `geo` is not written
  twice.
- `5Point` — the identifier `Point`, five characters.

Put together that is `__ZN3geo9manhattanERKNS_5PointE`, and the compiler agrees:

```sh run
@@MANGLE_HAND@@
```

```text
@@MANGLE_HAND_OUT@@
```

The `NS_` substitution is the part worth remembering: the ABI is compressing, not
describing. A longer name is not a more informative one.

:::
