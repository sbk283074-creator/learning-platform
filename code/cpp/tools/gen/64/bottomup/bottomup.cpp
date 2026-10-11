// Top-down memoisation and bottom-up tabulation fill in the same table. What
// separates them is what each one has to hold while it does, and here that is
// counted: heap allocations, bytes, slots and recursion depth.
#include <cstddef>
#include <cstdio>
#include <cstdlib>
#include <map>
#include <new>
#include <vector>

namespace {
long long g_allocs = 0;
long long g_bytes = 0;
long long g_depth = 0;
long long g_max_depth = 0;
}  // namespace

// Counting the allocator is the only way to say what a table costs without
// guessing at node sizes. These two must live at global scope.
void* operator new(std::size_t n) {
    ++g_allocs;
    g_bytes += static_cast<long long>(n);
    void* p = std::malloc(n);
    if (p == nullptr) throw std::bad_alloc();
    return p;
}

void operator delete(void* p) noexcept { std::free(p); }
void operator delete(void* p, std::size_t) noexcept { std::free(p); }

namespace {
unsigned long long memo_exact(int n, std::map<int, unsigned long long>& m) {
    ++g_depth;
    if (g_depth > g_max_depth) g_max_depth = g_depth;
    if (n < 2) {
        --g_depth;
        return static_cast<unsigned long long>(n);
    }
    auto it = m.find(n);
    if (it != m.end()) {
        --g_depth;
        return it->second;
    }
    const unsigned long long v = memo_exact(n - 1, m) + memo_exact(n - 2, m);
    m[n] = v;
    --g_depth;
    return v;
}

unsigned long long table_exact(int n) {
    std::vector<unsigned long long> f(static_cast<std::size_t>(n) + 1, 0);
    f[1] = 1;
    for (int i = 2; i <= n; ++i)
        f[static_cast<std::size_t>(i)] =
            f[static_cast<std::size_t>(i - 1)] + f[static_cast<std::size_t>(i - 2)];
    return f[static_cast<std::size_t>(n)];
}

unsigned long long rolling_exact(int n) {
    unsigned long long a = 0, b = 1;
    for (int i = 2; i <= n; ++i) {
        const unsigned long long next = a + b;
        a = b;
        b = next;
    }
    return b;
}

unsigned long long rolling_mod(long long n) {
    const unsigned long long mod = 1000000007ULL;
    unsigned long long a = 0, b = 1;
    for (long long i = 2; i <= n; ++i) {
        const unsigned long long next = (a + b) % mod;
        a = b;
        b = next;
    }
    return b;
}
}  // namespace

int main() {
    const int n = 90;

    g_allocs = 0;
    g_bytes = 0;
    g_max_depth = 0;
    std::map<int, unsigned long long> m;
    const unsigned long long a = memo_exact(n, m);
    const long long memo_allocs = g_allocs;
    const long long memo_bytes = g_bytes;
    const long long memo_depth = g_max_depth;
    const std::size_t memo_entries = m.size();

    g_allocs = 0;
    g_bytes = 0;
    const unsigned long long b = table_exact(n);
    const long long table_allocs = g_allocs;
    const long long table_bytes = g_bytes;

    g_allocs = 0;
    g_bytes = 0;
    const unsigned long long c = rolling_exact(n);
    const long long rolling_allocs = g_allocs;

    if (a != b || a != c) {
        std::printf("the three forms disagree, which cannot happen\n");
        return 1;
    }

    std::printf("n = %d\n", n);
    std::printf("%16s %22s %10s %10s %9s %9s\n", "form", "value", "allocs",
                "bytes", "slots", "depth");
    std::printf("%16s %22llu %10lld %10lld %9zu %9lld\n", "top-down memo", a,
                memo_allocs, memo_bytes, memo_entries, memo_depth);
    std::printf("%16s %22llu %10lld %10lld %9d %9d\n", "bottom-up table", b,
                table_allocs, table_bytes, n + 1, 0);
    std::printf("%16s %22llu %10lld %10d %9d %9d\n", "rolling pair", c,
                rolling_allocs, 0, 2, 0);

    const long long big = 10000000;
    g_allocs = 0;
    const unsigned long long d = rolling_mod(big);
    std::printf("\nn = %lld, modulo 1000000007: the rolling pair returns %llu\n",
                big, d);
    std::printf("it allocated %lld times and held 2 slots, whatever n is\n",
                g_allocs);
}
