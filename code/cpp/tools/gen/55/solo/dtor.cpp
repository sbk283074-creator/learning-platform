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
