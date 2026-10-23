// How many comparisons does each sort make?
//
// Every comparison goes through one operator< that bumps a counter, so the
// numbers below are exact. They are also reproducible: a comparison count
// depends on the algorithm and the input, never on the optimiser's mood.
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
        v.push_back(Counted{static_cast<int>(next_random(x) % 1000000u)});
    return v;
}

long long count_insertion(std::vector<Counted> v) {
    g_compares = 0;
    for (std::size_t i = 1; i < v.size(); ++i) {
        Counted key = v[i];
        std::size_t j = i;
        while (j > 0 && key < v[j - 1]) {
            v[j] = v[j - 1];
            --j;
        }
        v[j] = key;
    }
    return g_compares;
}

long long count_std_sort(std::vector<Counted> v) {
    g_compares = 0;
    std::sort(v.begin(), v.end());
    return g_compares;
}

long long count_stable_sort(std::vector<Counted> v) {
    g_compares = 0;
    std::stable_sort(v.begin(), v.end());
    return g_compares;
}

long long count_heap_sort(std::vector<Counted> v) {
    g_compares = 0;
    std::make_heap(v.begin(), v.end());
    std::sort_heap(v.begin(), v.end());
    return g_compares;
}

int main() {
    std::printf("%8s %12s %12s %12s %12s %10s\n", "n", "insertion",
                "std::sort", "stable_sort", "heap_sort", "n*log2(n)");
    for (int n : {1000, 10000, 100000}) {
        const std::vector<Counted> data = make_data(n, 12345u);
        const double nlogn = n * std::log2(static_cast<double>(n));
        const long long s = count_std_sort(data);
        const long long st = count_stable_sort(data);
        const long long h = count_heap_sort(data);
        if (n <= 10000)
            std::printf("%8d %12lld %12lld %12lld %12lld %10.0f\n", n,
                        count_insertion(data), s, st, h, nlogn);
        else
            std::printf("%8d %12s %12lld %12lld %12lld %10.0f\n", n, "-", s, st,
                        h, nlogn);
    }
}
