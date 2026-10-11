#include <cstdio>
#include <cstdlib>
#include <list>
#include <new>
#include <vector>

// Every allocation in this program is counted, because the difference between a
// vector and a list is mostly a difference in how many times they ask the
// allocator for memory -- and that is a number, not an opinion.
static long long g_allocations = 0;
static long long g_bytes = 0;

void *operator new(std::size_t size) {
    ++g_allocations;
    g_bytes += static_cast<long long>(size);
    void *p = std::malloc(size);
    if (!p) {
        throw std::bad_alloc();
    }
    return p;
}

void operator delete(void *p) noexcept { std::free(p); }
void operator delete(void *p, std::size_t) noexcept { std::free(p); }

template <typename Container>
void measure(const char *name, std::size_t n) {
    g_allocations = 0;
    g_bytes = 0;
    {
        Container c;
        for (std::size_t i = 0; i < n; ++i) {
            c.push_back(static_cast<int>(i));
        }
    }
    std::printf("%-10s %14lld %14lld %10.1f\n", name, g_allocations, g_bytes,
                static_cast<double>(g_bytes) / static_cast<double>(n));
}

int main() {
    const std::size_t n = 1000;
    std::printf("%-10s %14s %14s %10s\n",
                "n = 1000", "allocations", "bytes", "bytes/item");
    measure<std::vector<int>>("vector", n);
    measure<std::list<int>>("list", n);
    return 0;
}
