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
#include <cstddef>
#include <cstdio>

// The order a beginner writes, which is the order the members are declared in.
struct Naive {
    char tag;
    int id;
    char flag;
    double value;
};

// The same four members, ordered by decreasing alignment. Nothing is lost and
// nothing is renamed; the struct is simply smaller.
struct Ordered {
    double value;
    int id;
    char tag;
    char flag;
};

// A member that is itself a struct is laid out as a unit, so its own padding is
// paid again inside the outer type.
struct Inner {
    char a;
    int b;
};

struct Outer {
    char first;
    Inner inner;
    char last;
};

// Every number this program prints is a fact about the *target ABI*, not about
// the language: the standard fixes the rules, and the ABI picks the alignments.
// Asserting the totals here means a target that lays these out differently
// fails to compile instead of quietly printing numbers this chapter does not
// claim. These hold on LP64 -- 64-bit macOS, Linux and Windows.
static_assert(sizeof(Naive) == 24, "Naive is 24 bytes on LP64");
static_assert(sizeof(Ordered) == 16, "reordering gets it to 16");
static_assert(sizeof(Inner) == 8, "the inner struct carries its own tail padding");
static_assert(sizeof(Outer) == 16, "and the outer one pays for it again");

int main() {
    std::printf("Naive   sizeof=%zu align=%zu\n", sizeof(Naive), alignof(Naive));
    std::printf("  tag   offset=%zu\n", offsetof(Naive, tag));
    std::printf("  id    offset=%zu\n", offsetof(Naive, id));
    std::printf("  flag  offset=%zu\n", offsetof(Naive, flag));
    std::printf("  value offset=%zu\n", offsetof(Naive, value));

    std::printf("Ordered sizeof=%zu align=%zu\n", sizeof(Ordered), alignof(Ordered));
    std::printf("  value offset=%zu\n", offsetof(Ordered, value));
    std::printf("  id    offset=%zu\n", offsetof(Ordered, id));
    std::printf("  tag   offset=%zu\n", offsetof(Ordered, tag));
    std::printf("  flag  offset=%zu\n", offsetof(Ordered, flag));

    // The bytes that hold no member: the gap between one member's end and the
    // next member's start, plus the tail padding that rounds the struct up to a
    // multiple of its alignment.
    const std::size_t members = sizeof(char) + sizeof(int) + sizeof(char) + sizeof(double);
    std::printf("members alone = %zu bytes, Naive carries %zu\n",
                members, sizeof(Naive));
    std::printf("reordering saves %zu bytes\n", sizeof(Naive) - sizeof(Ordered));

    std::printf("Inner   sizeof=%zu align=%zu\n", sizeof(Inner), alignof(Inner));
    std::printf("Outer   sizeof=%zu align=%zu\n", sizeof(Outer), alignof(Outer));
    std::printf("  inner offset=%zu\n", offsetof(Outer, inner));
    std::printf("  last  offset=%zu\n", offsetof(Outer, last));
    return 0;
}
```

```text
Naive   sizeof=24 align=8
  tag   offset=0
  id    offset=4
  flag  offset=8
  value offset=16
Ordered sizeof=16 align=8
  value offset=0
  id    offset=8
  tag   offset=12
  flag  offset=13
members alone = 14 bytes, Naive carries 24
reordering saves 8 bytes
Inner   sizeof=8 align=4
Outer   sizeof=16 align=4
  inner offset=4
  last  offset=12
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
#include <cstddef>
#include <cstdio>
#include <type_traits>

// Two data members and a member function. No virtual anything, so the function
// is not part of the object at all -- it is an ordinary function that takes a
// hidden `this` argument, and the object holds only a and b.
struct Plain {
    int a;
    int b;
    int sum() const { return a + b; }
};

// The same data and the same function, one keyword different.
struct Virtual {
    int a;
    int b;
    virtual int sum() const { return a + b; }
};

// A derived class with no data of its own. It overrides the function, so it
// needs its own entry in the table -- and it needs no space of its own.
struct Derived : Virtual {
    int sum() const override { return a - b; }
};

