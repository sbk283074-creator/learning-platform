#include <cstdio>
#include <vector>

// A type that counts its own moves, so the table below is about the container's
// growth policy and not about the machine or the optimiser.
struct Counted {
    int value = 0;
    static long long moves;

    Counted() = default;
    explicit Counted(int v) : value(v) {}
    Counted(const Counted &other) : value(other.value) {}
    Counted(Counted &&other) noexcept : value(other.value) { ++moves; }
    Counted &operator=(const Counted &) = default;
    Counted &operator=(Counted &&) = default;
};

long long Counted::moves = 0;

void measure(std::size_t n) {
    std::vector<Counted> v;
    Counted::moves = 0;
    long long reallocations = 0;
    std::size_t previous_capacity = v.capacity();
    for (std::size_t i = 0; i < n; ++i) {
        v.emplace_back(static_cast<int>(i));
        if (v.capacity() != previous_capacity) {
            ++reallocations;
            previous_capacity = v.capacity();
        }
    }
    std::printf("%8zu %10zu %14lld %11lld %8.2f\n",
                n, v.capacity(), reallocations, Counted::moves,
                static_cast<double>(Counted::moves) / static_cast<double>(n));
}

int main() {
    std::printf("%8s %10s %14s %11s %8s\n",
                "n", "capacity", "reallocations", "moves", "moves/n");
    for (std::size_t n : {1000u, 10000u, 100000u, 1000000u}) {
        measure(n);
    }
    return 0;
}
