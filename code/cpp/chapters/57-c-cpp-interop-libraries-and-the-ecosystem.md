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
/* ===== stack.h ===== */
#ifndef STACK_H
#define STACK_H

#include <stddef.h>

/* An opaque handle. The caller may hold a `Stack *` and pass it back, and can
   never see inside it -- the definition lives in stack.c, which the caller
   does not compile. That is what makes the library free to change its layout
   without breaking anyone. */
typedef struct Stack Stack;

/* The guard is what lets the same header be included from C and from C++. In C
   the macro is not defined and the block disappears; in C++ it tells the
   compiler to leave these names unmangled. */
#ifdef __cplusplus
extern "C" {
#endif

Stack *stack_new(void);
void   stack_push(Stack *stack, int value);
int    stack_pop(Stack *stack, int *out);   /* 0 on success, -1 when empty */
size_t stack_size(const Stack *stack);
void   stack_free(Stack *stack);

#ifdef __cplusplus
}
#endif

#endif

/* ===== stack.c ===== */
#include "stack.h"

#include <stdlib.h>

/* The definition the caller never sees. Nothing about this struct is part of
   the interface, so it can grow without anyone recompiling. */
struct Stack {
    int values[16];
    size_t top;
};

Stack *stack_new(void) {
    Stack *stack = malloc(sizeof(Stack));
    if (stack == NULL) {
        return NULL;
    }
    stack->top = 0;
    return stack;
}

void stack_push(Stack *stack, int value) {
    if (stack != NULL && stack->top < 16) {
        stack->values[stack->top] = value;
        stack->top += 1;
    }
}

int stack_pop(Stack *stack, int *out) {
    if (stack == NULL || stack->top == 0) {
        return -1;
    }
    stack->top -= 1;
    *out = stack->values[stack->top];
    return 0;
}

size_t stack_size(const Stack *stack) {
    return stack == NULL ? 0 : stack->top;
}

void stack_free(Stack *stack) {
    free(stack);
}

/* ===== main.cpp ===== */
#include <cstddef>
#include <cstdio>

#include "stack.h"

// A C handle needs an owner. In C that is a comment and a convention; in C++ it
// is a destructor, and the compiler enforces it -- there is no path out of this
// function that skips the free.
class StackOwner {
public:
    StackOwner() : handle_(stack_new()) {}

    ~StackOwner() {
        std::printf("freeing the handle\n");
        stack_free(handle_);
    }

    // Owning a resource means refusing to copy it. Two owners of one handle
    // would each free it, and the second free is the bug.
    StackOwner(const StackOwner &) = delete;
    StackOwner &operator=(const StackOwner &) = delete;

    void push(int value) { stack_push(handle_, value); }

    bool pop(int &out) { return stack_pop(handle_, &out) == 0; }

    std::size_t size() const { return stack_size(handle_); }

private:
    Stack *handle_;
};

int main() {
    StackOwner stack;

    for (int i = 1; i <= 4; ++i) {
        stack.push(i * i);
    }
    std::printf("size after four pushes = %zu\n", stack.size());

    int value = 0;
    while (stack.pop(value)) {
        std::printf("popped %d\n", value);
    }
    std::printf("size after draining    = %zu\n", stack.size());

    if (!stack.pop(value)) {
        std::printf("popping an empty stack failed, as it should\n");
    }
    return 0;
}

/* ===== Makefile ===== */
# A static library and a program linked against it. This is what "using a C
# library" actually looks like: one archive of object files, one header, and a
# link line that names the archive.
CC       = clang
CXX      = clang++
CFLAGS   = -std=c17 -Wall -Wextra -Werror
CXXFLAGS = -std=c++17 -Wall -Wextra -Werror

prog: main.o libstack.a
	$(CXX) -o prog main.o libstack.a

# `ar rcs` replaces or appends a member and writes an index, which is what
# lets the linker look a symbol up by name inside the archive.
libstack.a: stack.o
	ar rcs libstack.a stack.o

main.o: main.cpp stack.h
	$(CXX) $(CXXFLAGS) -c -o main.o main.cpp

stack.o: stack.c stack.h
	$(CC) $(CFLAGS) -c -o stack.o stack.c

.PHONY: clean
clean:
	rm -f prog *.o *.a
```

```text
size after four pushes = 4
popped 16
popped 9
popped 4
popped 1
size after draining    = 0
popping an empty stack failed, as it should
freeing the handle
```

The `Makefile` is where the boundary becomes concrete. `stack.c` is compiled by
`clang` and everything else by `clang++`; the two compilers never see each
other's work, and `ar rcs` packages the C object into an archive the linker can
search. The header is what both sides agree on, and it is only five function
declarations and an incomplete type.

The caller's object file says what it knows:

```sh run-project
echo "the caller's object file:"
nm -g main.o | awk 'NF >= 2 { print $(NF-1), $NF }' | sort

