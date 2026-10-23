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
/* ===== widget.hpp ===== */
#ifndef WIDGET_HPP
#define WIDGET_HPP

#include <cstddef>
#include <memory>

// The header includes nothing about the implementation -- no <vector>, no
// <string>, no renderer. A caller that includes this file recompiles when the
// *interface* changes and not when the implementation does.
class Widget {
public:
    Widget();
    ~Widget();

    // Declared and defined in widget.cpp, because the compiler cannot generate
    // them here: destroying a unique_ptr needs the complete type, and Impl is
    // deliberately incomplete in this file.
    Widget(Widget &&) noexcept;
    Widget &operator=(Widget &&) noexcept;

    // Moving is allowed and copying is not. A copy would need to know how to
    // duplicate the implementation, which is the implementation's business.
    Widget(const Widget &) = delete;
    Widget &operator=(const Widget &) = delete;

    int width() const;
    int height() const;
    void resize(int width, int height);

private:
    struct Impl;
    std::unique_ptr<Impl> impl_;
};

#endif

/* ===== widget.cpp ===== */
#include "widget.hpp"

#include <string>
#include <vector>

// Everything the caller must not depend on lives here, in a translation unit the
// caller does not compile. This is the "pimpl" idiom: pointer to implementation.
struct Widget::Impl {
    int width = 0;
    int height = 0;

    // Three members the header knows nothing about. Adding a fourth is a change
    // to this file only -- the caller's object file is unaffected, because the
    // caller only ever saw a pointer.
    std::vector<int> cells;
    std::string label;
    bool dirty = false;
};

Widget::Widget() : impl_(std::make_unique<Impl>()) {}

Widget::~Widget() = default;

Widget::Widget(Widget &&) noexcept = default;
Widget &Widget::operator=(Widget &&) noexcept = default;

int Widget::width() const { return impl_->width; }

int Widget::height() const { return impl_->height; }

void Widget::resize(int width, int height) {
    impl_->width = width;
    impl_->height = height;
    impl_->cells.assign(static_cast<std::size_t>(width * height), 0);
    impl_->dirty = true;
}

/* ===== main.cpp ===== */
#include <cstdio>
#include <utility>

#include "widget.hpp"

int main() {
    Widget widget;
    widget.resize(4, 3);

    std::printf("width x height = %d x %d\n", widget.width(), widget.height());

    // The interface is one pointer wide, whatever the implementation costs.
    // `sizeof` here is a fact about widget.hpp alone.
    std::printf("sizeof(Widget) = %zu bytes\n", sizeof(Widget));
    std::printf("sizeof(void *) = %zu bytes\n", sizeof(void *));

    // Moving is cheap for the same reason: it moves the pointer.
    Widget moved = std::move(widget);
    std::printf("after the move, width x height = %d x %d\n",
                moved.width(), moved.height());
    return 0;
}
```

```text
width x height = 4 x 3
sizeof(Widget) = 8 bytes
sizeof(void *) = 8 bytes
after the move, width x height = 4 x 3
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
/* ===== broken.hpp ===== */
#ifndef BROKEN_HPP
#define BROKEN_HPP

#include <memory>

class Widget {
public:
    Widget();
    // No destructor is declared here. The compiler will generate one, and it
    // has to destroy a unique_ptr<Impl> -- which requires Impl to be complete,
    // which it is not in this file.
private:
    struct Impl;
    std::unique_ptr<Impl> impl_;
};

#endif

/* ===== broken.cpp ===== */
#include "broken.hpp"

struct Widget::Impl {
    int value = 0;
};

Widget::Widget() : impl_(std::make_unique<Impl>()) {}

// The destructor is not defined here either, so the compiler writes one in every
// translation unit that destroys a Widget -- and those do not know what an Impl
// is.

/* ===== main.cpp ===== */
#include "broken.hpp"

int main() {
    Widget widget;
    return 0;
}
```

```text
invalid application of 'sizeof' to an incomplete type 'Widget::Impl'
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
#include <cstdio>
#include <vector>