// Now the derived class adds data. The object grows by the data plus whatever
// padding the alignment demands.
struct DerivedWithData : Virtual {
    int extra;
    int sum() const override { return a + b + extra; }
};

// Two numbers this chapter quotes, asserted so a different ABI fails to build
// instead of printing something the prose does not claim. LP64 throughout.
static_assert(sizeof(Plain) == 8, "two ints, nothing else");
static_assert(sizeof(Virtual) == 16, "a vptr plus the two ints and its padding");
static_assert(sizeof(Derived) == 16, "an override costs the class no space");
static_assert(sizeof(DerivedWithData) == 24, "new data does");

int main() {
    std::printf("Plain            sizeof=%zu\n", sizeof(Plain));
    std::printf("Virtual          sizeof=%zu\n", sizeof(Virtual));
    std::printf("void*            sizeof=%zu\n", sizeof(void *));
    std::printf("one virtual adds %zu bytes\n", sizeof(Virtual) - sizeof(Plain));
    std::printf("Derived          sizeof=%zu\n", sizeof(Derived));
    std::printf("DerivedWithData  sizeof=%zu\n", sizeof(DerivedWithData));

    std::printf("Plain is standard layout:   %s\n",
                std::is_standard_layout<Plain>::value ? "yes" : "no");
    std::printf("Virtual is standard layout: %s\n",
                std::is_standard_layout<Virtual>::value ? "yes" : "no");

    // The observable difference: one call site, two functions, chosen at run
    // time from the object's own table.
    Derived derived;
    derived.a = 7;
    derived.b = 2;

    const Virtual &as_base = derived;
    std::printf("derived.sum()        = %d\n", derived.sum());
    std::printf("as_base.sum()        = %d\n", as_base.sum());

    Virtual plain_base;
    plain_base.a = 7;
    plain_base.b = 2;
    const Virtual &still_base = plain_base;
    std::printf("a real Virtual, same call = %d\n", still_base.sum());
    return 0;
}
```

```text
Plain            sizeof=8
Virtual          sizeof=16
void*            sizeof=8
one virtual adds 8 bytes
Derived          sizeof=16
DerivedWithData  sizeof=24
Plain is standard layout:   yes
Virtual is standard layout: no
derived.sum()        = 5
as_base.sum()        = 5
a real Virtual, same call = 9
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
# A vtable is only written out when a class is actually instantiated, so the
# listing needs something that uses the classes.
cat > shape.cpp <<'EOF'
struct Shape {
    virtual int area() const { return 0; }
    virtual ~Shape() = default;
};

struct Circle : Shape {
    int radius;
    int area() const override { return 3 * radius * radius; }
};

Circle make_circle(int radius) {
    Circle circle;
    circle.radius = radius;
    return circle;
}
EOF

clang++ -std=c++17 -Wall -Wextra -Werror -c -o shape.o shape.cpp

# S is a symbol in a data section: the table itself, not code.
echo "the tables the compiler emitted:"
nm -g shape.o | awk 'NF >= 2 { print $(NF-1), $NF }' \
    | grep -E '__ZTV|__ZTI|__ZTS' | c++filt | sort

# Demangling hides these three behind one name, so they are shown raw.
echo "Circle's destructors, before demangling:"
nm -g shape.o | awk 'NF >= 2 { print $(NF-1), $NF }' | grep '__ZN6CircleD' | sort
```

```text
the tables the compiler emitted:
S typeinfo for Circle
S typeinfo for Shape
S typeinfo name for Circle
S typeinfo name for Shape
S vtable for Circle
S vtable for Shape
U vtable for __cxxabiv1::__class_type_info
U vtable for __cxxabiv1::__si_class_type_info
Circle's destructors, before demangling:
T __ZN6CircleD0Ev
T __ZN6CircleD1Ev
T __ZN6CircleD2Ev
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
#include <cstdio>

