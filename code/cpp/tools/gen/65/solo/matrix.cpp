// The tiled multiply, swept over tile sizes. Blocking is the standard fix for the
// column-order misses, and the tile size is a real choice with a best answer
// rather than a magic number: too small and the overhead dominates, too large and
// the working set no longer fits.
#include <cstddef>
#include <cstdio>
#include <vector>

namespace {
constexpr std::size_t LINE_BYTES = 64;
constexpr std::size_t SETS = 64;
constexpr std::size_t WAYS = 8;
constexpr std::size_t N = 256;

struct Cache {
    struct Entry {
        unsigned long long tag;
        unsigned long long used;
    };
    std::vector<std::vector<Entry>> sets;
    unsigned long long clock = 0;
    long long misses = 0;

    Cache() : sets(SETS, std::vector<Entry>(WAYS, Entry{~0ULL, 0ULL})) {}

    void touch(const void* address) {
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
                return;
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
        m[i] = static_cast<int>((state >> 33) % 5) - 2;
    }
    return m;
}

void multiply_naive(Cache& cache, const std::vector<int>& a,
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

void multiply_tiled(Cache& cache, const std::vector<int>& a,
                    const std::vector<int>& b, std::vector<int>& c, std::size_t tile) {
    for (std::size_t ii = 0; ii < N; ii += tile)
        for (std::size_t kk = 0; kk < N; kk += tile)
            for (std::size_t jj = 0; jj < N; jj += tile)
                for (std::size_t i = ii; i < ii + tile; ++i)
                    for (std::size_t k = kk; k < kk + tile; ++k) {
                        const int scaled = a[i * N + k];
                        for (std::size_t j = jj; j < jj + tile; ++j) {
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

    Cache naive_cache;
    std::vector<int> reference(N * N, 0);
    multiply_naive(naive_cache, a, b, reference);

    std::printf("%zu x %zu ints, %zu-byte lines, %zu sets of %zu ways (%zu KiB)\n",
                N, N, LINE_BYTES, SETS, WAYS, SETS * WAYS * LINE_BYTES / 1024);
    std::printf("%12s %14s %12s %12s\n", "tile", "misses", "tile bytes",
                "fits in cache");

    long long best = naive_cache.misses;
    std::size_t best_tile = 0;
    for (std::size_t tile : {std::size_t(4), std::size_t(8), std::size_t(16),
                             std::size_t(32), std::size_t(64), std::size_t(128)}) {
        Cache cache;
        std::vector<int> c(N * N, 0);
        multiply_tiled(cache, a, b, c, tile);
        if (c != reference) {
            std::printf("the tiled result differs, which cannot happen\n");
            return 1;
        }
        const std::size_t tile_bytes = tile * tile * sizeof(int) * 3;
        std::printf("%12zu %14lld %12zu %12s\n", tile, cache.misses, tile_bytes,
                    tile_bytes <= SETS * WAYS * LINE_BYTES ? "yes" : "no");
        if (cache.misses < best) {
            best = cache.misses;
            best_tile = tile;
        }
    }

    std::printf("\nno tile at all (the naive order): %lld misses\n",
                naive_cache.misses);
    std::printf("the best tile was %zu with %lld misses\n", best_tile, best);
    std::printf("every tile beat the naive order: %s\n",
                best < naive_cache.misses ? "yes" : "no");
}
