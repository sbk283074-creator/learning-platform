// A quicksort that picks the last element as the pivot, against std::sort,
// on three inputs. The pattern of the input decides everything.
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

// Lomuto partition with the last element as pivot. Correct, and quadratic on
// any input the pivot splits badly.
void naive_quicksort(std::vector<Counted>& v, int lo, int hi) {
    if (lo >= hi)
        return;
    const int pivot = v[static_cast<std::size_t>(hi)].value;
    int i = lo - 1;
    for (int j = lo; j < hi; ++j) {
        ++g_compares;
        if (v[static_cast<std::size_t>(j)].value < pivot) {
            ++i;
            std::swap(v[static_cast<std::size_t>(i)], v[static_cast<std::size_t>(j)]);
        }
    }
    ++i;
    std::swap(v[static_cast<std::size_t>(i)], v[static_cast<std::size_t>(hi)]);
    naive_quicksort(v, lo, i - 1);
    naive_quicksort(v, i + 1, hi);
}

long long count_naive(std::vector<Counted> v) {
    g_compares = 0;
    naive_quicksort(v, 0, static_cast<int>(v.size()) - 1);
    return g_compares;
}

long long count_std(std::vector<Counted> v) {
    g_compares = 0;
    std::sort(v.begin(), v.end());
    return g_compares;
}

std::vector<Counted> ascending(int n) {
    std::vector<Counted> v;
    v.reserve(static_cast<std::size_t>(n));
    for (int i = 0; i < n; ++i)
        v.push_back(Counted{i});
    return v;
}

std::vector<Counted> all_equal(int n) {
    std::vector<Counted> v;
    v.reserve(static_cast<std::size_t>(n));
    for (int i = 0; i < n; ++i)
        v.push_back(Counted{7});
    return v;
}

std::vector<Counted> shuffled(int n, unsigned seed) {
    std::vector<Counted> v;
    v.reserve(static_cast<std::size_t>(n));
    unsigned x = seed;
    for (int i = 0; i < n; ++i)
        v.push_back(Counted{static_cast<int>(next_random(x) % 1000000u)});
    return v;
}

int main() {
    std::printf("%10s %16s %16s %14s\n", "input", "naive quicksort",
                "std::sort", "n*n/2");
    for (int n : {1000, 2000, 4000}) {
        const double quadratic = static_cast<double>(n) * n / 2.0;
        const std::vector<Counted> a = ascending(n);
        const std::vector<Counted> e = all_equal(n);
        const std::vector<Counted> r = shuffled(n, 999u);
        std::printf("n=%d %-6s %16lld %16lld %14.0f\n", n, "sorted",
                    count_naive(a), count_std(a), quadratic);
        std::printf("n=%d %-6s %16lld %16lld %14.0f\n", n, "equal",
                    count_naive(e), count_std(e), quadratic);
        std::printf("n=%d %-6s %16lld %16lld %14.0f\n", n, "random",
                    count_naive(r), count_std(r), quadratic);
    }
}
