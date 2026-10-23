#include <algorithm>
#include <cstdio>
#include <vector>

// Draining a heap, counted. Extracting the maximum n times is n log n, and it
// costs about the same as sorting once -- measured here, slightly less. That is
// the trade: a heap keeps the maximum available at every intermediate step, and
// a sorted array only has it at the end.
struct Counted {
    int value = 0;
    static long long comparisons;
};

long long Counted::comparisons = 0;

bool operator<(const Counted &a, const Counted &b) {
    ++Counted::comparisons;
    return a.value < b.value;
}

struct Xorshift {
    unsigned long long state;
    unsigned next() {
        state ^= state << 13;
        state ^= state >> 7;
        state ^= state << 17;
        return static_cast<unsigned>(state >> 32);
    }
};

std::vector<Counted> make_values(std::size_t n) {
    Xorshift rng{0x9E3779B97F4A7C15ull};
    std::vector<Counted> v(n);
    for (Counted &c : v) {
        c.value = static_cast<int>(rng.next() % 1000000u);
    }
    return v;
}

int main() {
    std::printf("%8s %14s %12s %8s\n", "n", "drain (n pops)", "sort once", "ratio");
    for (const std::size_t n : {1000u, 10000u, 100000u}) {
        std::vector<Counted> a = make_values(n);
        std::make_heap(a.begin(), a.end());
        Counted::comparisons = 0;
        while (!a.empty()) {
            std::pop_heap(a.begin(), a.end());
            a.pop_back();
        }
        const long long drained = Counted::comparisons;

        std::vector<Counted> b = make_values(n);
        Counted::comparisons = 0;
        std::sort(b.begin(), b.end());
        const long long sorted = Counted::comparisons;

        std::printf("%8zu %14lld %12lld %8.2f\n", n, drained, sorted,
                    static_cast<double>(drained) / static_cast<double>(sorted));
    }
    return 0;
}
