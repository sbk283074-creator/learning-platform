---
chapter: 58
part: 8
title: Design Patterns and Architecture in C++
summary: Reach for the value first and the hierarchy last — hide the implementation behind a pimpl, choose a policy with a template, a virtual or a std::function, see a derived object sliced in half by a by-value parameter, keep a subscription's lifetime in a destructor, and inject a dependency as a constructor parameter instead of a framework.
minutes: 85
tags: [design-patterns, architecture, pimpl, strategy, observer, factory, dependency-injection, raii, object-slicing, value-semantics]
---

A design pattern is not a class diagram. It is a name for a shape that solves a
problem you will meet repeatedly, and in C++ most of those shapes look different
from the version in the book, because the language has values, references,
templates and destructors. Three of the classic patterns collapse into a single
line of C++ — strategy into a template parameter or a `std::function`, observer
into a destructor, dependency injection into a constructor parameter. Inheritance,
the mechanism most C++ programmers reach for too early, has a failure mode that
compiles cleanly and silently throws away half an object. This chapter is about
choosing between them on evidence rather than on habit.

## Keep the implementation out of the header

The header is a contract, and every type it mentions is part of that contract.
A class that lists its data members in the header has published its layout, so
adding a field is an ABI break — Chapter 55 measured that, and Chapter 57 showed
the fix at the C boundary. In C++ the same trick has a name, **pimpl**, and it is
a pointer to an implementation the header never describes:

```cpp run-files
@@PIMPL@@
```

```text
@@PIMPL_OUT@@
```

`sizeof(Widget)` is 8 bytes — one pointer — while the implementation behind it
holds a `vector`, a `string` and a `bool` that the header does not include and
the caller cannot name. Three things follow. The caller recompiles when the
*interface* changes and not when the implementation does. Adding a member to
`Impl` is a change to one translation unit. And the class has to say what it
means about copying and moving, because a defaulted copy would copy the pointer
and give two owners of one `Impl`.

That last point is the price, and the compiler tells you about it immediately:

```cpp bad-files
@@BROKEN@@
```

```text
@@BROKEN_ERR@@
```

:::pitfall The pimpl class with no destructor in the .cpp
The header declares `Widget()` and stops. The compiler generates the destructor
it needs, and that destructor has to destroy a `unique_ptr<Impl>` — which
requires `Impl` to be complete. The confusing part is which file fails:
`broken.cpp`, the one that *defines* `Impl`, compiles cleanly. It is `main.cpp`,
which only includes the header, that fails — and the error is not reported in
`main.cpp` or in `broken.hpp` at all. It lands inside the standard library's
`unique_ptr.h`, with notes that walk back to the class and its forward
declaration. The reader of `main.cpp` is being told about a type they have never
heard of, in a file they did not write.

The rule is mechanical: **a class with a pimpl declares its destructor (and its
copy and move operations) in the header, and defines them in the .cpp.** Declare
all five, and define them in the .cpp — as `= default` where the implementation
is complete. Five declarations, and it is the difference between an error at the
point of the mistake and an error in somebody else's file.

:::

## Prefer values, and know when you cannot

The reason to reach for inheritance last is not taste. A class with virtual
functions is a reference type: what you pass around is a handle to an object that
lives somewhere else, and copying the handle does not copy the object. A value
type is the opposite, and the compiler will happily convert one into the other
and lose data on the way:

```cpp run
@@SLICING@@
```

```text
@@SLICING_OUT@@
```

`describe(square)` prints `square has area 16`; `describe_by_value(square)`
prints `shape has area 0`. The parameter has room for a `Shape` and nothing more,
so the `Square` part — the `side` member, the override, the vtable — is **sliced
off** and only the base survives. `std::vector<Shape>` does the same thing on
every `push_back`. Nothing warns, because every line is legal: constructing a
base from a derived is exactly what a by-value parameter does.

Two rules follow, and they are the whole of the C++ position on object
hierarchies. Pass polymorphic objects by reference or by pointer, never by value.
And if you need a container of them, hold *ownership* rather than objects — a
`std::vector<std::unique_ptr<Shape>>` keeps each derived object intact and still
destroys them automatically. Where a value type will do, use a value type: it is
smaller, it cannot be sliced, and it has no lifetime to get wrong.

## Choose a policy: a template, a virtual, or a `std::function`

The strategy pattern is "a piece of behaviour that varies". C++ has three ways to
express it, and they differ in *when* the choice is made and what the type of the
result is:

```cpp run
@@STRATEGY@@
```

```text
@@STRATEGY_OUT@@
```

All four numbers agree, which is the point: the three mechanisms are
interchangeable in behaviour and not in cost or in type. A **template parameter**
is chosen at compile time, so the call is direct and `Order<FlatRate>` and
`Order<ByWeight>` are different types that cannot be stored in one container. A
**virtual base** is chosen at run time, so one `RuntimeOrder` type holds any
policy, at the price of a vtable lookup per call — Chapter 55 measured what that
costs in bytes. A **`std::function`** erases the type without inheritance, which
means one type holds any callable, including a lambda and including one that
captures state.

The choice is not about speed first. Ask whether the policy is known where the
object is created: if it is, a template parameter is free and the type is not
something a caller should be naming anyway. If it must be changeable at run time,
take the virtual or the `std::function`.

## An observer, and the lifetime of a subscription

The observer pattern is a list of callbacks plus a way to leave the list. The
part that is always wrong in the first draft is the leaving:

```cpp run
@@OBSERVER@@
```

```text
@@OBSERVER_OUT@@
```

