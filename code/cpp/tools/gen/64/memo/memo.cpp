// Memoisation: compute each subproblem once. The three tables below store the
// same answers; what differs is what one lookup costs, and every lookup cost
// here is counted rather than timed.
//
// Values are taken modulo 1000000007. Below n = 44 that is the true Fibonacci
// number, so the small-n table can be read as exact.
#include <cmath>
#include <cstddef>
#include <cstdio>
#include <initializer_list>
#include <map>
#include <unordered_map>
#include <vector>

namespace {
constexpr unsigned long long MOD = 1000000007ULL;

long long g_calls = 0;
long long g_comparisons = 0;
long long g_hashes = 0;
long long g_equalities = 0;

struct CountingLess {
    bool operator()(int a, int b) const {
        ++g_comparisons;
        return a < b;
    }
};

struct CountingHash {
    std::size_t operator()(int k) const {
        ++g_hashes;
        return static_cast<std::size_t>(k);
    }
};

struct CountingEqual {
    bool operator()(int a, int b) const {
        ++g_equalities;
        return a == b;
    }
};

using MapTable = std::map<int, unsigned long long, CountingLess>;
using UmapTable =
    std::unordered_map<int, unsigned long long, CountingHash, CountingEqual>;

unsigned long long naive(int n) {
    ++g_calls;
    if (n < 2) return static_cast<unsigned long long>(n);
    return (naive(n - 1) + naive(n - 2)) % MOD;
}

unsigned long long memo_map(int n, MapTable& m) {
    ++g_calls;
    if (n < 2) return static_cast<unsigned long long>(n);
    auto it = m.find(n);
    if (it != m.end()) return it->second;
    const unsigned long long v = (memo_map(n - 1, m) + memo_map(n - 2, m)) % MOD;
    m[n] = v;
    return v;
}

unsigned long long memo_umap(int n, UmapTable& m) {
    ++g_calls;
    if (n < 2) return static_cast<unsigned long long>(n);
    auto it = m.find(n);
    if (it != m.end()) return it->second;
    const unsigned long long v = (memo_umap(n - 1, m) + memo_umap(n - 2, m)) % MOD;
    m[n] = v;
    return v;
}

unsigned long long memo_vector(int n, std::vector<unsigned long long>& table,
                               std::vector<char>& known) {
    ++g_calls;
    if (n < 2) return static_cast<unsigned long long>(n);
    if (known[static_cast<std::size_t>(n)])
        return table[static_cast<std::size_t>(n)];
    const unsigned long long v =
        (memo_vector(n - 1, table, known) + memo_vector(n - 2, table, known)) % MOD;
    known[static_cast<std::size_t>(n)] = 1;
    table[static_cast<std::size_t>(n)] = v;
    return v;
}
}  // namespace

int main() {
    std::printf("%6s %14s %14s %14s %14s\n", "n", "naive calls", "memo calls",
                "ratio", "value");
    for (int n : {20, 25, 30}) {
        g_calls = 0;
        const unsigned long long a = naive(n);
        const long long naive_calls = g_calls;

        g_calls = 0;
        MapTable m;
        const unsigned long long b = memo_map(n, m);
        const long long memo_calls = g_calls;

        std::printf("%6d %14lld %14lld %14.0f %14llu\n", n, naive_calls, memo_calls,
                    static_cast<double>(naive_calls) /
                        static_cast<double>(memo_calls),
                    b);
        if (a != b) {
            std::printf("the two disagree, which cannot happen\n");
            return 1;
        }
    }

    const int n = 10000;
    std::printf("\nn = %d, value modulo %llu\n", n, MOD);
    std::printf("%14s %9s %9s %13s %9s %11s\n", "table", "entries", "calls",
                "comparisons", "hashes", "equalities");

    g_calls = 0;
    g_comparisons = 0;
    MapTable m;
    const unsigned long long via_map = memo_map(n, m);
    const long long map_calls = g_calls;
    const long long map_comparisons = g_comparisons;
    std::printf("%14s %9zu %9lld %13lld %9d %11d\n", "map", m.size(), g_calls,
                g_comparisons, 0, 0);

    g_calls = 0;
    g_hashes = 0;
    g_equalities = 0;
    UmapTable u;
    const unsigned long long via_umap = memo_umap(n, u);
    std::printf("%14s %9zu %9lld %13d %9lld %11lld\n", "unordered_map", u.size(),
                g_calls, 0, g_hashes, g_equalities);

    g_calls = 0;
    std::vector<unsigned long long> table(static_cast<std::size_t>(n) + 1, 0);
    std::vector<char> known(static_cast<std::size_t>(n) + 1, 0);
    const unsigned long long via_vector = memo_vector(n, table, known);
    std::printf("%14s %9zu %9lld %13d %9d %11d\n", "vector", table.size(), g_calls,
                0, 0, 0);

    if (via_map != via_umap || via_map != via_vector) {
        std::printf("the three tables disagree, which cannot happen\n");
        return 1;
    }
    std::printf("\nall three tables return the same value: yes\n");
    std::printf("the map and the hash map hold %zu heap nodes each; the vector "
                "holds one block of %zu slots\n",
                m.size(), table.size());
    std::printf("the ordered map paid %.1f comparisons per call; log2 of its %zu "
                "entries is %.1f\n",
                static_cast<double>(map_comparisons) /
                    static_cast<double>(map_calls),
                m.size(), std::log2(static_cast<double>(m.size())));
}
