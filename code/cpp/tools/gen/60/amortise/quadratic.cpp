#include <cstdio>
#include <vector>

// The cost model hidden inside a library call. Both loops below add n elements;
// one of them relocates about a thousand of them and the other relocates about
// half a million, and nothing in the source says so.
//
// "Relocates" counts both construction and assignment, because a vector that
// shifts its elements uses whichever the element type allows -- counting only
// the move constructor would miss the shift entirely.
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

int main() {
    const std::size_t n = 1000;

    std::vector<Counted> back;
    Counted::relocations = 0;
    for (std::size_t i = 0; i < n; ++i) {
        back.emplace_back(static_cast<int>(i));
    }
    const long long back_relocations = Counted::relocations;

    std::vector<Counted> front;
    Counted::relocations = 0;
    for (std::size_t i = 0; i < n; ++i) {
        front.insert(front.begin(), Counted(static_cast<int>(i)));
    }
    const long long front_relocations = Counted::relocations;

    std::printf("%10s %14s %14s\n", "n", "push_back", "insert at 0");
    std::printf("%10zu %14lld %14lld\n", n, back_relocations, front_relocations);
    std::printf("%10s %14lld %14lld\n", "per element",
                back_relocations / static_cast<long long>(n),
                front_relocations / static_cast<long long>(n));
    return 0;
}