// An inheritance hierarchy, which is what most people reach for first.
struct Shape {
    virtual ~Shape() = default;
    virtual int area() const { return 0; }
    virtual const char *name() const { return "shape"; }
};

struct Square : Shape {
    int side = 0;
    int area() const override { return side * side; }
    const char *name() const override { return "square"; }
};

struct Rectangle : Shape {
    int width = 0;
    int height = 0;
    int area() const override { return width * height; }
    const char *name() const override { return "rectangle"; }
};

void describe(const Shape &shape) {
    std::printf("by reference: %s has area %d\n", shape.name(), shape.area());
}

// The same function, taking the shape by value. The parameter has room for a
// Shape and nothing more, so a Square or a Rectangle passed here has its
// derived part cut off -- sliced -- and only the base survives.
void describe_by_value(Shape shape) {
    std::printf("by value:     %s has area %d\n", shape.name(), shape.area());
}

int main() {
    Square square;
    square.side = 4;

    describe(square);
    describe_by_value(square);

    // The same mistake in a container. A vector<Shape> holds Shapes, so every
    // push_back of a derived object copies only the base part.
    std::vector<Shape> shapes;
    shapes.push_back(square);
    std::printf("in the vector: %s has area %d\n",
                shapes[0].name(), shapes[0].area());

    // A container of pointers keeps the derived objects intact -- which is why
    // polymorphism and value containers do not mix.
    std::vector<Shape *> pointers;
    pointers.push_back(&square);
    std::printf("as a pointer:  %s has area %d\n",
                pointers[0]->name(), pointers[0]->area());
    return 0;
}
```

```text
by reference: square has area 16
by value:     shape has area 0
in the vector: shape has area 0
as a pointer:  square has area 16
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
#include <cstdio>

// A policy is just a small value with a member function. It has no base class,
// no virtual function and no pointer to itself.
struct FlatRate {
    int cost(int grams) const {
        (void)grams;
        return 200;
    }
};

struct ByWeight {
    int cost(int grams) const { return grams * 3; }
};

// The policy is a template parameter, so the compiler knows which one this is
// and can call it directly. There is no indirection at all -- and the price is
// that `Order<FlatRate>` and `Order<ByWeight>` are two different types.
template <typename Policy>
class Order {
public:
    explicit Order(Policy policy) : policy_(policy) {}

    void add(int grams) { grams_ += grams; }

    int shipping() const { return policy_.cost(grams_); }

private:
    Policy policy_;
    int grams_ = 0;
};

// The same idea chosen at run time instead of compile time. One type, one
// indirection, and the ability to change the policy after construction.
class RuntimeOrder {
public:
    struct Policy {
        virtual ~Policy() = default;
        virtual int cost(int grams) const = 0;
    };

    explicit RuntimeOrder(const Policy &policy) : policy_(&policy) {}

    void add(int grams) { grams_ += grams; }

    int shipping() const { return policy_->cost(grams_); }

private:
    const Policy *policy_;
    int grams_ = 0;
};

struct RuntimeFlat : RuntimeOrder::Policy {
    int cost(int grams) const override {
        (void)grams;
        return 200;
    }
};

struct RuntimeWeight : RuntimeOrder::Policy {
    int cost(int grams) const override { return grams * 3; }
};

int main() {
    Order<FlatRate> flat{FlatRate{}};
    Order<ByWeight> weight{ByWeight{}};
    flat.add(400);
    weight.add(400);

    std::printf("compile-time policy, flat   = %d\n", flat.shipping());
    std::printf("compile-time policy, weight = %d\n", weight.shipping());

    const RuntimeFlat runtime_flat;
    const RuntimeWeight runtime_weight;
    RuntimeOrder dynamic_flat{runtime_flat};
    RuntimeOrder dynamic_weight{runtime_weight};
    dynamic_flat.add(400);
    dynamic_weight.add(400);

    std::printf("run-time policy, flat       = %d\n", dynamic_flat.shipping());
    std::printf("run-time policy, weight     = %d\n", dynamic_weight.shipping());
    return 0;
}
```

```text
compile-time policy, flat   = 200
compile-time policy, weight = 1200
run-time policy, flat       = 200
run-time policy, weight     = 1200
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
#include <cstdio>
#include <functional>
#include <utility>
#include <vector>