// A virtual call inside a constructor does not dispatch. The object's dynamic
// type while a base constructor runs is the base type -- the derived part has
// not been built yet, so calling into it would read memory that does not exist.
struct Base {
    int reported;

    Base() : reported(describe()) {}

    virtual int describe() const { return 1; }

    virtual ~Base() = default;
};

struct Derived : Base {
    int extra;

    Derived() : extra(10) {}

    int describe() const override { return 2 + extra; }
};

int main() {
    Derived derived;

    // What the constructor recorded, and what the same call gives afterwards.
    std::printf("recorded during construction = %d\n", derived.reported);
    std::printf("the same call, afterwards     = %d\n", derived.describe());

    Base *as_base = &derived;
    std::printf("through a base pointer        = %d\n", as_base->describe());
    return 0;
}
```

```text
recorded during construction = 1
the same call, afterwards     = 12
through a base pointer        = 12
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
/* ===== shapes.hpp ===== */
#ifndef SHAPES_HPP
#define SHAPES_HPP

namespace geo {

// Three functions, one name. The parameter list is what tells them apart, and
// the compiler has to encode that difference somewhere the linker can see,
// because a linker knows nothing about types.
int area(int side);
int area(int width, int height);
double area(double radius);

struct Point {
    int x;
    int y;
};

int manhattan(const Point &point);

}  // namespace geo

#endif

/* ===== shapes.cpp ===== */
#include "shapes.hpp"

namespace geo {

int area(int side) { return side * side; }

int area(int width, int height) { return width * height; }

double area(double radius) { return 3.141592653589793 * radius * radius; }

int manhattan(const Point &point) {
    return (point.x < 0 ? -point.x : point.x) + (point.y < 0 ? -point.y : point.y);
}

}  // namespace geo

/* ===== main.cpp ===== */
#include <cstdio>

#include "shapes.hpp"

int main() {
    const geo::Point corner{-3, 4};

    std::printf("area(5)      = %d\n", geo::area(5));
    std::printf("area(3, 4)   = %d\n", geo::area(3, 4));
    std::printf("area(2.0)    = %.2f\n", geo::area(2.0));
    std::printf("manhattan    = %d\n", geo::manhattan(corner));
    return 0;
}
```

```text
area(5)      = 25
area(3, 4)   = 12
area(2.0)    = 12.57
manhattan    = 7
```

Three functions share the name `area`, and the compiler cannot tell which is
which by name alone. It encodes the parameter types instead:

```sh run-project
clang++ -std=c++17 -Wall -Wextra -Werror -c -o shapes.o shapes.cpp
clang++ -std=c++17 -Wall -Wextra -Werror -c -o main.o main.cpp

# Raw: exactly the strings the linker is given to match.
echo "shapes.o, as the linker sees it:"
nm -g shapes.o | awk 'NF >= 2 { print $(NF-1), $NF }' | sort

# The same list, put back into the language it was written in.
echo "and the same names, demangled:"
nm -g shapes.o | awk 'NF >= 2 { print $(NF-1), $NF }' | c++filt | sort
```

```text
shapes.o, as the linker sees it:
T __ZN3geo4areaEd
T __ZN3geo4areaEi
T __ZN3geo4areaEii
T __ZN3geo9manhattanERKNS_5PointE
and the same names, demangled:
T geo::area(double)
T geo::area(int)
T geo::area(int, int)
T geo::manhattan(geo::Point const&)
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
/* ===== square.h ===== */
#ifndef SQUARE_H
#define SQUARE_H

/* A C header. No namespaces, no classes, no overloading -- this is the shape a
   C++ program has to adopt at the boundary, and it is not a limitation the
   linker imposes. It is what C is. */
int c_square(int x);

#endif

/* ===== square.c ===== */
#include "square.h"

int c_square(int x) {
    return x * x;
}

/* ===== main.cpp ===== */
#include <cstdio>

// `extern "C"` changes one thing and one thing only: the name the compiler
// writes into the object file. It does not change the calling convention of a
// function the compiler can already see, and it does not make C++ code
// C-compatible -- it just stops the mangling, so the reference here matches the
// definition the C compiler emitted.
extern "C" int c_square(int x);