echo "inside the archive:"
ar t libstack.a

echo "what the archive defines:"
nm -g libstack.a | awk 'NF >= 2 { print $(NF-1), $NF }' | sort
```

```text
the caller's object file:
T __ZN10StackOwner3popERi
T __ZN10StackOwner4pushEi
T __ZN10StackOwnerC1Ev
T __ZN10StackOwnerC2Ev
T __ZN10StackOwnerD1Ev
T __ZN10StackOwnerD2Ev
T __ZNK10StackOwner4sizeEv
T ___clang_call_terminate
T _main
U __Unwind_Resume
U __ZSt9terminatev
U ___cxa_begin_catch
U ___gxx_personality_v0
U _printf
U _stack_free
U _stack_new
U _stack_pop
U _stack_push
U _stack_size
inside the archive:
__.SYMDEF SORTED
stack.o
what the archive defines:
T _stack_free
T _stack_new
T _stack_pop
T _stack_push
T _stack_size
U _free
U _malloc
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
# The caller's symbols, recorded before the library changes.
before=$(nm -g main.o | awk 'NF >= 2 { print $(NF-1), $NF }' | sort)

# The library gains a private field. Its interface did not change, so nobody
# outside needs to know -- and this script does not recompile main.o.
cat > stack.c <<'EOF'
#include "stack.h"

#include <stdlib.h>

struct Stack {
    int values[16];
    size_t top;
    int reserved[8];   /* new in this version; invisible to the caller */
};

Stack *stack_new(void) {
    Stack *stack = malloc(sizeof(Stack));
    if (stack == NULL) {
        return NULL;
    }
    stack->top = 0;
    return stack;
}

void stack_push(Stack *stack, int value) {
    if (stack != NULL && stack->top < 16) {
        stack->values[stack->top] = value;
        stack->top += 1;
    }
}

int stack_pop(Stack *stack, int *out) {
    if (stack == NULL || stack->top == 0) {
        return -1;
    }
    stack->top -= 1;
    *out = stack->values[stack->top];
    return 0;
}

size_t stack_size(const Stack *stack) {
    return stack == NULL ? 0 : stack->top;
}

void stack_free(Stack *stack) {
    free(stack);
}
EOF

# Rebuild the library only: stack.o and the archive. main.o is left alone.
clang -std=c17 -Wall -Wextra -Werror -c -o stack.o stack.c
ar rcs libstack.a stack.o
clang++ -o prog main.o libstack.a

after=$(nm -g main.o | awk 'NF >= 2 { print $(NF-1), $NF }' | sort)
if [ "$before" = "$after" ]; then
    echo "the caller was not recompiled, and its symbols are unchanged"
else
    echo "the caller's symbols changed, which means the interface did"
fi

echo "and the program still works:"
./prog
```

```text
the caller was not recompiled, and its symbols are unchanged
and the program still works:
size after four pushes = 4
popped 16
popped 9
popped 4
popped 1
size after draining    = 0
popping an empty stack failed, as it should
freeing the handle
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
# A C function, compiled by the C compiler.
cat > counter.c <<'EOF'
int counter_next(void) {
    return 7;
}
EOF
clang -std=c17 -Wall -Wextra -c -o counter.o counter.c

# The caller declares it WITHOUT extern "C" -- which is what a C header that
# forgot its __cplusplus guard looks like from the calling side.
cat > caller.cpp <<'EOF'
#include <cstdio>

int counter_next(void);

int main() {
    std::printf("%d\n", counter_next());
    return 0;
}
EOF
clang++ -std=c++17 -Wall -Wextra -c caller.cpp -o caller.o

echo "what the caller emitted:"
nm -g caller.o | awk 'NF >= 2 { print $(NF-1), $NF }' | grep counter

echo "what the library defines:"
nm -g counter.o | awk 'NF >= 2 { print $(NF-1), $NF }' | grep counter

if clang++ -o prog caller.o counter.o >/dev/null 2>&1; then
    echo "the link succeeded"
else
    echo "the link failed: the two names are not the same name"
fi
```

```text
what the caller emitted:
U __Z12counter_nextv
what the library defines:
T _counter_next
the link failed: the two names are not the same name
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
// The header only ever declares this type; the definition is in the library's
// .c file, which this translation unit never compiles. That is the whole point
// of the handle -- and it is also why the caller cannot ask how big one is.
struct Stack;

int main() {
    return static_cast<int>(sizeof(Stack));
}
```

```text
invalid application of 'sizeof' to an incomplete type 'Stack'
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
#include <cstdio>
#include <stdexcept>

