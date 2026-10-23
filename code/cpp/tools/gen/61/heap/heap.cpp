#include <algorithm>
#include <cstdio>
#include <vector>

// Three ways to get n values into heap order, counted across three decades.
// The interesting number is not make_heap's; it is the difference between
// push_heap on random input and push_heap on input that is already ascending.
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

std::vector<Counted> random_values(std::size_t n) {
    Xorshift rng{0x9E3779B97F4A7C15ull};
    std::vector<Counted> v(n);
    for (Counted &c : v) {
        c.value = static_cast<int>(rng.next() % 1000000u);
    }
    return v;
}

std::vector<Counted> ascending_values(std::size_t n) {
    std::vector<Counted> v(n);
    for (std::size_t i = 0; i < n; ++i) {
        v[i].value = static_cast<int>(i);
    }
    return v;
}

long long heapify(std::size_t n) {
    std::vector<Counted> a = random_values(n);
    Counted::comparisons = 0;
    std::make_heap(a.begin(), a.end());
    return Counted::comparisons;
}

long long incremental(const std::vector<Counted> &source) {
    std::vector<Counted> b;
    b.reserve(source.size());
    Counted::comparisons = 0;
    for (const Counted &c : source) {
        b.push_back(c);
        std::push_heap(b.begin(), b.end());
    }
    return Counted::comparisons;
}

int main() {
    std::printf("%8s %12s %18s %18s\n",
                "n", "make_heap", "push_heap* (random)", "push_heap* (ascending)");
    for (const std::size_t n : {1000u, 10000u, 100000u}) {
        std::printf("%8zu %12lld %18lld %18lld\n", n, heapify(n),
                    incremental(random_values(n)),
                    incremental(ascending_values(n)));
    }
    return 0;
}
