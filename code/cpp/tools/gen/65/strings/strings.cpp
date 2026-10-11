// Building a string one character at a time, and the length at which a string
// stops being free. Both are counts.
#include <cstddef>
#include <cstdio>
#include <cstdlib>
#include <new>
#include <string>

namespace {
long long g_allocations = 0;
long long g_bytes = 0;
}  // namespace

void* operator new(std::size_t n) {
    ++g_allocations;
    g_bytes += static_cast<long long>(n);
    void* p = std::malloc(n);
    if (p == nullptr) throw std::bad_alloc();
    return p;
}

void operator delete(void* p) noexcept { std::free(p); }
void operator delete(void* p, std::size_t) noexcept { std::free(p); }

namespace {
constexpr int LENGTH = 100000;

// Each method starts from an empty string. Reusing one would let the first
// method's capacity pay for the others, and the table would measure the order
// rather than the method.
std::string build_plain() {
    std::string s;
    for (int i = 0; i < LENGTH; ++i) s.push_back('x');
    return s;
}

std::string build_reserved() {
    std::string s;
    s.reserve(LENGTH);
    for (int i = 0; i < LENGTH; ++i) s.push_back('x');
    return s;
}

std::string build_appended() {
    std::string s;
    for (int i = 0; i < LENGTH; ++i) s += 'x';
    return s;
}
}  // namespace

int main() {
    std::printf("building a %d character string one character at a time\n", LENGTH);
    std::printf("%20s %11s %13s %12s\n", "method", "allocations", "bytes", "length");

    struct Method {
        const char* name;
        std::string (*run)();
    };
    const Method methods[] = {
        {"push_back", build_plain},
        {"reserve then push", build_reserved},
        {"append", build_appended},
    };
    long long plain_allocations = 0;
    long long reserved_allocations = 0;
    for (const Method& method : methods) {
        g_allocations = 0;
        g_bytes = 0;
        const std::string out = method.run();
        if (method.run == build_plain) plain_allocations = g_allocations;
        if (method.run == build_reserved) reserved_allocations = g_allocations;
        std::printf("%20s %11lld %13lld %12zu\n", method.name, g_allocations, g_bytes,
                    out.size());
        if (out.size() != static_cast<std::size_t>(LENGTH)) {
            std::printf("the string is the wrong length, which cannot happen\n");
            return 1;
        }
    }
    std::printf("\nreserving took %lld allocations instead of %lld: %s\n",
                reserved_allocations, plain_allocations,
                reserved_allocations < plain_allocations ? "yes" : "no");

    // Where the small-string buffer ends. A string short enough lives inside the
    // object itself and never calls the allocator.
    std::printf("\nallocations for a string of each length, built from scratch\n");
    std::printf("%10s %13s %11s\n", "length", "allocations", "capacity");
    int free_length = -1;
    for (int length : {0, 1, 15, 22, 23, 24, 32, 64}) {
        g_allocations = 0;
        std::string s;
        for (int i = 0; i < length; ++i) s.push_back('y');
        std::printf("%10d %13lld %11zu\n", length, g_allocations, s.capacity());
        if (g_allocations == 0) free_length = length;
    }

    std::printf("\nsizeof(std::string) = %zu\n", sizeof(std::string));
    std::printf("the longest length that never allocated was %d\n", free_length);
}