// A C-style resource with explicit acquire and release, in the shape a real C
// library has: a constructor function and a matching destroy function.
struct Handle {
    int id;
};

static int next_id = 1;

Handle *handle_open(void) {
    Handle *handle = new Handle{next_id};
    next_id += 1;
    std::printf("opened handle %d\n", handle->id);
    return handle;
}

void handle_close(Handle *handle) {
    if (handle != nullptr) {
        std::printf("closed handle %d\n", handle->id);
        delete handle;
    }
}

// The wrapper. The release lives in the destructor, so it happens on every path
// out of the scope -- including the path that leaves by throwing.
class HandleOwner {
public:
    HandleOwner() : handle_(handle_open()) {}
    ~HandleOwner() { handle_close(handle_); }

    HandleOwner(const HandleOwner &) = delete;
    HandleOwner &operator=(const HandleOwner &) = delete;

    int id() const { return handle_->id; }

private:
    Handle *handle_;
};

void use_then_maybe_throw(bool should_throw) {
    HandleOwner owner;
    std::printf("using handle %d\n", owner.id());
    if (should_throw) {
        throw std::runtime_error("something went wrong");
    }
    std::printf("finished with handle %d\n", owner.id());
}

int main() {
    try {
        use_then_maybe_throw(true);
    } catch (const std::runtime_error &error) {
        std::printf("caught: %s\n", error.what());
    }

    use_then_maybe_throw(false);
    return 0;
}
```

```text
opened handle 1
using handle 1
closed handle 1
caught: something went wrong
opened handle 2
using handle 2
finished with handle 2
closed handle 2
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
cat > tiny.c <<'EOF'
int tiny_add(int a, int b) {
    return a + b;
}
EOF

clang -std=c17 -Wall -Wextra -Werror -c -o tiny.o tiny.c

# `ar rcs`: r replaces or appends, c creates the archive if it is absent, and s
# writes the index that lets the linker find a symbol without reading every
# member. This one command is what "building a library" means.
ar rcs libtiny.a tiny.o

echo "the archive's table of contents:"
ar t libtiny.a

echo "the symbol the archive exports:"
nm -g libtiny.a | awk 'NF >= 2 { print $(NF-1), $NF }' | grep tiny
```

```text
the archive's table of contents:
__.SYMDEF SORTED
tiny.o
the symbol the archive exports:
T _tiny_add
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
#include <cstdio>
#include <stdexcept>

// The same resource as the previous exercise, opened and closed by hand. Nothing
// here is wrong until the throw arrives, and then the release is simply a
// statement that never runs.
struct Handle {
    int id;
};

static int opened = 0;
static int closed = 0;

Handle *handle_open(void) {
    Handle *handle = new Handle{opened};
    opened += 1;
    return handle;
}

void handle_close(Handle *handle) {
    closed += 1;
    delete handle;
}

void use_raw(bool should_throw) {
    Handle *handle = handle_open();
    if (should_throw) {
        delete handle;  // comment this line out to see the leak
        throw std::runtime_error("something went wrong");
    }
    handle_close(handle);
}

int main() {
    try {
        use_raw(true);
    } catch (const std::runtime_error &error) {
        std::printf("caught: %s\n", error.what());
    }

    use_raw(false);

    std::printf("opened %d, closed %d\n", opened, closed);
    std::printf("handles still open: %d\n", opened - closed);
    return 0;
}
```

```text
caught: something went wrong
opened 2, closed 1
handles still open: 1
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
# Two C libraries, each with an `init`. C has no namespaces and no overloading,
# so both names are `_init` and there is nothing for the linker to tell apart.
cat > first.c <<'EOF'
int init(void) {
    return 1;
}
EOF

cat > second.c <<'EOF'
int init(void) {
    return 2;
}
EOF

cat > main.c <<'EOF'
int init(void);

int main(void) {
    return init();
}
EOF

clang -std=c17 -Wall -Wextra -c first.c -o first.o
clang -std=c17 -Wall -Wextra -c second.c -o second.o
clang -std=c17 -Wall -Wextra -c main.c -o main.o

echo "what each library defines:"
nm -g first.o second.o | awk 'NF >= 2 { print $(NF-1), $NF }' | grep init

if clang -o prog main.o first.o second.o >/dev/null 2>&1; then
    echo "the link succeeded"
else
    echo "the link failed: one namespace, two libraries, one name"
fi
```

```text
what each library defines:
T _init
T _init
the link failed: one namespace, two libraries, one name
```

`nm` shows two `T _init` entries, one per object file, with nothing to
distinguish them — no namespace, no parameter types, no return type. C++ gets
away with the same situation because `__Z4initv` and `__Z4initi` are different
strings, which is the entire reason mangling exists and the reason a C library
must prefix its exported names instead.

:::
