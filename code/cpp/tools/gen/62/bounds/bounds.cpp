// Searching a sorted vector of a million values with the binary-search family.
#include <algorithm>
#include <cstdio>
#include <string>
#include <vector>

namespace {
long long g_compares = 0;
}  // namespace

struct Counted {
    int value;
};

// One comparator, both argument orders -- that is what the binary-search family
// needs: lower_bound calls comp(element, value), upper_bound calls comp(value,
// element).
struct LessValue {
    bool operator()(const Counted& a, int b) const {
        ++g_compares;
        return a.value < b;
    }
    bool operator()(int a, const Counted& b) const {
        ++g_compares;
        return a < b.value;
    }
};

int main() {
    const int n = 1000000;
    std::vector<Counted> v;
    v.reserve(static_cast<std::size_t>(n));
    for (int i = 0; i < n; ++i)
        v.push_back(Counted{i * 2});  // even values, sorted, one gap between

    const int present = 500000;  // v[250000]
    const int absent = 500001;   // in the gap
    const LessValue less;

    std::printf("%-16s %14s %22s\n", "operation", "comparisons", "result");

    g_compares = 0;
    auto lb = std::lower_bound(v.begin(), v.end(), present, less);
    const long long lb_cmp = g_compares;

    g_compares = 0;
    auto ub = std::upper_bound(v.begin(), v.end(), present, less);
    const long long ub_cmp = g_compares;

    g_compares = 0;
    auto er = std::equal_range(v.begin(), v.end(), present, less);
    const long long er_cmp = g_compares;

    g_compares = 0;
    const bool bs = std::binary_search(v.begin(), v.end(), present, less);
    const long long bs_cmp = g_compares;

    const auto index = static_cast<long>(lb - v.begin());
    const auto index2 = static_cast<long>(ub - v.begin());
    std::printf("%-16s %14lld %22s\n", "lower_bound", lb_cmp,
                ("v[" + std::to_string(index) + "] = " +
                 std::to_string(lb->value)).c_str());
    std::printf("%-16s %14lld %22s\n", "upper_bound", ub_cmp,
                ("v[" + std::to_string(index2) + "] = " +
                 std::to_string(ub->value)).c_str());
    std::printf("%-16s %14lld %22s\n", "equal_range", er_cmp,
                er.first != er.second ? "one match" : "none");
    std::printf("%-16s %14lld %22s\n", "binary_search", bs_cmp,
                bs ? "true" : "false");

    g_compares = 0;
    const auto lb2 = std::lower_bound(v.begin(), v.end(), absent, less);
    const long long lb2_cmp = g_compares;
    std::printf("\nabsent value %d: lower_bound made %lld comparisons and "
                "landed on %d\n",
                absent, lb2_cmp, lb2->value);
}
