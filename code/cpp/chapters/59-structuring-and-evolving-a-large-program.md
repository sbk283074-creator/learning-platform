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
/* ===== core/domain.hpp ===== */
#ifndef CORE_DOMAIN_HPP
#define CORE_DOMAIN_HPP

#include <string>
#include <vector>

// The innermost layer. It knows what a reading is and how to summarise one.
// It includes nothing from storage/ or app/, and that is not a style choice --
// the two blocks after this listing compile a check that fails if it ever does.
namespace core {

struct Reading {
    std::string sensor;
    int value = 0;
};

struct Summary {
    int count = 0;
    int total = 0;
    int peak = 0;
};

Summary summarise(const std::vector<Reading> &readings);

}  // namespace core

#endif

/* ===== core/domain.cpp ===== */
#include "core/domain.hpp"

namespace core {

Summary summarise(const std::vector<Reading> &readings) {
    Summary summary;
    summary.count = static_cast<int>(readings.size());
    for (const Reading &reading : readings) {
        summary.total += reading.value;
        if (reading.value > summary.peak) {
            summary.peak = reading.value;
        }
    }
    return summary;
}

}  // namespace core

/* ===== storage/store.hpp ===== */
#ifndef STORAGE_STORE_HPP
#define STORAGE_STORE_HPP

#include <vector>

#include "core/domain.hpp"

// The middle layer. It depends on core and is depended on by app/. Read the
// direction of every include in this project: the arrows all point inwards,
// towards core, and core points at nothing.
//
// The interface is abstract on purpose. app/ is written against this type and
// never against memory_store.hpp, which is what makes the seam in the last
// section of this chapter possible: the application cannot tell a real store
// from a test double, because it never named either one.
namespace storage {

struct ReadingStore {
    virtual ~ReadingStore() = default;
    virtual std::vector<core::Reading> all() const = 0;
};

}  // namespace storage

#endif

/* ===== storage/memory_store.hpp ===== */
#ifndef STORAGE_MEMORY_STORE_HPP
#define STORAGE_MEMORY_STORE_HPP

#include <vector>

#include "storage/store.hpp"

// One implementation of the interface. A file-backed or network-backed store
// would live beside this one and change nothing above it.
namespace storage {

class MemoryStore : public ReadingStore {
public:
    void add(core::Reading reading);

    std::vector<core::Reading> all() const override;

private:
    std::vector<core::Reading> readings_;
};

}  // namespace storage

#endif

/* ===== storage/memory_store.cpp ===== */
#include "storage/memory_store.hpp"

#include <utility>

namespace storage {

void MemoryStore::add(core::Reading reading) {
    readings_.push_back(std::move(reading));
}

std::vector<core::Reading> MemoryStore::all() const { return readings_; }

}  // namespace storage

/* ===== app/report.hpp ===== */
#ifndef APP_REPORT_HPP
#define APP_REPORT_HPP

#include <string>

#include "storage/store.hpp"

// The outer layer. It includes storage/ and core/, and nothing includes it.
namespace app {

std::string render(const storage::ReadingStore &store);

}  // namespace app

#endif

/* ===== app/report.cpp ===== */
#include "app/report.hpp"

#include <cstdio>

#include "core/domain.hpp"

namespace app {

std::string render(const storage::ReadingStore &store) {
    const core::Summary summary = core::summarise(store.all());

    char buffer[128];
    std::snprintf(buffer, sizeof(buffer), "%d readings, total %d, peak %d",
                  summary.count, summary.total, summary.peak);
    return std::string(buffer);
}

}  // namespace app

/* ===== app/main.cpp ===== */
#include <cstdio>

#include "app/report.hpp"
#include "storage/memory_store.hpp"

// main is the only place that names a concrete store. Every other file above it
// talks to the interface, which is why swapping the store is a change to this
// function and to nothing else.
int main() {
    storage::MemoryStore store;
    store.add({"roof", 12});
    store.add({"roof", 19});
    store.add({"cellar", 7});

    std::printf("%s\n", app::render(store).c_str());
    return 0;
}

