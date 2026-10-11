// Is x in this data? A linear scan, a binary search, and a tree lookup.
#include <algorithm>
#include <cstdio>
#include <set>
#include <vector>

namespace {
long long g_compares = 0;
}  // namespace

struct Counted {
    int value;
};

bool operator<(const Counted& a, const Counted& b) {
    ++g_compares;
    return a.value < b.value;
}

int main() {
    const int n = 1000000;
    std::vector<Counted> sorted;
    sorted.reserve(static_cast<std::size_t>(n));
    for (int i = 0; i < n; ++i)
        sorted.push_back(Counted{i * 2});

    std::vector<int> plain;
    plain.reserve(static_cast<std::size_t>(n));
    for (const Counted& c : sorted)
        plain.push_back(c.value);

    // A value that is not present, so every structure has to run to the end.
    const int target = 1000001;

    g_compares = 0;
    int found = 0;
    for (int v : plain) {
        ++g_compares;
        if (v == target) {
            found = 1;
            break;
        }
    }
    const long long linear = g_compares;

    g_compares = 0;
    const bool in_sorted = std::binary_search(sorted.begin(), sorted.end(),
                                              Counted{target});
    const long long binary = g_compares;

    std::set<Counted> tree(sorted.begin(), sorted.end());
    g_compares = 0;
    const bool in_tree = tree.find(Counted{target}) != tree.end();
    const long long tree_cmp = g_compares;

    std::printf("%-24s %14s %10s\n", "structure", "comparisons", "found");
    std::printf("%-24s %14lld %10s\n", "unsorted vector, scan", linear,
                found ? "yes" : "no");
    std::printf("%-24s %14lld %10s\n", "sorted vector, binary_search", binary,
                in_sorted ? "yes" : "no");
    std::printf("%-24s %14lld %10s\n", "std::set, find", tree_cmp,
                in_tree ? "yes" : "no");
    std::printf("\nn = %d, and the value searched for is absent\n", n);
}
