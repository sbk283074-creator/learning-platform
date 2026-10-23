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