/* ===== Makefile.naive ===== */
CXX       = clang++
CXXFLAGS ?= -std=c++17 -Wall -Wextra -Werror -I.

OBJS = core/domain.o storage/memory_store.o app/report.o app/main.o

prog: $(OBJS)
	$(CXX) $(CXXFLAGS) -o $@ $(OBJS)

%.o: %.cpp
	$(CXX) $(CXXFLAGS) -c $< -o $@

clean:
	rm -f $(OBJS) prog

.PHONY: clean

/* ===== Makefile ===== */
CXX       = clang++
CXXFLAGS ?= -std=c++17 -Wall -Wextra -Werror -I.
DEPFLAGS  = -MMD -MP

OBJS = core/domain.o storage/memory_store.o app/report.o app/main.o
DEPS = $(OBJS:.o=.d)

prog: $(OBJS)
	$(CXX) $(CXXFLAGS) -o $@ $(OBJS)

%.o: %.cpp
	$(CXX) $(CXXFLAGS) $(DEPFLAGS) -c $< -o $@

clean:
	rm -f $(OBJS) $(DEPS) prog

-include $(DEPS)

.PHONY: clean
```

```text
3 readings, total 38, peak 19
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
#!/bin/sh
# The program, and a census of what it is built from.
./prog
echo "--- translation units per layer ---"
for layer in core storage app; do
    printf '%-8s %s\n' "$layer" "$(ls "$layer"/*.cpp | wc -l | tr -d ' ')"
done
```

```text
3 readings, total 38, peak 19
--- translation units per layer ---
core     1
storage  1
app      2
```

```sh run-project
#!/bin/sh
# The dependency direction, asked of the preprocessor rather than of the author.
#
# `-MM` prints the *transitive* set of files a translation unit needs, so a
# violation one hop away shows up here even though the source file that caused
# it looks clean. clang always names the SDK settings file it read; that is a
# fact about this installation and not about the program, so it is not counted.
echo "layer      storage headers reachable"
for f in core/domain.cpp storage/memory_store.cpp app/report.cpp; do
    deps=$(clang++ -std=c++17 -I. -MM "$f" | tr '\\\n' ' ' | tr -s ' ')
    n=$(printf '%s\n' "$deps" | tr ' ' '\n' | grep -c '^storage/.*\.hpp$')
    printf '%-10s %s\n' "$(dirname "$f")" "$n"
done
# The composition root is measured last and named for itself. It is the one file
# whose job is to name a concrete store, so its count is the exception and not
# the rule -- and it is why the three rows above stop where they do.
deps=$(clang++ -std=c++17 -I. -MM app/main.cpp | tr '\\\n' ' ' | tr -s ' ')
n=$(printf '%s\n' "$deps" | tr ' ' '\n' | grep -c '^storage/.*\.hpp$')
printf '%-10s %s\n' "main" "$n"
```

```text
layer      storage headers reachable
core       0
storage    2
app        1
main       2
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
#!/bin/sh
# The check from the previous block, run against a core that has been given one
# bad include. Nothing above core changes and the program still builds -- only
# the direction is broken, which is why it needs a check rather than a careful
# reviewer. Appending the include is this script playing the part of the commit
# that would have done it.
printf '\n#include "storage/memory_store.hpp"\n' >> core/domain.cpp
n=$(clang++ -std=c++17 -I. -MM core/domain.cpp | tr '\\\n' ' ' | tr -s ' ' \
    | tr ' ' '\n' | grep -c '^storage/.*\.hpp$')
printf 'core/domain.cpp now reaches %s storage headers\n' "$n"
make clean >/dev/null
if make >/dev/null 2>&1; then
    echo "and the program still builds:"
    ./prog
