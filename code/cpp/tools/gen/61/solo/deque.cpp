#include <cstdio>
#include <cstdlib>
#include <deque>
#include <new>
#include <vector>

// `std::deque` allocates in fixed-size chunks, so pushing at the front does not
// move the elements that are already there. Both counts matter: allocations say
// how often the container asked for memory, and relocations say how much work it
// did to the elements it already had.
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

static long long g_allocations = 0;

void *operator new(std::size_t size) {
    ++g_allocations;
    void *p = std::malloc(size);
    if (!p) {
        throw std::bad_alloc();
    }
    return p;
}

void operator delete(void *p) noexcept { std::free(p); }
void operator delete(void *p, std::size_t) noexcept { std::free(p); }

int main() {
    const std::size_t n = 1000;

    g_allocations = 0;
    Counted::relocations = 0;
    {
        std::deque<Counted> d;
        for (std::size_t i = 0; i < n; ++i) {
            d.emplace_front(static_cast<int>(i));
        }
    }
    const long long deque_allocations = g_allocations;
    const long long deque_relocations = Counted::relocations;

    g_allocations = 0;
    Counted::relocations = 0;
    {
        std::vector<Counted> v;
        for (std::size_t i = 0; i < n; ++i) {
            v.insert(v.begin(), Counted(static_cast<int>(i)));
        }
    }
    const long long vector_allocations = g_allocations;
    const long long vector_relocations = Counted::relocations;

    std::printf("%-30s %12s %14s\n", "n = 1000 front inserts", "allocations",
                "relocations");
    std::printf("%-30s %12lld %14lld\n", "deque::push_front", deque_allocations,
                deque_relocations);
    std::printf("%-30s %12lld %14lld\n", "vector::insert(begin())",
                vector_allocations, vector_relocations);
    return 0;
}
