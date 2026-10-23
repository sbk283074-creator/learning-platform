#include <cstdio>
#include <vector>

// Two growth policies for the same dynamic array. Both store the same n values;
// one relocates about a thousand of them and the other about half a million.
// The policy is the whole difference.
struct Counted {
    int value = 0;
    static long long relocations;

    Counted() = default;
    explicit Counted(int v) : value(v) {}
    Counted(const Counted &other) : value(other.value) { ++relocations; }
    Counted(Counted &&other) noexcept : value(other.value) { ++relocations; }
    Counted &operator=(const Counted &other) {
        value = other.value;
        ++relocations;
        return *this;
    }
    Counted &operator=(Counted &&other) noexcept {
        value = other.value;
        ++relocations;
        return *this;
    }
};

long long Counted::relocations = 0;

long long run_policy(bool doubling, std::size_t n) {
    std::vector<Counted> v;
    Counted::relocations = 0;
    std::size_t capacity = 0;
    for (std::size_t i = 0; i < n; ++i) {
        if (v.size() == capacity) {
            capacity = doubling ? (capacity ? capacity * 2 : 1) : capacity + 1;
            v.reserve(capacity);
        }
        v.emplace_back(static_cast<int>(i));
    }
    return Counted::relocations;
}

int main() {
    const std::size_t n = 1000;
    std::printf("%-24s %10zu\n", "n", n);
    std::printf("%-24s %10lld\n", "grow by doubling",
                run_policy(true, n));
    std::printf("%-24s %10lld\n", "grow by one",
                run_policy(false, n));
    return 0;
}
