// Insertion sort is adaptive: it is cheap on data that is already in order.
// std::sort is not. Count the comparisons on three inputs.
#include <algorithm>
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

long long count_std(std::vector<Counted> v) {
    g_compares = 0;
    std::sort(v.begin(), v.end());
    return g_compares;
}

int main() {
    const int n = 10000;
    std::vector<Counted> sorted;
    sorted.reserve(static_cast<std::size_t>(n));
    for (int i = 0; i < n; ++i)
        sorted.push_back(Counted{i});

    std::vector<Counted> reversed(sorted.rbegin(), sorted.rend());

    std::vector<Counted> random;
    random.reserve(static_cast<std::size_t>(n));
    unsigned x = 24680u;
    for (int i = 0; i < n; ++i)
        random.push_back(Counted{static_cast<int>(next_random(x) % 1000000u)});

    std::printf("%-12s %14s %14s\n", "input", "insertion", "std::sort");
    std::printf("%-12s %14lld %14lld\n", "sorted", count_insertion(sorted),
                count_std(sorted));
    std::printf("%-12s %14lld %14lld\n", "reversed", count_insertion(reversed),
                count_std(reversed));
    std::printf("%-12s %14lld %14lld\n", "random", count_insertion(random),
                count_std(random));
}
