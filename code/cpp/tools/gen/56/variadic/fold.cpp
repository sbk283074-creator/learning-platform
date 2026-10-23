#include <concepts>
#include <cstdio>

// A fold expression replaces the recursive template that used to be needed for
// this: `(numbers + ... + 0)` expands to `n1 + (n2 + (n3 + 0))`, with the `0`
// as the identity for the empty pack.
template <typename... Numbers>
constexpr auto total(Numbers... numbers) {
    return (numbers + ... + 0);
}

template <typename... Numbers>
constexpr auto product(Numbers... numbers) {
    return (numbers * ... * 1);
}

// A fold over a comma operator runs the same action once per element. The
// constraint is here because the body prints with %d, and a fold makes it very
// easy to forget that a template accepts anything.
template <std::integral... Values>
void print_ints(const Values &...values) {
    ((std::printf("%d ", static_cast<int>(values))), ...);
    std::printf("\n");
}

static_assert(total(1, 2, 3, 4) == 10, "the fold sums");
static_assert(product(1, 2, 3, 4) == 24, "and multiplies");
static_assert(total() == 0, "the empty fold takes the identity");
static_assert(product() == 1, "as does this one");

int main() {
    std::printf("total(1,2,3,4)   = %d\n", total(1, 2, 3, 4));
    std::printf("product(1,2,3,4) = %d\n", product(1, 2, 3, 4));
    std::printf("total()          = %d\n", total());
    print_ints(3, 1, 4, 1, 5);
    return 0;
}