// The smallest useful observer: a list of callbacks with handles, so a
// subscriber can detach itself. A handle is returned rather than the subscriber
// being removed by pointer, because a copy of a callback is not the same
// callback and comparing them is not something std::function supports.
template <typename... Args>
class Signal {
public:
    using Slot = std::function<void(Args...)>;

    int connect(Slot slot) {
        const int id = next_id_;
        next_id_ += 1;
        slots_.push_back({id, std::move(slot)});
        return id;
    }

    void disconnect(int id) {
        for (auto it = slots_.begin(); it != slots_.end(); ++it) {
            if (it->first == id) {
                slots_.erase(it);
                return;
            }
        }
    }

    // Iterating a copy is deliberate: a slot that disconnects itself while the
    // signal is being emitted would otherwise invalidate the iterator.
    void emit(Args... args) const {
        const std::vector<std::pair<int, Slot>> copy = slots_;
        for (const auto &entry : copy) {
            entry.second(args...);
        }
    }

    std::size_t count() const { return slots_.size(); }

private:
    std::vector<std::pair<int, Slot>> slots_;
    int next_id_ = 1;
};

class Button {
public:
    Signal<int> &clicked() { return clicked_; }

    void click() {
        presses_ += 1;
        clicked_.emit(presses_);
    }

private:
    Signal<int> clicked_;
    int presses_ = 0;
};

// A subscriber that owns its subscription. The destructor is what makes the
// lifetime correct, which is the same idea as the handle wrapper in Chapter 57.
class Logger {
public:
    explicit Logger(Signal<int> &signal) : signal_(signal) {
        handle_ = signal_.connect([](int press) {
            std::printf("  logger saw press %d\n", press);
        });
    }

    ~Logger() {
        std::printf("  logger detaching\n");
        signal_.disconnect(handle_);
    }

    Logger(const Logger &) = delete;
    Logger &operator=(const Logger &) = delete;

private:
    Signal<int> &signal_;
    int handle_ = 0;
};

int main() {
    Button button;
    button.clicked().connect([](int press) {
        std::printf("  counter saw press %d\n", press);
    });

    std::printf("subscribers: %zu\n", button.clicked().count());
    button.click();

    {
        Logger logger{button.clicked()};
        std::printf("subscribers: %zu\n", button.clicked().count());
        button.click();
    }

    std::printf("subscribers: %zu\n", button.clicked().count());
    button.click();
    return 0;
}
```

```text
subscribers: 1
  counter saw press 1
subscribers: 2
  counter saw press 2
  logger saw press 2
  logger detaching
subscribers: 1
  counter saw press 3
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
#include <cstdio>
#include <string>
#include <vector>

// The seam is an interface with no data and no implementation. It exists so that
// the code under test can be given a stand-in, not so that the program can have
// a taxonomy of classes.
struct Clock {
    virtual ~Clock() = default;
    virtual long long now_millis() const = 0;
};

struct SessionStore {
    virtual ~SessionStore() = default;
    virtual void save(const std::string &token, long long expires_at) = 0;
    virtual std::size_t count() const = 0;
};

// The class under test. It takes what it needs as constructor arguments, so
// there is nothing to configure, no singleton to reset, and no framework
// involved: dependency injection is just a parameter list.
class Login {
public:
    Login(const Clock &clock, SessionStore &store) : clock_(clock), store_(store) {}

    std::string log_in(const std::string &user) {
        const std::string token = "token-for-" + user;
        store_.save(token, clock_.now_millis() + lifetime_ms);
        return token;
    }

private:
    static constexpr long long lifetime_ms = 3600000;

    const Clock &clock_;
    SessionStore &store_;
};

// The real implementations.
struct SystemClock : Clock {
    long long now_millis() const override { return 1000; }
};