// The same body, without C linkage, for comparison. Only the symbol differs.
int cpp_square(int x) {
    return x * x;
}

int main() {
    std::printf("c_square(7)   = %d\n", c_square(7));
    std::printf("cpp_square(7) = %d\n", cpp_square(7));
    return 0;
}

/* ===== Makefile ===== */
# Two languages, two compilers, one program. This is the whole of C/C++
# interop: the C file goes to the C compiler and the C++ files go to the C++
# compiler, and the two meet at the linker -- which is the only place that
# can join them, because neither compiler knows the other exists.
CC       = clang
CXX      = clang++
CFLAGS   = -std=c17 -Wall -Wextra -Werror
CXXFLAGS = -std=c++17 -Wall -Wextra -Werror

prog: main.o square.o
	$(CXX) -o prog main.o square.o

main.o: main.cpp
	$(CXX) $(CXXFLAGS) -c -o main.o main.cpp

square.o: square.c square.h
	$(CC) $(CFLAGS) -c -o square.o square.c

.PHONY: clean
clean:
	rm -f prog *.o
```

```text
c_square(7)   = 49
cpp_square(7) = 49
```

One `Makefile`, two compilers, one program. The `.c` file goes to `clang` and the
`.cpp` files go to `clang++`, and neither compiler knows the other exists — the
linker is the only place they meet. The object files say exactly what happened:

```sh run-project
echo "square.o, compiled by clang:"
nm -g square.o | awk 'NF >= 2 { print $(NF-1), $NF }' | sort

echo "main.o, compiled by clang++:"
nm -g main.o | awk 'NF >= 2 { print $(NF-1), $NF }' | sort
```

```text
square.o, compiled by clang:
T _c_square
main.o, compiled by clang++:
T __Z10cpp_squarei
T _main
U _c_square
U _printf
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
// C has one name per function, so it has no way to tell two of them apart. C++
// language linkage is what makes overloading possible, and asking for C linkage
// gives that up -- the compiler says so at the declaration, not at the call.
extern "C" int measure(int x);
extern "C" double measure(double x);

int main() {
    return 0;
}
```

```text
conflicting types for 'measure'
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
/* ===== v1/config.hpp ===== */
#ifndef CONFIG_HPP
#define CONFIG_HPP

// Version 1 of a header-only "library". There is no .so and no .a here, so
// there is no binary to update and nothing named in a build script to bump.
// Everything below is baked into whichever object file included it.
struct Config {
    int id;
    int flags;
};

// Defined in writer.cpp, which is compiled against this version.
int writer_config_size();
void consume(Config config);

#endif

/* ===== v2/config.hpp ===== */
#ifndef CONFIG_HPP
#define CONFIG_HPP

// Version 2 of the same header, with one field widened. Nothing was renamed and
// nothing was removed, so a reader who only looks at the field names sees a
// compatible change.
struct Config {
    int id;
    long long flags;
};

int writer_config_size();
int reader_config_size();
void consume(Config config);

#endif

/* ===== writer.cpp ===== */
// Compiled with -Iv1: this translation unit believes Config is two ints.
#include "config.hpp"

int writer_config_size() {
    return static_cast<int>(sizeof(Config));
}

// Never called by this program. It exists so that the symbol is defined, and so
// that reader.o can hold a reference to it.
void consume(Config config) {
    (void)config;
}

/* ===== reader.cpp ===== */
// Compiled with -Iv2: this translation unit believes Config is an int and a
// long long. It never calls consume -- taking the address is enough to make the
// linker resolve the name, and the name is identical in both object files.
#include "config.hpp"

int reader_config_size() {
    return static_cast<int>(sizeof(Config));
}

void (*consume_ref)(Config) = &consume;

/* ===== main.cpp ===== */
#include <cstdio>

#include "config.hpp"

