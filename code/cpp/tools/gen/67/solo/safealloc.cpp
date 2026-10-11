// The fix, and what it costs.
//
// The wrapped multiplication from the earlier block has a one-line fix:
// `__builtin_mul_overflow` asks whether the product fits rather than whether the
// result looks small. A check has two failure modes, though -- refusing
// something it should accept, and accepting something it should refuse -- and a
// fix that only moves the failure is not a fix.
//
// So this block counts both. Every count is classified by whether the product
// fits, and the refused ones are classified again by how many items the naive
// allocation would actually have had room for. The rows where the product fits
// and the check accepts are the second failure mode, and there are as many of
// those as there are honest requests -- including one at 2^61 - 1 items, which
// is absurd and still fits.
#include <cstddef>
#include <cstdio>
#include <limits>

namespace {
struct Item {
    char payload[8];
};
constexpr unsigned long long ITEM_BYTES = sizeof(Item);

// The naive calculation: the product, wrapped if it does not fit.
unsigned long long naive_bytes(unsigned long long count) {
    return count * ITEM_BYTES;
}

// How many items the naive allocation actually has room for.
unsigned long long naive_room(unsigned long long count) {
    return naive_bytes(count) / ITEM_BYTES;
}
}  // namespace

int main() {
    const unsigned long long cases[] = {
        0ULL,
        1ULL,
        16ULL,
        1ULL << 20,
        1ULL << 40,
        (1ULL << 61) - 1,
        1ULL << 61,
        (1ULL << 61) + 1,
        std::numeric_limits<unsigned long long>::max(),
    };
    const std::size_t n = sizeof(cases) / sizeof(cases[0]);

    std::printf("sizeof(Item) = %llu bytes; the product fits up to count = %llu\n\n",
                ITEM_BYTES,
                std::numeric_limits<unsigned long long>::max() / ITEM_BYTES);
    std::printf("%22s %21s %21s %9s\n", "count", "naive", "room for", "checked");

    long long overflowed = 0;
    long long accepted = 0;
    long long accepted_that_wrap = 0;
    long long shorted = 0;
    unsigned long long worst_shortfall = 0;
    unsigned long long largest_accepted = 0;
    for (std::size_t i = 0; i < n; ++i) {
        const unsigned long long count = cases[i];
        unsigned long long exact = 0;
        const bool wraps = __builtin_mul_overflow(count, ITEM_BYTES, &exact);
        const bool checked = !wraps;
        const unsigned long long room = naive_room(count);

        if (wraps) ++overflowed;
        if (checked) {
            ++accepted;
            if (count > largest_accepted) largest_accepted = count;
            if (wraps) ++accepted_that_wrap;
        } else if (room < count) {
            ++shorted;
            const unsigned long long gap = count - room;
            if (gap > worst_shortfall) worst_shortfall = gap;
        }

        std::printf("%22llu %21llu %21llu %9s\n", count, naive_bytes(count), room,
                    checked ? "accept" : "reject");
    }

    std::printf("\nthe multiplication overflowed in %lld of the %zu cases\n",
                overflowed, n);
    std::printf("the check accepted %lld and refused %lld\n", accepted,
                static_cast<long long>(n) - accepted);
    std::printf("the largest count it accepted is %llu items (2^61 - 1)\n",
                largest_accepted);
    std::printf("every accepted count has a product that fits: %s\n",
                accepted_that_wrap == 0 ? "yes" : "no");
    std::printf("of the refused ones, %lld would have been sized for fewer items "
                "than asked\n", shorted);
    std::printf("the worst shortfall is %llu items\n", worst_shortfall);
    std::printf("so the check refuses the wrap and keeps every fit: %s\n",
                accepted_that_wrap == 0 && shorted == overflowed ? "yes" : "no");
}
