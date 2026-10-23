// A length that fits, in a type that does not.
//
// The wire carries a 64-bit length. The code that copies the body keeps it in an
// `int`, because that is what the buffer index is, and the conversion is
// silent -- it is one of the "usual arithmetic conversions", so it produces no
// warning even under `-Wall -Wextra -Werror`. A length of 2^32 + 8 arrives,
// becomes 8, passes every check written against the small number, and the copy
// that follows is not the copy anybody reasoned about.
//
// The consequence the table makes visible is a collision: two lengths that are
// not equal narrow to the same `int`, so no check performed on the narrowed
// value can tell them apart. This is the sibling of the wrapped multiplication
// -- the multiplication wraps, the conversion truncates, and both produce a
// small number that a size check accepts. Nothing here is undefined, which is
// why a sanitizer does not catch it either.
#include <cstddef>
#include <cstdint>
#include <cstdio>

namespace {
// What the code does: keep a 64-bit length in an `int`.
int as_int(std::uint64_t length) {
    return static_cast<int>(length);
}

// What it should do: refuse the ones that do not fit.
bool fits_in_int(std::uint64_t length) {
    return length <= 0x7FFFFFFFu;
}
}  // namespace

int main() {
    const std::uint64_t cases[] = {
        8ULL,
        64ULL,
        0x7FFFFFFFULL,
        0x80000000ULL,
        0x100000000ULL + 8ULL,
        0x1FFFFFFFFULL,
        0xFFFFFFFFFFFFFFFFULL,
    };
    const std::size_t n = sizeof(cases) / sizeof(cases[0]);

    std::printf("a 64-bit length, narrowed to the int a buffer index uses\n\n");
    std::printf("%22s %14s %9s\n", "declared length", "as int", "fits?");

    long long accepted = 0;
    long long refused = 0;
    long long collisions = 0;
    for (std::size_t i = 0; i < n; ++i) {
        const std::uint64_t length = cases[i];
        const int narrowed = as_int(length);
        const bool fits = fits_in_int(length);
        if (fits) {
            ++accepted;
        } else {
            ++refused;
        }
        // Does any *other* length in the list narrow to the same value?
        bool collides = false;
        for (std::size_t j = 0; j < n; ++j) {
            if (j != i && as_int(cases[j]) == narrowed) collides = true;
        }
        if (collides) ++collisions;
        std::printf("%22llu %14d %9s\n",
                    static_cast<unsigned long long>(length), narrowed,
                    fits ? "yes" : "no");
    }

    std::printf("\nthe range check accepted %lld of the %zu lengths\n", accepted, n);
    std::printf("it refused %lld\n", refused);
    std::printf("the length that arrives as 2^32 + 8 becomes %d\n",
                as_int(0x100000000ULL + 8ULL));
    std::printf("and the length 8 becomes %d as well\n", as_int(8ULL));
    std::printf("two different declared lengths narrow to the same int: %s\n",
                as_int(8ULL) == as_int(0x100000000ULL + 8ULL) ? "yes" : "no");
    std::printf("so a check on the narrowed value cannot tell them apart: %s\n",
                collisions > 0 ? "yes" : "no");
    std::printf("and the 2^32 + 8-byte message is copied as %d bytes\n",
                as_int(0x100000000ULL + 8ULL));
}