int main() {
    const int here = static_cast<int>(sizeof(Config));
    const int there = writer_config_size();

    std::printf("sizeof(Config) in main.o   = %d\n", here);
    std::printf("sizeof(Config) in writer.o = %d\n", there);
    std::printf("reader.o reports           = %d\n", reader_config_size());
    std::printf("the translation units agree: %s\n", here == there ? "yes" : "no");
    return 0;
}

/* ===== Makefile ===== */
# One header-only library, two versions of it, and three object files that do
# not agree about what a Config is. Read what this build does NOT do: it does
# not fail. There is no version number to compare, no symbol that differs, and
# nothing for the linker to notice.
CXX      = clang++
CXXFLAGS = -std=c++17 -Wall -Wextra -Werror

prog: main.o reader.o writer.o
	$(CXX) -o prog main.o reader.o writer.o

# These two are compiled against version 2.
main.o: main.cpp v2/config.hpp
	$(CXX) $(CXXFLAGS) -Iv2 -c -o main.o main.cpp

reader.o: reader.cpp v2/config.hpp
	$(CXX) $(CXXFLAGS) -Iv2 -c -o reader.o reader.cpp

# And this one against version 1, because nobody rebuilt it.
writer.o: writer.cpp v1/config.hpp
	$(CXX) $(CXXFLAGS) -Iv1 -c -o writer.o writer.cpp

.PHONY: clean
clean:
	rm -f prog *.o
```

```text
sizeof(Config) in main.o   = 16
sizeof(Config) in writer.o = 8
reader.o reports           = 16
the translation units agree: no
```

Read what the build did. It compiled every file cleanly under `-Wall -Wextra
-Werror`. It linked. It produced a program. And `sizeof(Config)` is 16 in two of
the object files and 8 in the third, because `writer.cpp` was compiled against
`v1/config.hpp` and nobody rebuilt it. The symbol table shows why the linker had
nothing to say:

```sh run-project
# The build the Makefile does not do: the same sources, this time with the
# sanitizers on. Rebuilding every object file is the point -- a mismatch between
# translation units is invisible to a tool that only ever sees one at a time.
clang++ -std=c++17 -Wall -Wextra -Werror -fsanitize=address,undefined -Iv2 -c -o main.o main.cpp
clang++ -std=c++17 -Wall -Wextra -Werror -fsanitize=address,undefined -Iv2 -c -o reader.o reader.cpp
clang++ -std=c++17 -Wall -Wextra -Werror -fsanitize=address,undefined -Iv1 -c -o writer.o writer.cpp
clang++ -fsanitize=address,undefined -o prog main.o reader.o writer.o

./prog

# The verdict is computed from the run, not asserted: a report goes to stderr,
# and a `text` fence only sees stdout, so the script has to look for itself.
if ./prog 2>&1 | grep -qE 'AddressSanitizer|runtime error'; then
    echo "the sanitizer reported something"
else
    echo "the sanitizer reported nothing"
fi
```

```text
sizeof(Config) in main.o   = 16
sizeof(Config) in writer.o = 8
reader.o reports           = 16
the translation units agree: no
the sanitizer reported nothing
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
#include <cstddef>
#include <cstdio>

// The order a protocol documents its fields in, which is the order a reader
// writes them in.
struct Packet {
    char kind;
    double timestamp;
    short length;
};

// The same three fields, ordered by decreasing alignment. A wire format does
// not care about the in-memory layout; a struct does.
struct OrderedPacket {
    double timestamp;
    short length;
    char kind;
};

static_assert(sizeof(Packet) == 24, "LP64");
static_assert(sizeof(OrderedPacket) == 16, "LP64");

