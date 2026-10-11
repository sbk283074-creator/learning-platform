// Where the misses come from. A set-associative cache with LRU replacement is
// small enough to write down, and it turns "the cache prefers this order" into a
// number: the same matrix multiplication, four loop orders, four miss counts.
//
// Nothing here is timed. The point is that the mechanism is countable, and a
// count does not change when the machine is busy.
#include <cstddef>
#include <cstdio>
#include <vector>

namespace {
constexpr std::size_t LINE_BYTES = 64;
constexpr std::size_t SETS = 64;
constexpr std::size_t WAYS = 8;
constexpr std::size_t N = 256;
constexpr int TILE = 32;

struct Cache {
    struct Entry {
        unsigned long long tag;
        unsigned long long used;
    };
    std::vector<std::vector<Entry>> sets;
    unsigned long long clock = 0;
    long long accesses = 0;
    long long misses = 0;

    Cache() : sets(SETS, std::vector<Entry>(WAYS, Entry{~0ULL, 0ULL})) {}

    void touch(const void* address) {
        ++accesses;
        ++clock;
        const unsigned long long line =
            reinterpret_cast<unsigned long long>(address) / LINE_BYTES;
        const std::size_t index = static_cast<std::size_t>(line % SETS);
        const unsigned long long tag = line / SETS;
        std::vector<Entry>& set = sets[index];
        std::size_t victim = 0;
        for (std::size_t way = 0; way < WAYS; ++way) {
            if (set[way].tag == tag) {
                set[way].used = clock;
                return;  // hit
            }
            if (set[way].used < set[victim].used) victim = way;
        }
        ++misses;
        set[victim].tag = tag;
        set[victim].used = clock;
    }
};

std::vector<int> make_matrix(unsigned long long seed) {
    std::vector<int> m(N * N);
    unsigned long long state = seed;
    for (std::size_t i = 0; i < m.size(); ++i) {
        state ^= state << 13;
        state ^= state >> 7;
        state ^= state << 17;
        m[i] = static_cast<int>((state >> 33) % 7) - 3;
    }
    return m;
}

void multiply_ijk(Cache& cache, const std::vector<int>& a,
                  const std::vector<int>& b, std::vector<int>& c) {
    for (std::size_t i = 0; i < N; ++i)
        for (std::size_t j = 0; j < N; ++j) {
            cache.touch(&c[i * N + j]);
            int sum = 0;
            for (std::size_t k = 0; k < N; ++k) {
                cache.touch(&a[i * N + k]);
                cache.touch(&b[k * N + j]);
                sum += a[i * N + k] * b[k * N + j];
            }
            c[i * N + j] = sum;
        }
}

void multiply_ikj(Cache& cache, const std::vector<int>& a,
                  const std::vector<int>& b, std::vector<int>& c) {
    for (std::size_t i = 0; i < N; ++i)
        for (std::size_t k = 0; k < N; ++k) {
            const int scaled = a[i * N + k];
            for (std::size_t j = 0; j < N; ++j) {
                cache.touch(&c[i * N + j]);
                cache.touch(&b[k * N + j]);
                c[i * N + j] += scaled * b[k * N + j];
            }
        }
}

void multiply_jki(Cache& cache, const std::vector<int>& a,
                  const std::vector<int>& b, std::vector<int>& c) {
    for (std::size_t j = 0; j < N; ++j)
        for (std::size_t k = 0; k < N; ++k) {
            const int scaled = b[k * N + j];
            for (std::size_t i = 0; i < N; ++i) {
                cache.touch(&c[i * N + j]);
                cache.touch(&a[i * N + k]);
                c[i * N + j] += a[i * N + k] * scaled;
            }
        }
}

void multiply_tiled(Cache& cache, const std::vector<int>& a,
                    const std::vector<int>& b, std::vector<int>& c) {
    for (std::size_t ii = 0; ii < N; ii += TILE)
        for (std::size_t kk = 0; kk < N; kk += TILE)
            for (std::size_t jj = 0; jj < N; jj += TILE)
                for (std::size_t i = ii; i < ii + TILE; ++i)
                    for (std::size_t k = kk; k < kk + TILE; ++k) {
                        const int scaled = a[i * N + k];
                        for (std::size_t j = jj; j < jj + TILE; ++j) {
                            cache.touch(&c[i * N + j]);
                            cache.touch(&b[k * N + j]);
                            c[i * N + j] += scaled * b[k * N + j];
                        }
                    }
}
}  // namespace

int main() {
    const std::vector<int> a = make_matrix(20261011ULL);
    const std::vector<int> b = make_matrix(0x9E3779B97F4A7C15ULL);

    std::printf("%zu x %zu ints, %zu-byte lines, %zu sets of %zu ways (%zu KiB)\n",
                N, N, LINE_BYTES, SETS, WAYS,
                SETS * WAYS * LINE_BYTES / 1024);
    std::printf("%12s %14s %12s %11s\n", "order", "accesses", "misses", "miss rate");

    std::vector<int> reference;
    struct Order {
        const char* name;
        void (*run)(Cache&, const std::vector<int>&, const std::vector<int>&,
                    std::vector<int>&);
    };
    const Order orders[] = {
        {"ijk", multiply_ijk},
        {"ikj", multiply_ikj},
        {"jki", multiply_jki},
        {"tiled", multiply_tiled},
    };
    for (const Order& order : orders) {
        Cache cache;
        std::vector<int> c(N * N, 0);
        order.run(cache, a, b, c);
        std::printf("%12s %14lld %12lld %10.1f%%\n", order.name, cache.accesses,
                    cache.misses,
                    100.0 * static_cast<double>(cache.misses) /
                        static_cast<double>(cache.accesses));
        if (reference.empty())
            reference = c;
        else if (c != reference) {
            std::printf("the %s result differs, which cannot happen\n", order.name);
            return 1;
        }
    }

    std::printf("\nall four orders produce the same matrix: yes\n");
    std::printf("the matrix is %zu bytes and the cache is %zu bytes\n",
                N * N * sizeof(int), SETS * WAYS * LINE_BYTES);
}
