#include <climits>
#include <cstddef>
#include <cstdio>

// static_assert is checked while the file is being compiled, not while the
// program runs. It costs nothing at run time and it cannot be skipped by a
// test suite that forgets to run.
static_assert(sizeof(char) == 1, "a byte is a byte");
static_assert(CHAR_BIT == 8, "this book assumes 8-bit bytes");
static_assert(sizeof(int) >= 2, "int is at least 16 bits");

// A computed constant is allowed too, as long as the compiler can work it out
// without running anything.
constexpr int max_slots = 64;
static_assert(max_slots * sizeof(int) <= 4096, "the slot table must fit a page");

// The idiom worth stealing: make an assumption a named constant, assert it
// once, and then use the name everywhere instead of the number.
constexpr std::size_t header_bytes = 16;
static_assert(header_bytes % alignof(int) == 0, "the header must keep int aligned");

int main() {
    std::printf("max_slots = %d\n", max_slots);
    std::printf("header_bytes = %zu\n", header_bytes);
    std::printf("every static_assert held while this file was compiled\n");
    return 0;
}
