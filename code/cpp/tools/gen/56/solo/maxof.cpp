#include <concepts>
#include <cstdio>

// A fold cannot express "max" on its own, because max has no identity for an
// empty pack -- there is no value that leaves every other value unchanged. So
// the first argument seeds the answer and the rest are folded into it, which
// also makes the empty call impossible to write.
template <std::integral First, std::integral... Rest>
constexpr First max_of(First first, Rest... rest) {
    First best = first;
    ((best = best < rest ? rest : best), ...);
    return best;
}

static_assert(max_of(3, 1, 4, 1, 5) == 5, "the largest wins");
static_assert(max_of(7) == 7, "one argument is the answer");
static_assert(max_of(-3, -1, -4) == -1, "and it works below zero");

int main() {
    std::printf("max_of(3,1,4,1,5)  = %d\n", max_of(3, 1, 4, 1, 5));
    std::printf("max_of(7)          = %d\n", max_of(7));
    std::printf("max_of(-3,-1,-4)   = %d\n", max_of(-3, -1, -4));
    std::printf("max_of(1L,9L,5L)   = %ld\n", max_of(1L, 9L, 5L));
    return 0;
}
