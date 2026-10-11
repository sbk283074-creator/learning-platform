// What growth costs. Every allocation goes through a counting operator new, and
// the element type counts its own copies and moves, so "the vector reallocated"
// becomes two numbers rather than a feeling.
#include <cstddef>
#include <cstdio>
#include <cstdlib>
#include <deque>
#include <list>
#include <new>
#include <vector>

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
struct Tracked {
    int value;
    static long long copies;
    static long long moves;

    explicit Tracked(int v) : value(v) {}
    Tracked(const Tracked& other) : value(other.value) { ++copies; }
    Tracked(Tracked&& other) noexcept : value(other.value) { ++moves; }
    Tracked& operator=(const Tracked& other) {
        value = other.value;
        ++copies;
        return *this;
    }
    Tracked& operator=(Tracked&& other) noexcept {
        value = other.value;
        ++moves;
        return *this;
    }
};

long long Tracked::copies = 0;
long long Tracked::moves = 0;

constexpr int N = 1000000;

struct Result {
    long long allocations;
    long long bytes;
    long long copies;
    long long moves;
    std::size_t size;
};

Result run(void (*build)(std::size_t&)) {
    g_allocations = 0;
    g_bytes = 0;
    Tracked::copies = 0;
    Tracked::moves = 0;
    std::size_t size = 0;
    build(size);
    return Result{g_allocations, g_bytes, Tracked::copies, Tracked::moves, size};
}

void build_plain(std::size_t& size) {
    std::vector<Tracked> v;
    for (int i = 0; i < N; ++i) v.emplace_back(i);
    size = v.size();
}

void build_reserved(std::size_t& size) {
    std::vector<Tracked> v;
    v.reserve(static_cast<std::size_t>(N));
    for (int i = 0; i < N; ++i) v.emplace_back(i);
    size = v.size();
}

void build_list(std::size_t& size) {
    std::list<Tracked> l;
    for (int i = 0; i < N; ++i) l.emplace_back(i);
    size = l.size();
}

void build_deque(std::size_t& size) {
    std::deque<Tracked> d;
    for (int i = 0; i < N; ++i) d.emplace_back(i);
    size = d.size();
}
}  // namespace

int main() {
    std::printf("%d elements of a type that counts its own copies and moves\n", N);
    std::printf("%20s %11s %13s %10s %10s %10s\n", "how it grew", "allocations",
                "bytes", "copies", "moves", "elements");

    struct Named {
        const char* name;
        void (*build)(std::size_t&);
    };
    const Named named[] = {
        {"vector, no reserve", build_plain},
        {"vector, reserved", build_reserved},
        {"list", build_list},
        {"deque", build_deque},
    };
    Result results[4];
    for (std::size_t i = 0; i < 4; ++i) {
        results[i] = run(named[i].build);
        const Result& r = results[i];
        std::printf("%20s %11lld %13lld %10lld %10lld %10zu\n", named[i].name,
                    r.allocations, r.bytes, r.copies, r.moves, r.size);
    }

    const Result& plain = results[0];
    const Result& reserved = results[1];
    std::printf("\nreserving took one allocation instead of many: %s\n",
                reserved.allocations == 1 && plain.allocations > 1 ? "yes" : "no");
    std::printf("reserving moved no elements at all: %s\n",
                reserved.moves == 0 && plain.moves > 0 ? "yes" : "no");
    std::printf("the unreserved vector moved %lld elements while growing to %d\n",
                plain.moves, N);
    std::printf("the list made one allocation per element: %s\n",
                results[2].allocations == N ? "yes" : "no");
}
