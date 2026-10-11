// Finding the median: a full sort against nth_element.
//
// The interesting column is comparisons *per element*. A full sort's grows
// with n; a selection's does not.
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

long long count_nth(std::vector<Counted> v) {
    g_compares = 0;
    std::nth_element(v.begin(), v.begin() + v.size() / 2, v.end());
    return g_compares;
}

int main() {
    const unsigned seed = 4242u;
    std::printf("%10s %14s %14s %9s %9s %9s\n", "n", "full sort",
                "nth_element", "sort/n", "nth/n", "log2(n)");
    for (int n : {1000, 10000, 100000, 1000000}) {
        const std::vector<Counted> data = make_data(n, seed);
        const long long s = count_sort(data);
        const long long t = count_nth(data);
        std::printf("%10d %14lld %14lld %9.1f %9.1f %9.1f\n", n, s, t,
                    static_cast<double>(s) / n, static_cast<double>(t) / n,
                    std::log2(static_cast<double>(n)));
    }

    // The selection's per-element count does not settle down as n grows; it
    // moves with the input. Three different inputs of the same size:
    const int n = 100000;
    std::printf("\nnth_element comparisons per element at n = %d:\n", n);
    for (unsigned s : {4242u, 777u, 99999u}) {
        const long long t = count_nth(make_data(n, s));
        std::printf("  seed %-7u %9.2f\n", s, static_cast<double>(t) / n);
    }

    // The counts mean nothing unless the answer is right.
    std::vector<Counted> reference = make_data(n, seed);
    std::sort(reference.begin(), reference.end());
    const int expected = reference[static_cast<std::size_t>(n) / 2].value;
    std::vector<Counted> selected = make_data(n, seed);
    std::nth_element(selected.begin(), selected.begin() + n / 2, selected.end());
    std::printf("\nnth_element put the median in place: %s\n",
                selected[static_cast<std::size_t>(n) / 2].value == expected ? "yes"
                                                                          : "no");
}