struct MemoryStore : SessionStore {
    void save(const std::string &token, long long expires_at) override {
        entries.push_back({token, expires_at});
    }

    std::size_t count() const override { return entries.size(); }

    std::vector<std::pair<std::string, long long>> entries;
};

// The test double. A fixed clock makes the expiry a number the test can assert
// instead of a range it has to guess at.
struct FixedClock : Clock {
    long long fixed = 0;
    long long now_millis() const override { return fixed; }
};

int main() {
    FixedClock clock;
    clock.fixed = 500;
    MemoryStore store;
    Login login{clock, store};

    const std::string token = login.log_in("lucas");
    std::printf("token   = %s\n", token.c_str());
    std::printf("stored  = %zu\n", store.count());
    std::printf("expires = %lld\n", store.entries[0].second);
    return 0;
}
```

```text
token   = token-for-lucas
stored  = 1
expires = 3600500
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
#include <cstdio>
#include <memory>
#include <string>
#include <utility>
#include <vector>

struct Shape {
    virtual ~Shape() = default;
    virtual int area() const = 0;
    virtual std::string name() const = 0;
};

struct Square : Shape {
    int side = 0;
    int area() const override { return side * side; }
    std::string name() const override { return "square"; }
};

struct Rectangle : Shape {
    int width = 0;
    int height = 0;
    int area() const override { return width * height; }
    std::string name() const override { return "rectangle"; }
};

// The factory. The caller names a shape and receives a pointer to the base; the
// concrete type is decided in this function and nowhere else, which is what lets
// the set of shapes grow without a single caller changing.
std::unique_ptr<Shape> make_shape(const std::string &kind, int a, int b) {
    if (kind == "square") {
        auto shape = std::make_unique<Square>();
        shape->side = a;
        return shape;
    }
    if (kind == "rectangle") {
        auto shape = std::make_unique<Rectangle>();
        shape->width = a;
        shape->height = b;
        return shape;
    }
    return nullptr;
}

int main() {
    const std::vector<std::pair<std::string, std::pair<int, int>>> requests{
        {"square", {4, 0}},
        {"rectangle", {3, 5}},
        {"circle", {2, 0}},
    };

    for (const auto &request : requests) {
        auto shape = make_shape(request.first, request.second.first,
                                request.second.second);
        if (shape == nullptr) {
            std::printf("%-10s -> not a shape this factory knows\n", request.first.c_str());
            continue;
        }
        std::printf("%-10s -> %-10s area %d\n", request.first.c_str(),
                    shape->name().c_str(), shape->area());
    }
    return 0;
}
```

```text
square     -> square     area 16
rectangle  -> rectangle  area 15
circle     -> not a shape this factory knows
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
/* ===== counter.hpp ===== */
#ifndef COUNTER_HPP
#define COUNTER_HPP

#include <memory>

class Counter {
public:
    Counter();
    ~Counter();

    // The one real cost of pimpl: the compiler cannot generate these, because
    // copying an Impl needs the complete type and Impl is not complete here.
    // Writing them in the .cpp is the whole of the work.
    Counter(const Counter &other);
    Counter &operator=(const Counter &other);
    Counter(Counter &&) noexcept;
    Counter &operator=(Counter &&) noexcept;

    void increment();
    int value() const;

private:
    struct Impl;
    std::unique_ptr<Impl> impl_;
};

#endif

/* ===== counter.cpp ===== */
#include "counter.hpp"

#include <vector>

// The implementation, complete in this file and nowhere else.
struct Counter::Impl {
    int count = 0;
    std::vector<int> history;
};

Counter::Counter() : impl_(std::make_unique<Impl>()) {}

Counter::~Counter() = default;

// The deep copy. `*other.impl_` copies the Impl itself, which is only possible
// here, where the compiler knows what an Impl is.
Counter::Counter(const Counter &other)
    : impl_(std::make_unique<Impl>(*other.impl_)) {}

Counter &Counter::operator=(const Counter &other) {
    if (this != &other) {
        *impl_ = *other.impl_;
    }
    return *this;
}

