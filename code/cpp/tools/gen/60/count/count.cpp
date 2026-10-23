#include <algorithm>
#include <cmath>
#include <cstdio>
#include <vector>

// A deterministic generator. std::rand() is not used: its sequence is
// implementation-defined, so a table built on it would differ between machines,
// and a number that changes between machines is not evidence.
struct Xorshift {
    unsigned long long state;
    unsigned next() {
        state ^= state << 13;
        state ^= state >> 7;
        state ^= state << 17;
        return static_cast<unsigned>(state >> 32);
    }
};

// Every comparison is counted. That is the whole point of the block: the cost
// model is a claim about how the count grows, and a count is a fact.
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

std::vector<Counted> make(std::size_t n) {
    Xorshift rng{0x9E3779B97F4A7C15ull};
    std::vector<Counted> v(n);
    for (Counted &c : v) {
        c.value = static_cast<int>(rng.next() % 1000000u);
    }
    return v;
}

long long count_insertion(std::size_t n) {
    std::vector<Counted> v = make(n);
    Counted::comparisons = 0;
    insertion_sort(v);
    return Counted::comparisons;
}

long long count_std_sort(std::size_t n) {
    std::vector<Counted> v = make(n);
    Counted::comparisons = 0;
    std::sort(v.begin(), v.end());
    return Counted::comparisons;
}

int main() {
    std::printf("%6s %11s %11s %7s %7s\n",
                "n", "insertion", "std::sort", "exp-i", "exp-s");
    long long previous_i = 0;
    long long previous_s = 0;
    for (std::size_t n = 200; n <= 3200; n *= 2) {
        const long long ci = count_insertion(n);
        const long long cs = count_std_sort(n);
        // The empirical exponent: doubling n multiplies the count by 2^p.
        // p = 2 is quadratic; p = 1 is linear; n log n sits just above 1.
        const double ei = previous_i ? std::log2(double(ci) / double(previous_i)) : 0.0;
        const double es = previous_s ? std::log2(double(cs) / double(previous_s)) : 0.0;
        std::printf("%6zu %11lld %11lld %7.2f %7.2f\n", n, ci, cs, ei, es);
        previous_i = ci;
        previous_s = cs;
    }
    return 0;
}