fi
```

```text
core/domain.cpp now reaches 2 storage headers
and the program still builds:
3 readings, total 38, peak 19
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
#!/bin/sh
# A header edit, and what the build does about it.
#
# `make -n` prints the commands make *would* run without running them, so the
# answer is a number rather than a stopwatch reading. The naive Makefile knows
# that each object file comes from a source file. It has never been told that
# the source file includes a header.
cp Makefile.naive Makefile
make clean >/dev/null
make >/dev/null
echo "build is up to date; now edit one header"
# The sleep is not decoration. make rebuilds a target when its prerequisite is
# *strictly* newer, and a build followed immediately by a touch can land both in
# the same clock tick -- which would make this transcript depend on how fast the
# machine happened to be. One second makes the edit unambiguously later.
sleep 1
touch core/domain.hpp
make -n
```

```text
build is up to date; now edit one header
make: `prog' is up to date.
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
#!/bin/sh
# The same edit, against the Makefile that records what each object file
# actually depends on. -MMD writes a .d file beside each .o, and -include reads
# them back on the next run, so make finally knows about the header.
make clean >/dev/null
make >/dev/null
echo "build is up to date; now edit the same header"
# Same reason as the naive transcript: the edit has to be unambiguously later
# than the objects it should invalidate, or the count depends on timing.
sleep 1
touch core/domain.hpp
n=$(make -n | grep -c -- '-c ')
printf '%s translation units rebuild\n' "$n"
```

```text
build is up to date; now edit the same header
4 translation units rebuild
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
/* ===== domain.hpp ===== */
#ifndef VIOLATION_DOMAIN_HPP
#define VIOLATION_DOMAIN_HPP

// The wrong arrow. core/ is supposed to be the layer that depends on nothing,
// and this line points it at the layer above it.
#include "store.hpp"

#include <string>

namespace core {

struct Reading {
    std::string sensor;
    int value = 0;
};

}  // namespace core

#endif

/* ===== store.hpp ===== */
#ifndef VIOLATION_STORE_HPP
#define VIOLATION_STORE_HPP

// The arrow that was already there, pointing the other way. Two arrows between
// the same pair of layers, in opposite directions, is the shape this error
// always has.
#include "domain.hpp"

#include <vector>

namespace storage {

struct ReadingStore {
    virtual ~ReadingStore() = default;
    virtual std::vector<core::Reading> all() const = 0;
};

}  // namespace storage

#endif

/* ===== main.cpp ===== */
#include "domain.hpp"

int main() {
    core::Reading reading;
    reading.value = 1;
    return reading.value - 1;
}
```

```text
use of undeclared identifier 'core'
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
#include <cstdio>
#include <string>
#include <vector>

namespace core {

struct Reading {
    std::string sensor;
    int value = 0;
};

struct Summary {
    int count = 0;
    int total = 0;
    int peak = 0;
};

Summary summarise(const std::vector<Reading> &readings) {
    Summary summary;
    summary.count = static_cast<int>(readings.size());
    for (const Reading &reading : readings) {
        summary.total += reading.value;
        if (reading.value > summary.peak) {
            summary.peak = reading.value;
        }
    }
    return summary;
}

}  // namespace core

namespace storage {

struct ReadingStore {
    virtual ~ReadingStore() = default;
    virtual std::vector<core::Reading> all() const = 0;
};

}  // namespace storage

namespace app {

// Written against the interface and nothing else. It has never heard of
// MemoryStore, and it cannot tell it apart from the fake below.
std::string render(const storage::ReadingStore &store) {
    const core::Summary summary = core::summarise(store.all());
    char buffer[128];
    std::snprintf(buffer, sizeof(buffer), "%d readings, total %d, peak %d",
                  summary.count, summary.total, summary.peak);
    return std::string(buffer);
}

}  // namespace app

// The real implementation.
struct MemoryStore : storage::ReadingStore {
    std::vector<core::Reading> readings;
    std::vector<core::Reading> all() const override { return readings; }
};

// The stand-in. Three lines, no file system, no clock, no network -- and it
// produces a case the real store cannot easily be made to produce: an empty
// reading set.
struct EmptyStore : storage::ReadingStore {
    std::vector<core::Reading> all() const override { return {}; }
};

int main() {
    MemoryStore real;
    real.readings = {{"roof", 12}, {"roof", 19}, {"cellar", 7}};
    std::printf("real:  %s\n", app::render(real).c_str());

    EmptyStore empty;
    std::printf("fake:  %s\n", app::render(empty).c_str());
    return 0;
}
```

