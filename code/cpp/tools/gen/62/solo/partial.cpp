// The k smallest values: a full sort, a partial sort, and a selection.
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <vector>

namespace {
long long g_compares = 0;

unsigned next_random(unsigned& x) {
    x ^= x << 13;
    x ^= x >> 17;
    x ^= x << 5;
    return x;
}
}  // namespace

struct Counted {
    int value;
};

bool operator<(const Counted& a, const Counted& b) {
    ++g_compares;
    return a.value < b.value;
}

std::vector<Counted> make_data(int n, unsigned seed) {
    std::vector<Counted> v;
    v.reserve(static_cast<std::size_t>(n));
    unsigned x = seed;
    for (int i = 0; i < n; ++i)
        v.push_back(Counted{static_cast<int>(next_random(x) % 100000000u)});
    return v;
}

long long count_sort(std::vector<Counted> v) {
    g_compares = 0;
    std::sort(v.begin(), v.end());
    return g_compares;
}

long long count_partial(std::vector<Counted> v, int k) {
    g_compares = 0;
    std::partial_sort(v.begin(), v.begin() + k, v.end());
    return g_compares;
}

long long count_nth(std::vector<Counted> v, int k) {
    g_compares = 0;
    std::nth_element(v.begin(), v.begin() + k, v.end());
    return g_compares;
}

int main() {
    const int n = 100000;
    const std::vector<Counted> data = make_data(n, 31337u);
    const long long full = count_sort(data);

    std::printf("%10s %14s %14s %14s %12s\n", "k", "full sort",
                "partial_sort", "nth_element", "n*log2(k)");
    for (int k : {10, 100, 1000, 10000}) {
        const double target = n * std::log2(static_cast<double>(k));
        std::printf("%10d %14lld %14lld %14lld %12.0f\n", k, full,
                    count_partial(data, k), count_nth(data, k), target);
    }

    // The answers must agree, or the comparison counts are meaningless.
    // nth_element does not sort its prefix, so check the property it promises:
    // the element at k is the one that belongs there.
    std::vector<Counted> reference = data;
    std::sort(reference.begin(), reference.end());

    std::vector<Counted> a = data;
    std::partial_sort(a.begin(), a.begin() + 10, a.end());
    int agree = 1;
    for (int i = 0; i < 10; ++i)
        if (a[static_cast<std::size_t>(i)].value !=
            reference[static_cast<std::size_t>(i)].value)
            agree = 0;

    std::vector<Counted> b = data;
    std::nth_element(b.begin(), b.begin() + 10, b.end());
    const int at_k = b[10].value == reference[10].value;

    std::printf("\nthe ten smallest agree: %s\n", agree ? "yes" : "no");
    std::printf("nth_element put the right value at index 10: %s\n",
                at_k ? "yes" : "no");
}
