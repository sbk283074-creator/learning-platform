#include <cstdio>

// constexpr lets one function serve both purposes: a constant the compiler can
// use, and a call the program can make at run time. Nothing is duplicated, so
// the two cannot drift apart.
constexpr long long fib(int n) {
    long long previous = 0;
    long long current = 1;
    for (int i = 0; i < n; ++i) {
        const long long next = previous + current;
        previous = current;
        current = next;
    }
    return previous;
}

static_assert(fib(0) == 0, "the zeroth is 0");
static_assert(fib(1) == 1, "the first is 1");
static_assert(fib(10) == 55, "the tenth is 55");
static_assert(fib(50) == 12586269025LL, "and the fiftieth is already large");

int main() {
    std::printf("fib(10) = %lld\n", fib(10));
    std::printf("fib(50) = %lld\n", fib(50));
    std::printf("fib(90) = %lld\n", fib(90));
    return 0;
}