```text
real:  3 readings, total 38, peak 19
fake:  0 readings, total 0, peak 0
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
/* ===== api.hpp ===== */
#ifndef API_HPP
#define API_HPP

// A public header. Two versions of the same function live side by side in one
// binary, and the choice between them is made by the caller's source rather
// than by a build flag.
namespace api {

// Inline: this is the version an unqualified api::scale gets, and the one every
// existing caller already calls. The namespace is still part of the symbol --
// inline means "you may leave the name out", not "this name does not exist".
inline namespace v1 {
int scale(int value);
}  // namespace v1

// Not inline: reachable only by spelling it out. That is what makes it safe to
// add, because nothing that compiled yesterday resolves to it.
namespace v2 {
int scale(int value);
}  // namespace v2

}  // namespace api

#endif

/* ===== api.cpp ===== */
#include "api.hpp"

namespace api {

// `inline` again, because a namespace reopened without it is a different
// namespace as far as the compiler is concerned -- and the header said inline.
inline namespace v1 {

int scale(int value) { return value * 2; }

}  // namespace v1

namespace v2 {

int scale(int value) { return value * 3; }

}  // namespace v2

}  // namespace api

/* ===== main.cpp ===== */
#include <cstdio>

#include "api.hpp"

int main() {
    // The unqualified name and the explicit v1 name are the same function.
    std::printf("api::scale(21)     = %d\n", api::scale(21));
    std::printf("api::v1::scale(21) = %d\n", api::v1::scale(21));

    // v2 is a different function that happens to share a name.
    std::printf("api::v2::scale(21) = %d\n", api::v2::scale(21));
    return 0;
}

/* ===== Makefile ===== */
CXX       = clang++
CXXFLAGS ?= -std=c++17 -Wall -Wextra -Werror -I.

OBJS = api.o main.o

prog: $(OBJS)
	$(CXX) $(CXXFLAGS) -o $@ $(OBJS)

%.o: %.cpp
	$(CXX) $(CXXFLAGS) -c $< -o $@

clean:
	rm -f $(OBJS) prog

.PHONY: clean
```

```text
api::scale(21)     = 42
api::v1::scale(21) = 42
api::v2::scale(21) = 63
```

```sh run-project
#!/bin/sh
# What a versioned namespace actually buys, asked of the binary rather than of
# the header. `nm` lists the symbols the linker has; the address column is
# dropped because it is a fact about this build and not about the program.
./prog
echo "--- symbols the linker sees ---"
nm -g prog | grep 'scale' | awk 'NF >= 2 { print $(NF-1), $NF }'
```

```text
api::scale(21)     = 42
api::v1::scale(21) = 42
api::v2::scale(21) = 63
--- symbols the linker sees ---
T __ZN3api2v15scaleEi
T __ZN3api2v25scaleEi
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
#include <cstdio>

// The old name, still working, now marked. This is the cheapest way to tell
// every caller at once: they keep compiling, and the ones that still use it say
// so in the build log until somebody fixes them.
[[deprecated("use scale_v2 instead")]] int scale_v1(int value) {
    return value * 2;
}

int scale_v2(int value) { return value * 3; }

int main() {
    std::printf("%d\n", scale_v1(21));
    return 0;
}
```

```text
'scale_v1' is deprecated: use scale_v2 instead [-Wdeprecated-declarations]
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
#include <cstdio>

// The new implementation, in one place.
int scale(int value, int factor) { return value * factor; }

// The old signature, kept as a forwarding function. Source that still writes
// `scale(21)` keeps working, and there is no second copy of the behaviour to
// drift away from the first -- which is the failure mode of a "compatibility
// path" that copies the old code instead of calling the new one.
int scale(int value) { return scale(value, 2); }

int main() {
    std::printf("old signature, still works: %d\n", scale(21));
    std::printf("new signature:               %d\n", scale(21, 3));
    return 0;
}
```

