// Three ways to look a key up, compared by the operation each one actually
// performs: comparisons for the tree, a hash and an equality test for the table,
// comparisons again for the sorted array -- but over a much smaller range.
// Only counts are printed. A timing would make this block's output -- and so
// the fence that holds it -- a property of whatever else the machine was doing.
#include <algorithm>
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

    // How much work each structure does, in the one currency that does not
    // depend on the machine. Timed instead, these ratios move by a factor of
    // two or more from run to run on an idle machine, so the timings stay out
    // of the fence and in the prose, where they can be called compiler- and
    // machine-dependent -- which is exactly what they are.
    const long long table_operations = table_hashes + table_equalities;
    const double work_ratio =
        static_cast<double>(map_comparisons) / static_cast<double>(table_operations);
    for (const double threshold : {10.0, 20.0, 50.0}) {
        std::printf("the tree does at least %.0fx the hash table's operations: %s\n",
                    threshold, work_ratio >= threshold ? "yes" : "no");
    }
}
