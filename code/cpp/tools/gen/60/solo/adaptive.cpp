#include <algorithm>
#include <cstdio>
#include <vector>

// Adaptive or not, asked of the counter. Insertion sort's cost depends on how
// sorted the input already is; std::sort's does not, because it is not looking.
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

std::vector<Counted> to_counted(const std::vector<int> &values) {
    std::vector<Counted> v;
    v.reserve(values.size());
    for (const int x : values) {
        v.push_back(Counted{x});
    }
    return v;
}

long long count_insertion(const std::vector<int> &values) {
    std::vector<Counted> v = to_counted(values);
    Counted::comparisons = 0;
    insertion_sort(v);
    return Counted::comparisons;
}

long long count_std_sort(const std::vector<int> &values) {
    std::vector<Counted> v = to_counted(values);
    Counted::comparisons = 0;
    std::sort(v.begin(), v.end());
    return Counted::comparisons;
}

int main() {
    const std::size_t n = 1000;
    std::vector<int> ascending(n);
    std::vector<int> shuffled(n);
    Xorshift rng{0x9E3779B97F4A7C15ull};
    for (std::size_t i = 0; i < n; ++i) {
        ascending[i] = static_cast<int>(i);
        shuffled[i] = static_cast<int>(rng.next() % 1000000u);
    }

    std::printf("%12s %12s %12s\n", "input", "insertion", "std::sort");
    std::printf("%12s %12lld %12lld\n", "ascending",
                count_insertion(ascending), count_std_sort(ascending));
    std::printf("%12s %12lld %12lld\n", "shuffled",
                count_insertion(shuffled), count_std_sort(shuffled));
    return 0;
}