```text
old signature, still works: 42
new signature:               63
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
#include <cstdio>

namespace api {

// v1 keeps its symbol and its behaviour. It is no longer what an unqualified
// name resolves to, but a caller that pinned it -- by writing api::v1::scale --
// still calls exactly what it called before. Nothing about this function
// changed; only its position moved.
namespace v1 {
int scale(int value) { return value * 2; }
}  // namespace v1

// v2 is promoted: `inline` is the whole of the promotion. Callers who wrote
// api::scale now get this one, and no symbol was renamed or removed.
inline namespace v2 {
int scale(int value) { return value * 3; }
}  // namespace v2

}  // namespace api

int main() {
    std::printf("api::scale(21)     = %d\n", api::scale(21));
    std::printf("api::v1::scale(21) = %d\n", api::v1::scale(21));
    std::printf("api::v2::scale(21) = %d\n", api::v2::scale(21));
    return 0;
}
```

```text
api::scale(21)     = 63
api::v1::scale(21) = 42
api::v2::scale(21) = 63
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
/* ===== plain.hpp ===== */
#ifndef PLAIN_HPP
#define PLAIN_HPP

#include <string>
#include <vector>

// The implementation lives in the header. Every translation unit that includes
// this file -- and every file that includes one of those -- recompiles when a
// private member changes, because the member list *is* the class as far as the
// compiler is concerned.
class Plain {
public:
    int size() const;
    void add(const std::string &item);

private:
    std::vector<std::string> items_;
    std::string label_ = "plain";
};

#endif

/* ===== plain.cpp ===== */
#include "plain.hpp"

int Plain::size() const { return static_cast<int>(items_.size()); }

void Plain::add(const std::string &item) { items_.push_back(item); }

/* ===== pimpl.hpp ===== */
#ifndef PIMPL_HPP
#define PIMPL_HPP

#include <memory>

// The same interface with the implementation behind one pointer. This header
// includes <memory> and nothing else, so the members -- which live in
// pimpl.cpp -- cannot reach any file below.
class Pimpl {
public:
    Pimpl();
    ~Pimpl();

    Pimpl(const Pimpl &) = delete;
    Pimpl &operator=(const Pimpl &) = delete;

    int size() const;
    void add(const char *item);

private:
    struct Impl;
    std::unique_ptr<Impl> impl_;
};

#endif

/* ===== pimpl.cpp ===== */
#include "pimpl.hpp"

#include <string>
#include <vector>

// Where the implementation actually is. Editing this file -- adding a member,
// changing a container, renaming a field -- rebuilds this translation unit and
// nothing else, because no other file has ever seen this struct.
struct Pimpl::Impl {
    std::vector<std::string> items;
    std::string label = "pimpl";
};

Pimpl::Pimpl() : impl_(std::make_unique<Impl>()) {}

Pimpl::~Pimpl() = default;

int Pimpl::size() const { return static_cast<int>(impl_->items.size()); }

void Pimpl::add(const char *item) { impl_->items.emplace_back(item); }

/* ===== u1.cpp ===== */
#include "pimpl.hpp"
#include "plain.hpp"

int use_one() {
    Plain plain;
    plain.add("a");

    Pimpl pimpl;
    pimpl.add("b");

    return plain.size() + pimpl.size();
}

/* ===== u2.cpp ===== */
#include "pimpl.hpp"
#include "plain.hpp"

int use_two() {
    Plain plain;
    plain.add("c");
    plain.add("d");

    Pimpl pimpl;
    pimpl.add("e");

    return plain.size() + pimpl.size();
}

/* ===== main.cpp ===== */
#include <cstdio>

int use_one();
int use_two();

int main() {
    std::printf("use_one = %d\n", use_one());
    std::printf("use_two = %d\n", use_two());
    return 0;
}

/* ===== Makefile ===== */
CXX       = clang++
CXXFLAGS ?= -std=c++17 -Wall -Wextra -Werror -I.
DEPFLAGS  = -MMD -MP

OBJS = plain.o pimpl.o u1.o u2.o main.o
DEPS = $(OBJS:.o=.d)

prog: $(OBJS)
	$(CXX) $(CXXFLAGS) -o $@ $(OBJS)

%.o: %.cpp
	$(CXX) $(CXXFLAGS) $(DEPFLAGS) -c $< -o $@

clean:
	rm -f $(OBJS) $(DEPS) prog

-include $(DEPS)

.PHONY: clean
```

