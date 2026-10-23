// Copies and moves, counted. A copy is not free because it is short; it is free
// only when the type says it is, and the way to say it is to write the move
// constructor.
#include <cstddef>
#include <cstdio>
#include <cstdlib>
#include <new>
#include <string>
#include <utility>
#include <vector>

namespace {
long long g_allocations = 0;
}  // namespace

void* operator new(std::size_t n) {
    ++g_allocations;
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

constexpr int CALLS = 10000;

// Three signatures for the same function. Only the last one avoids a string.
int by_value(std::string s) { return static_cast<int>(s.size()); }
int by_const_reference(const std::string& s) { return static_cast<int>(s.size()); }
int by_view(std::string_view s) { return static_cast<int>(s.size()); }

// A template, because the three signatures are three different function types and
// the point of the exercise is that they are not interchangeable.
template <typename Callable>
void measure_any(const char* name, Callable call, const std::string& payload) {
    g_allocations = 0;
    long long total = 0;
    for (int i = 0; i < CALLS; ++i) total += call(payload);
    std::printf("%22s %12lld %12lld\n", name, g_allocations, total / CALLS);
}
}  // namespace

int main() {
    const std::string payload(64, 'z');
    std::printf("%d calls, each handing a %zu character string to a function\n",
                CALLS, payload.size());
    std::printf("%22s %12s %12s\n", "signature", "allocations", "length seen");
    measure_any("by value", by_value, payload);
    measure_any("by const reference", by_const_reference, payload);
    measure_any("by string_view", by_view, payload);

    Tracked::copies = 0;
    Tracked::moves = 0;
    std::vector<Tracked> v;
    v.reserve(CALLS);
    for (int i = 0; i < CALLS; ++i) v.push_back(Tracked(i));
    std::printf("\npush_back of a temporary into a reserved vector\n");
    std::printf("%22s %12lld\n", "copies", Tracked::copies);
    std::printf("%22s %12lld\n", "moves", Tracked::moves);

    Tracked::copies = 0;
    Tracked::moves = 0;
    std::vector<Tracked> w;
    w.reserve(CALLS);
    for (int i = 0; i < CALLS; ++i) w.emplace_back(i);
    std::printf("\nthe same with emplace_back\n");
    std::printf("%22s %12lld\n", "copies", Tracked::copies);
    std::printf("%22s %12lld\n", "moves", Tracked::moves);

    Tracked::copies = 0;
    Tracked::moves = 0;
    std::vector<Tracked> moved = std::move(w);
    std::printf("\nmoving the whole vector\n");
    std::printf("%22s %12lld\n", "copies", Tracked::copies);
    std::printf("%22s %12lld\n", "moves", Tracked::moves);
    std::printf("%22s %12zu\n", "elements still there", moved.size());

    Tracked::copies = 0;
    Tracked::moves = 0;
    std::vector<Tracked> copied = moved;
    std::printf("\ncopying the whole vector instead\n");
    std::printf("%22s %12lld\n", "copies", Tracked::copies);
    std::printf("%22s %12lld\n", "moves", Tracked::moves);
    std::printf("%22s %12zu\n", "elements in the copy", copied.size());
}