int main() {
    std::printf("Packet        sizeof=%zu align=%zu\n", sizeof(Packet), alignof(Packet));
    std::printf("  kind        offset=%zu\n", offsetof(Packet, kind));
    std::printf("  timestamp   offset=%zu\n", offsetof(Packet, timestamp));
    std::printf("  length      offset=%zu\n", offsetof(Packet, length));

    std::printf("OrderedPacket sizeof=%zu align=%zu\n",
                sizeof(OrderedPacket), alignof(OrderedPacket));
    std::printf("  timestamp   offset=%zu\n", offsetof(OrderedPacket, timestamp));
    std::printf("  length      offset=%zu\n", offsetof(OrderedPacket, length));
    std::printf("  kind        offset=%zu\n", offsetof(OrderedPacket, kind));

    const std::size_t members = sizeof(char) + sizeof(double) + sizeof(short);
    std::printf("members alone = %zu bytes, Packet carries %zu\n",
                members, sizeof(Packet));
    std::printf("reordering saves %zu bytes per packet\n",
                sizeof(Packet) - sizeof(OrderedPacket));
    return 0;
}
```

```text
Packet        sizeof=24 align=8
  kind        offset=0
  timestamp   offset=8
  length      offset=16
OrderedPacket sizeof=16 align=8
  timestamp   offset=0
  length      offset=8
  kind        offset=10
members alone = 11 bytes, Packet carries 24
reordering saves 8 bytes per packet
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
#include <cstddef>
#include <cstdio>

struct PlainBase {
    int id;
    ~PlainBase() { std::printf("  PlainBase destroyed\n"); }
};

struct VirtualBase {
    int id;
    virtual ~VirtualBase() { std::printf("  VirtualBase destroyed\n"); }
};

struct VirtualDerived : VirtualBase {
    ~VirtualDerived() override { std::printf("  VirtualDerived destroyed\n"); }
};

static_assert(sizeof(PlainBase) == 4, "an int, and no table to point at");
static_assert(sizeof(VirtualBase) == 16, "a vptr, the int, and its padding");

int main() {
    std::printf("PlainBase   sizeof=%zu\n", sizeof(PlainBase));
    std::printf("VirtualBase sizeof=%zu\n", sizeof(VirtualBase));

    // Both destructors run, in the order the objects were built reversed --
    // because the destructor is virtual and the call is made through the base.
    std::printf("deleting a derived object through its base pointer:\n");
    VirtualBase *pointer = new VirtualDerived();
    delete pointer;
    return 0;
}
```

```text
PlainBase   sizeof=4
VirtualBase sizeof=16
deleting a derived object through its base pointer:
  VirtualDerived destroyed
  VirtualBase destroyed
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
cat > greet.cpp <<'EOF'
#include <cstdio>

// C linkage: the compiler writes the name exactly as spelled.
extern "C" void greet(const char *who) {
    std::printf("hello, %s\n", who);
}

// C++ linkage, same signature, different symbol.
void greet(const char *who, int times) {
    for (int i = 0; i < times; ++i) {
        std::printf("hello, %s\n", who);
    }
}
EOF

clang++ -std=c++17 -Wall -Wextra -Werror -c -o greet.o greet.cpp

nm -g greet.o | awk 'NF >= 2 { print $(NF-1), $NF }' | sort
```

```text
T __Z5greetPKci
T _greet
U _printf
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
cat > shapes.cpp <<'EOF'
namespace geo {

struct Point {
    int x;
    int y;
};

int manhattan(const Point &point) {
    return point.x + point.y;
}

}  // namespace geo
EOF

clang++ -std=c++17 -Wall -Wextra -Werror -c -o shapes.o shapes.cpp

# The name derived by hand: _Z, the length of each name followed by the name,
# then R for a reference, K for const, N S_ for "the enclosing namespace".
expected='__ZN3geo9manhattanERKNS_5PointE'
actual=$(nm -g shapes.o | awk 'NF >= 2 { print $NF }' | grep manhattan)

echo "written by hand:    $expected"
echo "emitted by clang++: $actual"
if [ "$expected" = "$actual" ]; then
    echo "they match"
else
    echo "they do not match"
fi
```

```text
written by hand:    __ZN3geo9manhattanERKNS_5PointE
emitted by clang++: __ZN3geo9manhattanERKNS_5PointE
they match
```

The `NS_` substitution is the part worth remembering: the ABI is compressing, not
describing. A longer name is not a more informative one.

:::
