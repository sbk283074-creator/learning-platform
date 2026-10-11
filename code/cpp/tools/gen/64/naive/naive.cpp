// The recursive Fibonacci everybody writes first, with its call tree counted.
//
// The count is the point. It is exponential in n, which is what makes the naive
// recurrence useless past a few dozen -- and the two columns on the right say
// why. The work is a fixed multiple of the answer, and the answer grows by phi.
#include <cstdio>
#include <initializer_list>

namespace {
long long g_calls = 0;

long long fib(int n) {
    ++g_calls;
    if (n < 2) return n;
    return fib(n - 1) + fib(n - 2);
}
}  // namespace

int main() {
    std::printf("%6s %16s %16s %14s %10s\n", "n", "calls", "value", "calls/value",
                "growth");
    long long previous = 0;
    for (int n : {10, 15, 20, 25, 30, 35}) {
        g_calls = 0;
        const long long value = fib(n);
        const long long calls = g_calls;
        const double per_value =
            static_cast<double>(calls) / static_cast<double>(value);
        if (previous > 0)
            std::printf("%6d %16lld %16lld %14.3f %10.3f\n", n, calls, value,
                        per_value,
                        static_cast<double>(calls) / static_cast<double>(previous));
        else
            std::printf("%6d %16lld %16lld %14.3f %10s\n", n, calls, value,
                        per_value, "-");
        previous = calls;
    }

    const double phi = 1.618033988749895;
    std::printf("\ngrowth is calls(n) / calls(n-5); phi^5 is %.3f\n",
                phi * phi * phi * phi * phi);
}