```text
use_one = 2
use_two = 3
```

```sh run-project
#!/bin/sh
# What "the implementation changed" costs, in the two designs.
#
# The edit is the same event in both cases -- somebody changed how the class
# works. It lands in a different file depending on where the members live, and
# the two numbers are the whole argument for the pointer.
make clean >/dev/null
make >/dev/null
./prog
echo "--- now change how the class works ---"
# make rebuilds when a prerequisite is strictly newer, so the edit has to be
# unambiguously later than the objects it should invalidate.
sleep 1
touch plain.hpp
printf 'members in the header:    %s translation units\n' \
    "$(make -n | grep -c -- '-c ')"
make >/dev/null
sleep 1
touch pimpl.cpp
printf 'members behind a pointer: %s translation unit\n' \
    "$(make -n | grep -c -- '-c ')"
```

```text
use_one = 2
use_two = 3
--- now change how the class works ---
members in the header:    3 translation units
members behind a pointer: 1 translation unit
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
#include <cstdio>
#include <string>
#include <vector>

namespace core {

struct Reading {
    std::string sensor;
    int value = 0;
};

struct Summary {
    int count = 0;
    int total = 0;
    int peak = 0;
};

Summary summarise(const std::vector<Reading> &readings) {
    Summary summary;
    summary.count = static_cast<int>(readings.size());
    for (const Reading &reading : readings) {
        summary.total += reading.value;
        if (reading.value > summary.peak) {
            summary.peak = reading.value;
        }
    }
    return summary;
}

}  // namespace core

namespace storage {

struct ReadingStore {
    virtual ~ReadingStore() = default;
    virtual std::vector<core::Reading> all() const = 0;
};

}  // namespace storage

namespace app {

// The same function as in the body of the chapter, unchanged by one character.
std::string render(const storage::ReadingStore &store) {
    const core::Summary summary = core::summarise(store.all());
    char buffer[128];
    std::snprintf(buffer, sizeof(buffer), "%d readings, total %d, peak %d",
                  summary.count, summary.total, summary.peak);
    return std::string(buffer);
}

}  // namespace app

// A second stand-in, written after render and unknown to it. It returns two
// readings, one of them negative, which is a shape the real store's sample data
// never produces -- and render cannot tell.
struct OneStore : storage::ReadingStore {
    std::vector<core::Reading> all() const override {
        return {{"bench", 5}, {"bench", -3}};
    }
};

int main() {
    OneStore one;
    std::printf("%s\n", app::render(one).c_str());
    return 0;
}
```

```text
2 readings, total 2, peak 5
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
#include <cstdio>

// The new implementation, in one place.
int scale(int value, int factor) { return value * factor; }

// The old name: deprecated, and still forwarding. The attribute is what makes
// the compiler name every remaining call site; the forwarding is what keeps
// those call sites working while somebody gets to them.
[[deprecated("use scale(value, factor) instead")]] int scale(int value) {
    return scale(value, 2);
}

int main() {
    std::printf("%d\n", scale(21));
    return 0;
}
```

```text
'scale' is deprecated: use scale(value, factor) instead [-Wdeprecated-declarations]
```

The warning names the line in `main` that still calls the old spelling, and the
program still prints 42 — `scale(21)` forwards to `scale(21, 2)`. Nothing is
broken and nothing is hidden: the work of migrating is visible in the build log
and assigned to whoever owns each call site.

:::
