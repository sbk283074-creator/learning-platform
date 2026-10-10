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
