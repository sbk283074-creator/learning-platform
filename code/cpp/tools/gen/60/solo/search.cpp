#include <cstdio>
#include <vector>

// The cost model, asked of a program rather than of a textbook. Both searches
// answer the same question about the same array; the counts differ by four
// orders of magnitude.
long long linear_search(const std::vector<int> &v, int target) {
    long long comparisons = 0;
    for (const int x : v) {
        ++comparisons;
        if (x == target) {
            return comparisons;
        }
    }
    return comparisons;
}

long long binary_search(const std::vector<int> &v, int target) {
    long long comparisons = 0;
    std::size_t low = 0;
    std::size_t high = v.size();
    while (low < high) {
        const std::size_t mid = low + (high - low) / 2;
        ++comparisons;
        if (v[mid] < target) {
            low = mid + 1;
        } else if (v[mid] > target) {
            high = mid;
        } else {
            return comparisons;
        }
    }
    return comparisons;
}

int main() {
    const std::size_t n = 1u << 20;  // 1048576
    std::vector<int> v(n);
    for (std::size_t i = 0; i < n; ++i) {
        v[i] = static_cast<int>(i * 2);
    }

    // The worst case for a linear scan and the average case for a binary one:
    // the last element, which a linear scan reaches last.
    const int target = v[n - 1];

    std::printf("%-24s %10zu\n", "n", n);
    std::printf("%-24s %10s\n", "target", "last element");
    std::printf("%-24s %10lld\n", "linear  comparisons", linear_search(v, target));
    std::printf("%-24s %10lld\n", "binary  comparisons", binary_search(v, target));
    return 0;
}
