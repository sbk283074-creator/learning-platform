#include <cstdio>
#include <vector>

// The same algorithm, the same n, three inputs. The cost model is not a number:
// it is a range, and the range is what a reader has to carry around.
struct Counted {
    int value = 0;
    static long long comparisons;
};

long long Counted::comparisons = 0;

bool operator<(const Counted &a, const Counted &b) {
    ++Counted::comparisons;
    return a.value < b.value;
}

void insertion_sort(std::vector<Counted> &v) {
    for (std::size_t i = 1; i < v.size(); ++i) {
        const Counted key = v[i];
        std::size_t j = i;
        while (j > 0 && key < v[j - 1]) {
            v[j] = v[j - 1];
            --j;
        }
        v[j] = key;
    }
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

long long count_on(const std::vector<int> &values) {
    std::vector<Counted> v;
    v.reserve(values.size());
    for (const int x : values) {
        v.push_back(Counted{x});
    }
    Counted::comparisons = 0;
    insertion_sort(v);
    return Counted::comparisons;
}

int main() {
    const std::size_t n = 1000;
    std::vector<int> ascending(n);
    std::vector<int> descending(n);
    std::vector<int> shuffled(n);
    Xorshift rng{0x9E3779B97F4A7C15ull};
    for (std::size_t i = 0; i < n; ++i) {
        ascending[i] = static_cast<int>(i);
        descending[i] = static_cast<int>(n - i);
        shuffled[i] = static_cast<int>(rng.next() % 1000000u);
    }

    std::printf("%12s %14s\n", "input", "comparisons");
    std::printf("%12s %14lld\n", "ascending", count_on(ascending));
    std::printf("%12s %14lld\n", "descending", count_on(descending));
    std::printf("%12s %14lld\n", "shuffled", count_on(shuffled));
    std::printf("%12s %14lld\n", "n - 1", static_cast<long long>(n - 1));
    std::printf("%12s %14lld\n", "n(n - 1)/2",
                static_cast<long long>(n * (n - 1) / 2));
    return 0;
}