The count goes 1, then 2, then back to 1 — because `Logger`'s destructor
disconnects. This is RAII again, and it is the same idea as the handle wrapper in
Chapter 57: a subscription is a resource, and the object that acquired it is the
object that should release it. Two details in the implementation are worth
naming. `connect` returns a **handle** rather than removing by comparing
callbacks, because two `std::function`s holding equal lambdas are not equal in
any way the type lets you test. And `emit` iterates a *copy* of the slot list,
because a slot that disconnects itself while the signal is being emitted would
otherwise invalidate the iterator it is standing on.

:::scenario The test that needs a clock to stand still
A `Login` class needs the current time to set a session's expiry. The first
version calls `std::time(nullptr)` inside the method. The test then has to assert
that the expiry is "about an hour from now", which is a range, which is a flaky
test — and there is no way to test the branch that runs when the session has
already expired, because the test cannot make an hour pass.

:::solution
Pass the clock in. `Login(const Clock &clock, SessionStore &store)` with `Clock`
an interface that has one virtual function, and the test supplies a `FixedClock`
whose `now_millis()` returns whatever the test says. That is dependency
injection, and it needed no framework, no annotation and no container: the
dependency is a constructor parameter, which is where a dependency belongs
anyway. The listing below is the whole mechanism — two interfaces with no data,
a class that takes them, and a test double whose clock is a number the test can
assert against.
:::

```cpp run
@@DI@@
```

```text
@@DI_OUT@@
```

The seam is the interface, and it exists so that a stand-in can be given, not so
that the program can have a taxonomy of classes. Note what the class under test
does *not* have: no singleton to reset, no static to clear between tests, no
container to configure. It has a constructor, and the test calls it.

## A factory decides the type; the caller owns the result

The factory pattern exists for one reason: the decision of which concrete type to
build belongs in one place. A caller that writes `std::make_unique<Square>()`
has made that decision itself, and every caller that does the same has to be
found and changed when the set of shapes grows. A factory takes a name or a
configuration and returns a `unique_ptr` to the base, so the caller names the
base and nothing else — and because it returns `unique_ptr`, ownership is
unambiguous and the caller cannot forget to free it. Exercise 1 builds one, and
the interesting part is what the *caller* does not mention: no concrete type
appears outside the factory.

## Key takeaways

- **A pimpl hides the layout behind one pointer.** The caller recompiles when the
  interface changes, not when the implementation does, and the price is that you
  must declare and define the five special members yourself.
- **A class with a pimpl declares its destructor in the header and defines it in
  the .cpp**, or the compiler generates one that needs an incomplete type.
- **Never pass a polymorphic object by value.** The derived part is sliced off,
  the override is lost, and nothing warns.
- **Hold ownership, not objects, in a container of polymorphic types** —
  `std::vector<std::unique_ptr<Shape>>` is intact and still automatic.
- **A policy is a template parameter when it is known at construction, a virtual
  when it must change at run time, and a `std::function` when it must be any
  callable at all.**
- **A subscription is a resource.** Return a handle, release it in a destructor,
  and iterate a copy while emitting.
- **Dependency injection is a constructor parameter.** An interface with no data
  is a seam for a test double; a framework is not required and usually not
  wanted.

## Practice

- [ ] Build a factory that returns a `std::unique_ptr` to a base class from a
      string name, and show that no concrete type is named outside the factory.
- [ ] Make the pimpl class copyable, and show that the copy is independent of the
      original.
- [ ] Express the shipping policy with `std::function` and show that it can be
      replaced after construction, which the template version cannot do.
- [ ] Fix the slicing by holding ownership of the derived objects, and report the
      total area.

## Solutions

:::solution Exercise 1

The caller asks for a shape by name and receives a pointer to the base. It never
mentions `Square` or `Rectangle`, so adding a `Triangle` changes this file and no
other:

```cpp run
@@FACTORY@@
```

```text
@@FACTORY_OUT@@
```

An unknown name returns `nullptr` rather than throwing, which pushes the decision
about what to do — skip it, report it, fail — to the caller that knows the
context. The `unique_ptr` return type is what makes the ownership unambiguous:
the caller owns what it is given, and cannot forget to free it. A factory that
returned a raw pointer would leave that question open, and the answer would be
"whoever read the header most recently".

:::

:::solution Exercise 2

The five special members are declared in the header and defined in the .cpp,
where `Impl` is complete:

```cpp run-files
@@PIMPL_COPY@@
```

```text
@@PIMPL_COPY_OUT@@
```

`first` is 2 and `second` is 3, because the copy constructor deep-copies the
`Impl` rather than the pointer. `third = first` copies the value as well, and
`first` is unchanged afterwards — the self-assignment check in `operator=` is
what makes that safe when the two are the same object. This is the work the
pimpl idiom buys you: five extra definitions, in exchange for a header that
leaks nothing.

:::

:::solution Exercise 3

`std::function` erases the policy's type, so one `Order` type holds any callable
and the policy can be swapped after construction:

```cpp run
@@FUNCTION_POLICY@@
```

```text
@@FUNCTION_POLICY_OUT@@
```

Before the swap the policy is `grams` and after it is `grams / 2`, and the
accumulated weight is unchanged across both — which is exactly what the template
version cannot do, because changing the policy there means changing the type, and
changing the type means a different object. The cost is one indirect call and, if
the callable captures more than a pointer or two, a heap allocation for the
erased state.

:::

:::solution Exercise 4

The container holds pointers instead of objects, so nothing is sliced, and the
`unique_ptr`s destroy the shapes when the vector is destroyed:

```cpp run
@@OWNED@@
```

```text
@@OWNED_OUT@@
```

The total is 31 — 16 for the square and 15 for the rectangle — which is the sum
of the areas the overrides actually returned. Compare that with the sliced
version, where both would have reported 0 and the total would have been 0 as
well: a wrong answer that compiles, runs, and prints a number.

:::
