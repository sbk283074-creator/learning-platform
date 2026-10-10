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
