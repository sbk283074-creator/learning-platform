// Three ways to look a key up, compared by the operation each one actually
// performs: comparisons for the tree, a hash and an equality test for the table,
// comparisons again for the sorted array -- but over a much smaller range.
#include <algorithm>
#include <chrono>
#include <cstddef>
#include <cstdio>
#include <map>
#include <unordered_map>
#include <vector>

namespace {
constexpr std::size_t KEYS = 200000;
constexpr std::size_t QUERIES = 200000;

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

struct Xorshift {
    unsigned long long s;
    explicit Xorshift(unsigned long long seed) : s(seed) {}
    unsigned long long next() {
        s ^= s << 13;
        s ^= s >> 7;
        s ^= s << 17;
        return s;
    }
};

std::vector<int> g_keys;
std::vector<int> g_queries;

double best_millis(int reps, long long (*job)()) {
    using clock = std::chrono::steady_clock;
    double best = 1e18;
    for (int r = 0; r < reps; ++r) {
        const auto t0 = clock::now();
        const long long found = job();
        const auto t1 = clock::now();
        if (found < 0) std::printf("impossible\n");
        const double ms = std::chrono::duration<double, std::milli>(t1 - t0).count();
        if (ms < best) best = ms;
    }
    return best;
}

std::map<int, int, CountingLess> g_map;
std::unordered_map<int, int, CountingHash, CountingEqual> g_table;
std::vector<int> g_sorted;

long long by_map() {
    long long found = 0;
    for (int key : g_queries)
        if (g_map.find(key) != g_map.end()) ++found;
    return found;
}

long long by_table() {
    long long found = 0;
    for (int key : g_queries)
        if (g_table.find(key) != g_table.end()) ++found;
    return found;
}

long long by_sorted_array() {
    long long found = 0;
    for (int key : g_queries) {
        std::size_t lo = 0, hi = g_sorted.size();
        while (lo < hi) {
            ++g_comparisons;
            const std::size_t mid = lo + (hi - lo) / 2;
            if (g_sorted[mid] < key)
                lo = mid + 1;
            else
                hi = mid;
        }
        if (lo < g_sorted.size() && g_sorted[lo] == key) ++found;
    }
    return found;
}
}  // namespace

int main() {
    Xorshift rng(20261011ULL);
    g_keys.resize(KEYS);
    for (std::size_t i = 0; i < KEYS; ++i)
        g_keys[i] = static_cast<int>(rng.next() % (KEYS * 4));
    g_queries.resize(QUERIES);
    for (std::size_t i = 0; i < QUERIES; ++i)
        g_queries[i] = static_cast<int>(rng.next() % (KEYS * 4));

    for (int key : g_keys) {
        g_map[key] = key;
        g_table[key] = key;
    }
    g_sorted = g_keys;
    std::sort(g_sorted.begin(), g_sorted.end());

    long long found_map = 0, found_table = 0, found_array = 0;
    g_comparisons = 0;
    found_map = by_map();
    const long long map_comparisons = g_comparisons;
    g_hashes = 0;
    g_equalities = 0;
    found_table = by_table();
    const long long table_hashes = g_hashes;
    const long long table_equalities = g_equalities;
    g_comparisons = 0;
    found_array = by_sorted_array();
    const long long array_comparisons = g_comparisons;

    if (found_map != found_table || found_map != found_array) {
        std::printf("the three disagree, which cannot happen\n");
        return 1;
    }

    std::printf("%zu keys, %zu lookups, all three find %lld\n", KEYS, QUERIES,
                found_map);
    std::printf("%18s %14s %12s %12s\n", "structure", "comparisons", "hashes",
                "equalities");
    std::printf("%18s %14lld %12d %12d\n", "std::map", map_comparisons, 0, 0);
    std::printf("%18s %14d %12lld %12lld\n", "unordered_map", 0, table_hashes,
                table_equalities);
    std::printf("%18s %14lld %12d %12d\n", "sorted vector", array_comparisons, 0, 0);

    const double map_per = static_cast<double>(map_comparisons) / QUERIES;
    const double array_per = static_cast<double>(array_comparisons) / QUERIES;
    std::printf("\nper lookup: %.1f comparisons for the tree, %.1f for the "
                "sorted array\n",
                map_per, array_per);
    std::printf("the sorted array needed fewer comparisons: %s\n",
                array_comparisons < map_comparisons ? "yes" : "no");

    const double ms_map = best_millis(5, by_map);
    const double ms_table = best_millis(5, by_table);
    const double ms_array = best_millis(5, by_sorted_array);
    for (const double threshold : {2.0, 8.0}) {
        std::printf("the sorted array is at least %.0fx faster than the tree: %s\n",
                    threshold, ms_map / ms_array >= threshold ? "yes" : "no");
        std::printf("the hash table is at least %.0fx faster than the tree: %s\n",
                    threshold, ms_map / ms_table >= threshold ? "yes" : "no");
    }
}
