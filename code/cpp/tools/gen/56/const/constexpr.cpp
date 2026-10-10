#include <cstdio>

// A constexpr function may be evaluated at compile time when its arguments are
// constants -- and at run time otherwise. It is a permission, not an obligation.
constexpr int factorial(int n) {
    int result = 1;
    for (int i = 2; i <= n; ++i) {
        result *= i;
    }
    return result;
}

// consteval is the obligation: this function may ONLY be evaluated while the
// file is being compiled, so a runtime argument is not a slow call, it is an
// error.
consteval int square(int n) { return n * n; }

// Where the language demands a constant expression, both of these qualify.
static_assert(factorial(5) == 120, "5! is 120");
static_assert(square(9) == 81, "9 squared is 81");

// And a constant expression can size an array, which is the oldest use of all.
constexpr int table_size = factorial(4);
constexpr int table[table_size] = {};

int main() {
    std::printf("factorial(5) as a constant  = %d\n", factorial(5));

    int n = 6;  // not a constant expression
    std::printf("factorial(6) at run time    = %d\n", factorial(n));

    std::printf("square(9) folded at compile = %d\n", square(9));
    std::printf("table_size                  = %d\n", table_size);
    std::printf("sizeof(table)               = %zu\n", sizeof(table));
    return 0;
}