Counter::Counter(Counter &&) noexcept = default;
Counter &Counter::operator=(Counter &&) noexcept = default;

void Counter::increment() {
    impl_->count += 1;
    impl_->history.push_back(impl_->count);
}

int Counter::value() const { return impl_->count; }

/* ===== main.cpp ===== */
#include <cstdio>

#include "counter.hpp"

int main() {
    Counter first;
    first.increment();
    first.increment();

    // A real copy: the copy owns its own Impl, so incrementing one cannot touch
    // the other. Had the copy been the defaulted one the compiler would have
    // refused to generate, this would not compile at all.
    Counter second = first;
    second.increment();

    std::printf("first  = %d\n", first.value());
    std::printf("second = %d\n", second.value());

    Counter third;
    third = first;
    third.increment();

    std::printf("third  = %d\n", third.value());
    std::printf("first  = %d, unchanged\n", first.value());
    return 0;
}
```

```text
first  = 2
second = 3
third  = 3
first  = 2, unchanged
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
#include <cstdio>
#include <functional>
#include <utility>

// A third way to express a policy: erase the type instead of naming it or
// inheriting from it. One Order type holds any callable, at the price of an
// indirect call -- the same price the virtual version pays.
class Order {
public:
    using Policy = std::function<int(int)>;

    explicit Order(Policy policy) : policy_(std::move(policy)) {}

    void add(int grams) { grams_ += grams; }

    void set_policy(Policy policy) { policy_ = std::move(policy); }

    int shipping() const { return policy_(grams_); }

private:
    Policy policy_;
    int grams_ = 0;
};

int main() {
    Order flat{[](int grams) {
        (void)grams;
        return 200;
    }};
    Order weight{[](int grams) { return grams * 3; }};

    flat.add(400);
    weight.add(400);

    std::printf("std::function, flat   = %d\n", flat.shipping());
    std::printf("std::function, weight = %d\n", weight.shipping());

    // The advantage this has over the template version: the policy can be
    // replaced after construction, because the type did not change.
    Order changeable{[](int grams) { return grams; }};
    changeable.add(400);
    std::printf("before the swap       = %d\n", changeable.shipping());

    changeable.set_policy([](int grams) { return grams / 2; });
    std::printf("after the swap        = %d\n", changeable.shipping());
    return 0;
}
```

```text
std::function, flat   = 200
std::function, weight = 1200
before the swap       = 400
after the swap        = 200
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
#include <cstdio>
#include <memory>
#include <vector>

struct Shape {
    virtual ~Shape() = default;
    virtual int area() const = 0;
    virtual const char *name() const = 0;
};

struct Square : Shape {
    int side = 0;
    int area() const override { return side * side; }
    const char *name() const override { return "square"; }
};

struct Rectangle : Shape {
    int width = 0;
    int height = 0;
    int area() const override { return width * height; }
    const char *name() const override { return "rectangle"; }
};

int main() {
    // A container of unique_ptr is the fix for the slicing in the listing above.
    // The vector holds pointers, so the derived part is not cut off, and the
    // ownership is still automatic -- the shapes are destroyed when the vector
    // is.
    std::vector<std::unique_ptr<Shape>> shapes;

    auto square = std::make_unique<Square>();
    square->side = 4;
    shapes.push_back(std::move(square));

    auto rectangle = std::make_unique<Rectangle>();
    rectangle->width = 3;
    rectangle->height = 5;
    shapes.push_back(std::move(rectangle));

    int total = 0;
    for (const auto &shape : shapes) {
        std::printf("%-10s area %d\n", shape->name(), shape->area());
        total += shape->area();
    }
    std::printf("total area %d\n", total);
    return 0;
}
```

```text
square     area 16
rectangle  area 15
total area 31
```

The total is 31 — 16 for the square and 15 for the rectangle — which is the sum
of the areas the overrides actually returned. Compare that with the sliced
version, where both would have reported 0 and the total would have been 0 as
well: a wrong answer that compiles, runs, and prints a number.

:::
