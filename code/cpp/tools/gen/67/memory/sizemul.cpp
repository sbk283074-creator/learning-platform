// A size calculation that overflows, and the check that catches it.
//
// `count * sizeof(Item)` is the first line of almost every allocation, and on an
// unsigned type it is not undefined behaviour -- it is worse than that. It is
// defined, it wraps, and it produces a small number that passes every check
// anybody thought to write.
//
// The consequence is the classic shape of a heap overflow: the allocation is
// sized for the wrapped value and the loop writes the true one. The block counts
// both, so the defect is visible without allocating anything dangerous.
#include <cstddef>
#include <cstdio>
#include <limits>

namespace {
struct Item {
    char payload[8];
};
constexpr unsigned long long ITEM_BYTES = sizeof(Item);

// The naive calculation. `count * ITEM_BYTES` is unsigned, so it wraps silently.
unsigned long long naive_bytes(unsigned long long count) {
    return count * ITEM_BYTES;
}

// The checked calculation. It asks whether the multiplication fits, rather than
// whether the result looks small.
bool checked_bytes(unsigned long long count, unsigned long long* out) {
    return !__builtin_mul_overflow(count, ITEM_BYTES, out);
}

// How many items the allocation has room for, given what was asked for.
unsigned long long capacity_of(unsigned long long bytes) {
    return bytes / ITEM_BYTES;
}
}  // namespace

int main() {
    const unsigned long long cases[] = {
        16ULL,
        1000ULL,
        1ULL << 60,
        (1ULL << 61) - 1,
        1ULL << 61,
        (1ULL << 61) + 1,
        std::numeric_limits<unsigned long long>::max(),
    };
    const std::size_t n = sizeof(cases) / sizeof(cases[0]);

    std::printf("sizeof(Item) = %llu bytes, unsigned arithmetic wraps silently\n\n",
                ITEM_BYTES);
    std::printf("%22s %21s %7s %8s %21s\n", "count", "naive", "fits?", "checked",
                "room for");

    long long wrapped = 0;
    long long caught = 0;
    unsigned long long worst_missing = 0;
    bool all_smaller = true;
    for (std::size_t i = 0; i < n; ++i) {
        const unsigned long long count = cases[i];
        const unsigned long long naive = naive_bytes(count);
        unsigned long long exact = 0;
        const bool fits = checked_bytes(count, &exact);
        const unsigned long long room = capacity_of(naive);

        if (!fits) {
            ++wrapped;
            ++caught;
            // The true product is count * ITEM_BYTES, which is at least count,
            // so a wrapped value below count is below the true product.
            if (naive >= count) all_smaller = false;
            const unsigned long long missing = count - room;
            if (missing > worst_missing) worst_missing = missing;
        }

        std::printf("%22llu %21llu %7s %8s %21llu\n", count, naive,
                    fits ? "yes" : "no", fits ? "accept" : "reject", room);
    }

    std::printf("\nthe naive calculation produced a value the checked one rejects "
                "in %lld of %zu cases\n", wrapped, n);
    std::printf("the check caught %lld of them\n", caught);
    std::printf("at a count of %llu the allocation has room for %llu items,\n",
                1ULL << 61, capacity_of(naive_bytes(1ULL << 61)));
    std::printf("and the loop writes %llu\n", 1ULL << 61);
    std::printf("the largest shortfall is %llu items\n", worst_missing);
    std::printf("every wrapped value was smaller than the true product: %s\n",
                all_smaller ? "yes" : "no");
    std::printf("a wrapped length is a small number that passes a size check: %s\n",
                capacity_of(naive_bytes(1ULL << 61)) < (1ULL << 61) ? "yes" : "no");
}
