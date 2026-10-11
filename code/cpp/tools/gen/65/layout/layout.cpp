// Data layout, measured the same way as the traversal orders: with the same
// cache model, counting the lines a loop has to bring in.
//
// The three parts are the same question asked of three different things -- which
// fields of a struct, which order of the fields, and which line two threads are
// writing to.
#include <cstddef>
#include <cstdio>
#include <vector>

namespace {
constexpr std::size_t LINE_BYTES = 64;
constexpr std::size_t SETS = 64;
constexpr std::size_t WAYS = 8;
constexpr std::size_t PARTICLES = 1000000;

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
                return;
            }
            if (set[way].used < set[victim].used) victim = way;
        }
        ++misses;
        set[victim].tag = tag;
        set[victim].used = clock;
    }
};

// Array of structs: the four fields of one particle sit together, so reading one
// of them drags in the other three.
struct Particle {
    float x;
    float y;
    float z;
    float mass;
};

// Struct of arrays: one field at a time, packed.
struct Particles {
    std::vector<float> x;
    std::vector<float> y;
    std::vector<float> z;
    std::vector<float> mass;
};

// Field order is not free.
struct Interleaved {
    char a;
    int b;
    char c;
};

struct Ordered {
    int b;
    char a;
    char c;
};

// Two counters written by two different threads.
struct Adjacent {
    long long left;
    long long right;
};

struct Padded {
    long long left;
    char pad[64];
    long long right;
};

unsigned long long g_state = 0x2545F4914F6CDD1DULL;
float next_float() {
    g_state ^= g_state << 13;
    g_state ^= g_state >> 7;
    g_state ^= g_state << 17;
    return static_cast<float>((g_state >> 33) % 1000) / 8.0f;
}

double sum_masses_aos(const std::vector<Particle>& particles, Cache& cache) {
    double total = 0.0;
    for (const Particle& p : particles) {
        cache.touch(&p.mass);
        total += static_cast<double>(p.mass);
    }
    return total;
}

double sum_masses_soa(const Particles& particles, Cache& cache) {
    double total = 0.0;
    for (std::size_t i = 0; i < particles.mass.size(); ++i) {
        cache.touch(&particles.mass[i]);
        total += static_cast<double>(particles.mass[i]);
    }
    return total;
}
}  // namespace

int main() {
    std::vector<Particle> aos(PARTICLES);
    Particles soa;
    soa.x.resize(PARTICLES);
    soa.y.resize(PARTICLES);
    soa.z.resize(PARTICLES);
    soa.mass.resize(PARTICLES);
    for (std::size_t i = 0; i < PARTICLES; ++i) {
        aos[i] = Particle{next_float(), next_float(), next_float(), next_float()};
        soa.x[i] = aos[i].x;
        soa.y[i] = aos[i].y;
        soa.z[i] = aos[i].z;
        soa.mass[i] = aos[i].mass;
    }

    Cache cache_aos, cache_soa;
    const double total_aos = sum_masses_aos(aos, cache_aos);
    const double total_soa = sum_masses_soa(soa, cache_soa);

    std::printf("%zu particles, %zu-byte lines\n", PARTICLES, LINE_BYTES);
    std::printf("%10s %9s %15s %12s %13s\n", "layout", "sizeof",
                "bytes walked", "lines read", "values per line");
    std::printf("%10s %9zu %15zu %12lld %13.1f\n", "array of structs",
                sizeof(Particle), aos.size() * sizeof(Particle), cache_aos.misses,
                static_cast<double>(PARTICLES) /
                    static_cast<double>(cache_aos.misses));
    std::printf("%10s %9zu %15zu %12lld %13.1f\n", "struct of arrays",
                sizeof(float), soa.mass.size() * sizeof(float), cache_soa.misses,
                static_cast<double>(PARTICLES) /
                    static_cast<double>(cache_soa.misses));
    if (total_aos != total_soa) {
        std::printf("the two sums differ, which cannot happen\n");
        return 1;
    }
    std::printf("\nthe two layouts sum to the same value: yes\n");
    std::printf("reading one field of four reads %.1f lines per line of useful "
                "data as an array of structs, and %.1f as a struct of arrays\n",
                static_cast<double>(cache_aos.misses) * LINE_BYTES /
                    (PARTICLES * sizeof(float)),
                static_cast<double>(cache_soa.misses) * LINE_BYTES /
                    (PARTICLES * sizeof(float)));

    std::printf("\nthe same three fields in two orders\n");
    std::printf("%10s %9s\n", "interleaved", "ordered");
    std::printf("%10zu %9zu\n", sizeof(Interleaved), sizeof(Ordered));
    std::printf("reordering the fields saves %zu bytes per object: yes\n",
                sizeof(Interleaved) - sizeof(Ordered));

    std::printf("\ntwo counters, one written by each of two threads\n");
    std::printf("%10s %9s %14s %12s\n", "layout", "sizeof", "byte distance",
                "same line");
    std::printf("%10s %9zu %14zu %12s\n", "adjacent", sizeof(Adjacent),
                offsetof(Adjacent, right) - offsetof(Adjacent, left),
                (offsetof(Adjacent, right) - offsetof(Adjacent, left)) <
                        static_cast<long>(LINE_BYTES)
                    ? "yes"
                    : "no");
    std::printf("%10s %9zu %14zu %12s\n", "padded", sizeof(Padded),
                offsetof(Padded, right) - offsetof(Padded, left),
                (offsetof(Padded, right) - offsetof(Padded, left)) <
                        static_cast<long>(LINE_BYTES)
                    ? "yes"
                    : "no");
}
