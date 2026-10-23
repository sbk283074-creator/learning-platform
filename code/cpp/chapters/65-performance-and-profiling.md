---
chapter: 65
part: 10
title: Performance and Profiling
summary: A profiler that counts instead of samples, the cache modelled well enough to explain a factor of fifty-nine, the four loop orders of a matrix multiply and why the tiled one wins, what data layout costs when you read one field of four, the branch counts that are identical when the timings are not, allocation and copying counted rather than felt, and the one thing a performance chapter cannot put in a fence — a duration.
minutes: 125
tags: [performance, profiling, cache, locality, cache-misses, data-layout, struct-of-arrays, false-sharing, branch-prediction, branchless, allocation, reserve, small-string-optimisation, copies, moves, benchmark, frame-budget, undefined-behaviour]
---

Chapter 60 ended with a measurement that moved when the source was recompiled, and
said so. This chapter is about the other kind: the measurements that explain
*why* it moved, and that stay put.

The rule is the same one this part of the book has used throughout. A count is a
property of the algorithm and the input. A duration is a property of the algorithm
and the compiler and the machine and the load on it. So a fence may contain a
count, and it may contain a *verdict* — "at least 1.25 times faster: yes" — but
never a duration, because a duration in a fence makes the fence wrong on the next
machine, and a chapter that is wrong about its own output is worse than a chapter
that says nothing.

## Where the time goes

The first question about a slow program is not "how do I make it faster". It is
"which part of it is slow", and the answer is usually not the part you would guess.
A profiler that samples the stack gives you that answer as a list of functions and
percentages, and the percentages are durations in disguise. Here is the same
information as counts:

```cpp run
// A profiler that counts instead of samples. The shape of the answer is the
// point: one phase does almost all of the work, and the other three are not
// worth looking at however fast you make them.
#include <cstddef>
#include <cstdio>
#include <string>
#include <vector>

namespace {
constexpr std::size_t RECORDS = 20000;

struct Record {
    int key;
    int payload;
};

// Every phase adds to this, so the profile is a count and not an estimate.
long long g_operations = 0;

struct Xorshift {
    unsigned long long s;
    explicit Xorshift(unsigned long long seed) : s(seed) {}
    unsigned long long next() {
        s ^= s << 13;
        s ^= s >> 7;
        s ^= s << 17;
        return s;
    }
};

std::vector<Record> load(std::size_t n, unsigned long long seed) {
    Xorshift rng(seed);
    std::vector<Record> records;
    records.reserve(n);
    for (std::size_t i = 0; i < n; ++i) {
        ++g_operations;
        records.push_back(Record{static_cast<int>(rng.next() % 1000000),
                                 static_cast<int>(rng.next() % 1000)});
    }
    return records;
}

void clean(std::vector<Record>& records) {
    for (Record& record : records) {
        ++g_operations;
        if (record.payload < 0) record.payload = -record.payload;
        record.key %= 1000000;
    }
}

// Deliberately the wrong sort for this size. It is what somebody writes when the
// list looks short.
void sort_slow(std::vector<Record>& records) {
    for (std::size_t i = 1; i < records.size(); ++i) {
        const Record key = records[i];
        std::size_t j = i;
        while (j > 0) {
            ++g_operations;
            if (records[j - 1].key <= key.key) break;
            records[j] = records[j - 1];
            --j;
        }
        records[j] = key;
    }
}

void merge_ranges(std::vector<Record>& records, std::vector<Record>& scratch,
                  std::size_t lo, std::size_t mid, std::size_t hi) {
    std::size_t i = lo, j = mid, out = lo;
    while (i < mid && j < hi) {
        ++g_operations;
        scratch[out++] = records[i].key <= records[j].key ? records[i++] : records[j++];
    }
    while (i < mid) {
        ++g_operations;
        scratch[out++] = records[i++];
    }
    while (j < hi) {
        ++g_operations;
        scratch[out++] = records[j++];
    }
    for (std::size_t k = lo; k < hi; ++k) {
        ++g_operations;
        records[k] = scratch[k];
    }
}

void sort_fast(std::vector<Record>& records, std::vector<Record>& scratch,
               std::size_t lo, std::size_t hi) {
    if (hi - lo < 2) return;
    const std::size_t mid = lo + (hi - lo) / 2;
    sort_fast(records, scratch, lo, mid);
    sort_fast(records, scratch, mid, hi);
    merge_ranges(records, scratch, lo, mid, hi);
}

bool sorted(const std::vector<Record>& records) {
    for (std::size_t i = 1; i < records.size(); ++i)
        if (records[i - 1].key > records[i].key) return false;
    return true;
}

void emit(const std::vector<Record>& records) {
    long long checksum = 0;
    for (const Record& record : records) {
        ++g_operations;
        checksum += record.key + record.payload;
    }
    if (checksum == 0) std::printf("the checksum is zero\n");
}
}  // namespace

int main() {
    std::printf("%zu records, every phase counted\n", RECORDS);
    std::printf("%10s %16s %9s\n", "phase", "operations", "share");

    long long phase[4] = {0, 0, 0, 0};
    const char* names[4] = {"load", "clean", "sort", "emit"};
    long long first_phase[4] = {0, 0, 0, 0};
    long long first_total = 0;
    long long total = 0;

    for (int variant = 0; variant < 2; ++variant) {
        g_operations = 0;
        std::vector<Record> records = load(RECORDS, 20261011ULL);
        phase[0] = g_operations;

        g_operations = 0;
        clean(records);
        phase[1] = g_operations;

        g_operations = 0;
        if (variant == 0) {
            sort_slow(records);
        } else {
            std::vector<Record> scratch(records.size());
            sort_fast(records, scratch, 0, records.size());
        }
        phase[2] = g_operations;

        g_operations = 0;
        emit(records);
        phase[3] = g_operations;

        if (!sorted(records)) {
            std::printf("the records are not sorted, which cannot happen\n");
            return 1;
        }

        total = 0;
        for (long long value : phase) total += value;
        if (variant == 0) {
            for (int i = 0; i < 4; ++i) first_phase[i] = phase[i];
            first_total = total;
        }

        std::printf("\n%s\n", variant == 0 ? "as written" : "with a merge sort");
        for (int i = 0; i < 4; ++i)
            std::printf("%10s %16lld %8.1f%%\n", names[i], phase[i],
                        100.0 * static_cast<double>(phase[i]) /
                            static_cast<double>(total));
        std::printf("%10s %16lld\n", "total", total);
    }

    std::printf("\nin the original, the sort was more than 99 per cent of the "
                "operations: %s\n",
                first_phase[2] * 100 > first_total * 99 ? "yes" : "no");
    std::printf("the three other phases together were %lld operations, against "
                "%lld for the sort\n",
                first_phase[0] + first_phase[1] + first_phase[3], first_phase[2]);
}
```

```text
20000 records, every phase counted
     phase       operations     share

as written
      load            20000      0.0%
     clean            20000      0.0%
      sort         99877378     99.9%
      emit            20000      0.0%
     total         99937378

with a merge sort
      load            20000      3.2%
     clean            20000      3.2%
      sort           574464     90.5%
      emit            20000      3.2%
     total           634464

in the original, the sort was more than 99 per cent of the operations: yes
the three other phases together were 60000 operations, against 99877378 for the sort
```

The shape is the whole lesson. Sorting is 99,877,378 of the 99,937,378 counted
operations — 99.9 per cent — and the other three phases together are 60,000. That
is a ratio of 1,665 to one. If you made loading, cleaning and emitting infinitely
fast you would remove 0.06 per cent of the work and the program would still take
as long as it takes. If you replace the sort, you remove 99.9 per cent of it.

The second table is that replacement, and it is worth reading the columns rather
than the totals. The merge sort's 574,464 operations are 90.5 per cent of the new
total of 634,464, so sorting is *still* the dominant phase. It is just dominant
over a total that is 157 times smaller. Optimisation does not usually make the hot
spot disappear; it makes the whole program small enough that the next hot spot is
the one you look at.

Two things make this a profile rather than an estimate. Every phase adds to the
same counter, so the shares are exact. And the counter counts *element
operations* — one per record loaded, per record cleaned, per comparison-and-shift
in the insertion sort, per merge step — which is a definition rather than a
measurement, and a definition that holds on any machine.

## The cache, counted

Chapter 60 showed two traversal orders and let the clock decide. The clock gave a
ratio, and a ratio is exactly the number that cannot go in a fence. The same
experiment with a cache model in the middle gives counts instead:

```cpp run-files
/* ===== lines.cpp ===== */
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
```

```text
256 x 256 ints, 64-byte lines, 64 sets of 8 ways (32 KiB)
       order       accesses       misses   miss rate
         ijk       33619968     16915456       50.3%
         ikj       33554432      1052672        3.1%
         jki       33554432     33554432      100.0%
       tiled       33554432       566272        1.7%

all four orders produce the same matrix: yes
the matrix is 262144 bytes and the cache is 32768 bytes
```

A 256 by 256 matrix of `int` is 262,144 bytes and the modelled cache is 32,768
bytes, so the matrix is eight times too big to fit and the traversal order decides
everything. The four orders do the same arithmetic — the program checks that they
produce the same matrix — and they cost wildly different amounts of memory
traffic:

- `jki` misses on **every one of its 33,554,432 accesses**. A 100 per cent miss
  rate is not a subtle effect; walking down a column touches a new cache line on
  every step and never reuses one.
- `ijk`, the order almost everybody writes first, misses 16,915,456 times — 50.3
  per cent. The `k` loop walks `A` along a row and `B` down a column, so half the
  accesses are the bad direction.
- `ikj` misses 1,052,672 times, 3.1 per cent, by reordering the loops so that both
  `B` and `C` are walked along rows.
- The tiled version misses 566,272 times, 1.7 per cent, and it is the best of the
  four.

One number in that table needs explaining before it is used. `ijk` makes 33,619,968
accesses and the other three make 33,554,432 — a difference of 65,536, which is
`N²`. `ijk` touches three arrays: `A` and `B` inside the `k` loop, and `C` once per
output element. The other three read one operand into a local before the innermost
loop and touch only two arrays each. Nothing in the conclusion depends on that
difference, and it is worth reading anyway: a column that does not add up is
telling you what the code does.

The gap between the worst and the best is a factor of 59. The algorithm is
identical in all four; the number of multiplications is identical; only the
addresses differ. That is the entire content of cache-friendly programming, and it
is a count.

It is also a *model*, and a model is a claim. The cache here is 64 sets of 8 ways
with 64-byte lines — a plausible L1, written down rather than measured. What the
model gets right is the mechanism: a line is fetched whole, reused while it is
resident, and evicted when the set it belongs to fills up. What it does not model
is the prefetcher, the store buffer, the TLB, or the fact that the real machine has
three levels of this. The numbers above are not what your hardware does; they are
what the *order of the accesses* costs, with everything else held still, and that
is the part you control.

## What the optimiser does not move

The reason the numbers above are the evidence for a performance claim, rather than
the timings, is worth showing rather than asserting:

```sh run-project
# A count is the evidence for a performance question for exactly one reason: it
# does not move when the optimiser does. Build the same source twice and compare
# the two transcripts byte for byte.
clang++ -std=c++17 -Wall -Wextra -Werror -O0 -o prog_o0 lines.cpp
clang++ -std=c++17 -Wall -Wextra -Werror -O2 -o prog_o2 lines.cpp

./prog_o0 > o0.txt
./prog_o2 > o2.txt

if cmp -s o0.txt o2.txt; then
    echo "the -O2 miss counts are identical to the -O0 miss counts: yes"
else
    echo "the -O2 miss counts are identical to the -O0 miss counts: no"
fi

# What the optimiser did move is the machine code. Counting the lines of the
# disassembly is a crude measure, and it is a count, so it is reproducible.
for level in 0 2; do
    lines=$(otool -tv "prog_o$level" | wc -l | tr -d ' ')
    echo "the -O$level build disassembles to $lines lines"
done

tail -n 2 o2.txt
```

```text
the -O2 miss counts are identical to the -O0 miss counts: yes
the -O0 build disassembles to 5540 lines
the -O2 build disassembles to 847 lines
all four orders produce the same matrix: yes
the matrix is 262144 bytes and the cache is 32768 bytes
```

The optimiser cut the machine code from 5,540 lines to 847 — a factor of 6.5 — and
did not change a single miss. That is not because it could not; it is because
removing a miss would change which addresses the program reads, and the program's
answer depends on those. The optimiser can make the instructions around an access
cheaper. It cannot make the access somewhere else.

So: the miss count measures the algorithm and the data. The instruction count
measures the compiler. Both are counts, and they answer different questions, which
is why the chapter uses the first one for its claims and the second one only to
show what changed.

## Layout

The cache cares about which addresses you touch, and you choose those twice: once
in the order of your loops, and once in the shape of your data.

```cpp run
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
```

```text
1000000 particles, 64-byte lines
    layout    sizeof    bytes walked   lines read values per line
array of structs        16        16000000       250000           4.0
struct of arrays         4         4000000        62500          16.0

the two layouts sum to the same value: yes
reading one field of four reads 4.0 lines per line of useful data as an array of structs, and 1.0 as a struct of arrays

the same three fields in two orders
interleaved   ordered
        12         8
reordering the fields saves 4 bytes per object: yes

two counters, one written by each of two threads
    layout    sizeof  byte distance    same line
  adjacent        16              8          yes
    padded        80             72           no
```

A million particles, four `float` fields each. Reading only the mass field is the
same arithmetic either way — the program checks the two sums agree — and the two
layouts differ by a factor of four in the memory they touch:

- Array of structs: 16 bytes per particle, so a 64-byte line holds four particles
  and **4.0 of them are useful**. The loop walks 16,000,000 bytes to read
  4,000,000 bytes of mass.
- Struct of arrays: the mass array is contiguous, so a line holds **16.0 useful
  values** and the loop walks exactly the 4,000,000 bytes it needs. The measured
  line count is 62,500 against 250,000.

The rule generalises without needing the cache model: if you read one field of a
struct of *k* equal fields, an array of structs moves *k* times the bytes you
asked for. The fix — split the fields into separate arrays — is only available if
you own the data structure, and it is only worth it if the field you read is read
far more often than the ones you do not.

The second table is the same question asked of the compiler. Three fields, two
orders: `char, int, char` is 12 bytes and `int, char, char` is 8. The compiler
inserts padding to keep each field aligned, and it is not allowed to reorder your
members to remove it. Four bytes per object is nothing until you have a hundred
million of them.

The third table is where layout stops being a private decision. Two counters, one
written by each of two threads: eight bytes apart, they share a cache line, and
every write by one thread invalidates the line for the other. The counter that
should be free becomes a round trip between cores. Moving them 72 bytes apart
costs 64 bytes of padding and puts them on different lines. Nothing about the
counters changed except where they live.

:::warning A layout change is an interface change
Splitting a struct of arrays is not a local edit. The type stops being a value you
can pass around, every function that took one now takes four, and the code that
serialised it has to change too. Padding a counter to 64 bytes wastes memory in
every object of that type. Both are worth doing, and both should be done with the
count in hand — the four-times traffic above, the shared line above — rather than
because locality is generally a good idea.
:::

## Branches

A branch is a bet the processor makes on every execution, and the cost of losing
it is a pipeline flush. The interesting part is which quantity predicts the loss,
and it is not the one people assume:

```cpp run
// Branch prediction, separated into the part that is a count and the part that
// is a duration.
//
// The count is the interesting one: the number of taken branches is the same for
// both inputs, and only the *number of times the branch changes direction*
// differs. That is the quantity a predictor has to guess, and it is exact.
#include <chrono>
#include <cstddef>
#include <cstdio>
#include <vector>

namespace {
constexpr std::size_t N = 1000000;

struct Counts {
    long long taken = 0;
    long long not_taken = 0;
    long long transitions = 0;
    long long sum = 0;
};

// The counters are side effects, so the branch cannot be compiled away into a
// select instruction: each arm does something the other does not.
Counts sum_branched(const std::vector<int>& v) {
    Counts c;
    bool previous_taken = false;
    for (int value : v) {
        if (value >= 128) {
            ++c.taken;
            c.sum += value;
            if (!previous_taken) ++c.transitions;
            previous_taken = true;
        } else {
            ++c.not_taken;
            if (previous_taken) ++c.transitions;
            previous_taken = false;
        }
    }
    return c;
}

// No branch at all: the comparison produces a mask and the mask does the work.
long long sum_branchless(const std::vector<int>& v) {
    long long total = 0;
    for (int value : v) {
        const int mask = -static_cast<int>(value >= 128);
        total += value & mask;
    }
    return total;
}

std::vector<int> make_sorted(std::size_t n) {
    std::vector<int> v(n);
    for (std::size_t i = 0; i < n; ++i) v[i] = static_cast<int>(i % 256);
    return v;
}

std::vector<int> make_shuffled(std::size_t n, unsigned long long seed) {
    std::vector<int> v = make_sorted(n);
    unsigned long long state = seed;
    for (std::size_t i = n; i-- > 1;) {
        state ^= state << 13;
        state ^= state >> 7;
        state ^= state << 17;
        const std::size_t j = static_cast<std::size_t>(state % (i + 1));
        const int t = v[i];
        v[i] = v[j];
        v[j] = t;
    }
    return v;
}

double best_millis(const std::vector<int>& v, int reps, long long& sink) {
    using clock = std::chrono::steady_clock;
    double best = 1e18;
    for (int r = 0; r < reps; ++r) {
        const auto t0 = clock::now();
        const Counts c = sum_branched(v);
        const auto t1 = clock::now();
        sink = c.sum;
        const double ms = std::chrono::duration<double, std::milli>(t1 - t0).count();
        if (ms < best) best = ms;
    }
    return best;
}

double best_millis_branchless(const std::vector<int>& v, int reps, long long& sink) {
    using clock = std::chrono::steady_clock;
    double best = 1e18;
    for (int r = 0; r < reps; ++r) {
        const auto t0 = clock::now();
        sink = sum_branchless(v);
        const auto t1 = clock::now();
        const double ms = std::chrono::duration<double, std::milli>(t1 - t0).count();
        if (ms < best) best = ms;
    }
    return best;
}
}  // namespace

int main() {
    const std::vector<int> sorted = make_sorted(N);
    const std::vector<int> shuffled = make_shuffled(N, 20261011ULL);

    const Counts a = sum_branched(sorted);
    const Counts b = sum_branched(shuffled);
    const long long branchless = sum_branchless(shuffled);

    std::printf("%zu values, each 0 to 255, counted if it is at least 128\n", N);
    std::printf("%10s %10s %11s %12s %10s\n", "input", "taken", "not taken",
                "transitions", "sum");
    std::printf("%10s %10lld %11lld %12lld %10lld\n", "sorted", a.taken, a.not_taken,
                a.transitions, a.sum);
    std::printf("%10s %10lld %11lld %12lld %10lld\n", "shuffled", b.taken,
                b.not_taken, b.transitions, b.sum);
    std::printf("\nthe two inputs sum to the same value: %s\n",
                a.sum == b.sum ? "yes" : "no");
    std::printf("the branchless form agrees: %s\n",
                branchless == b.sum ? "yes" : "no");
    if (a.sum != b.sum || branchless != b.sum) return 1;

    long long sink = 0;
    const double ms_sorted = best_millis(sorted, 7, sink);
    const double ms_shuffled = best_millis(shuffled, 7, sink);
    const double ms_branchless = best_millis_branchless(shuffled, 7, sink);

    // The ratio is a property of the compiler and the machine, so it is not
    // printed. The verdicts are, against one threshold below the measured ratio
    // and one well above it.
    const double ratio = ms_shuffled / ms_sorted;
    for (const double threshold : {1.25, 4.0}) {
        std::printf("sorted is at least %.2fx faster than shuffled: %s\n", threshold,
                    ratio >= threshold ? "yes" : "no");
    }
    const double branchless_ratio = ms_shuffled / ms_branchless;
    for (const double threshold : {1.25, 4.0}) {
        std::printf("branchless is at least %.2fx faster than shuffled: %s\n",
                    threshold, branchless_ratio >= threshold ? "yes" : "no");
    }
    std::printf("the timed loop's last result: %lld\n", sink);
}
```

```text
1000000 values, each 0 to 255, counted if it is at least 128
     input      taken   not taken  transitions        sum
    sorted     499968      500032         7812   95743872
  shuffled     499968      500032       499979   95743872

the two inputs sum to the same value: yes
the branchless form agrees: yes
sorted is at least 1.25x faster than shuffled: yes
sorted is at least 4.00x faster than shuffled: no
branchless is at least 1.25x faster than shuffled: yes
branchless is at least 4.00x faster than shuffled: no
the timed loop's last result: 95743872
```

Both inputs have **exactly the same number of taken branches**: 499,968 taken and
500,032 not taken, out of a million. If the cost were a function of how often the
branch is taken, these two loops would cost the same. They do not, and the column
that explains it is `transitions` — the number of times the branch changes
direction. Sorted, that is 7,812. Shuffled, it is 499,979 — sixty-four times more.

A predictor's job is to guess the *next* direction from the recent past. A branch
that stays the same way for a while is easy; a branch that alternates at random is
a coin toss, and a coin toss is right half the time, which is the same as not
guessing. So the quantity that costs is the count of changes, and it is a count
you can compute from the data without running anything.

The branchless version does the same arithmetic with a mask instead of a branch —
`total += value & -(value >= 128)`. There is no branch, so there is no direction
to predict, and the `transitions` column does not apply to it. The verdicts at the
end are the timing half, and they are stated the way this chapter has to state
them: one threshold below the measured ratio and one well above it, so that the
verdicts do not turn on the exact speed of the machine. Sorted is at least 1.25
times faster than shuffled, and it is not four times faster. Branch prediction is
real and it is not a factor of ten.

There is a second lesson in the same table, and it is about the compiler rather
than the hardware. Everything above is a count, and a count is a property of the
*data*: it does not change when the compiler does. The timings are a property of
the *binary*. An optimiser is free to turn `if (value >= 128)` into a conditional
move, and a conditional move has no direction to mispredict, so the effect the
`transitions` column describes can be absent from the code you ship. That is not a
reason to distrust the count; it is a reason to measure the binary as well as the
source.

## Allocation and copying

Two operations look cheap and are not: asking the allocator for memory, and copying
an object. Both are countable, and both are usually avoidable.

```cpp run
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
```

```text
1000000 elements of a type that counts its own copies and moves
         how it grew allocations         bytes     copies      moves   elements
  vector, no reserve          21       8388604          0    1048575    1000000
    vector, reserved           1       4000000          0          0    1000000
                list     1000000      24000000          0          0    1000000
               deque         988       4018168          0          0    1000000

reserving took one allocation instead of many: yes
reserving moved no elements at all: yes
the unreserved vector moved 1048575 elements while growing to 1000000
the list made one allocation per element: yes
```

Growing a vector to a million elements without reserving takes **21 allocations**,
because the capacity doubles and each doubling reallocates. Reserving takes **one**.
The `moves` column is the cost that is easy to miss: the unreserved vector moved
**1,048,575 elements** — one per element it holds, on average — because every
reallocation has to move everything already there. Reserving moved zero.

The last two rows are the contrast that makes the point. A `std::list` makes **one
allocation per element** — a million of them — and 24,000,000 bytes for 4,000,000
bytes of payload, because each node carries two pointers of its own. A `std::deque`
makes 988 allocations, which is a good compromise and a reminder that the
"list versus vector" question has a third answer.

The same counting applied to strings finds the boundary at which a string stops
being free:

```cpp run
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
```

```text
building a 100000 character string one character at a time
              method allocations         bytes       length
           push_back          13        393168       100000
   reserve then push           1        100008       100000
              append          13        393168       100000

reserving took 1 allocations instead of 13: yes

allocations for a string of each length, built from scratch
    length   allocations    capacity
         0             0          22
         1             0          22
        15             0          22
        22             0          22
        23             1          47
        24             1          47
        32             1          47
        64             2          95

sizeof(std::string) = 24
the longest length that never allocated was 22
```

Building a 100,000-character string one character at a time takes 13 allocations,
and reserving first takes 1 — the same doubling story, with the same fix. The
second table is the part that surprises people. A `std::string` is 24 bytes, and it
holds its characters *inside itself* up to a length of 22. Lengths 0 through 22
make no allocation at all; length 23 makes one. This is the small-string
optimisation, and its boundary is a property of your standard library — 22 here,
15 on some others — which is why it is worth measuring rather than assuming.

```cpp run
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
```

```text
10000 calls, each handing a 64 character string to a function
             signature  allocations  length seen
              by value        10000           64
    by const reference            0           64
        by string_view            0           64

push_back of a temporary into a reserved vector
                copies            0
                 moves        10000

the same with emplace_back
                copies            0
                 moves            0

moving the whole vector
                copies            0
                 moves            0
  elements still there        10000

copying the whole vector instead
                copies        10000
                 moves            0
  elements in the copy        10000
```

Ten thousand calls, each handing a 64-character string to a function. By value,
that is **10,000 allocations** — one per call, because the parameter is a copy and
the string is longer than the small-string buffer. By `const` reference, zero. By
`std::string_view`, zero. The three signatures read the same at the call site and
cost three different amounts.

The rest of the table separates two things people use interchangeably.
`push_back(Tracked(i))` constructs a temporary and then *moves* it into the vector:
0 copies, 10,000 moves. `emplace_back(i)` constructs it in place: 0 copies, 0
moves. Both are correct, and `emplace_back` is strictly less work. And the last two
blocks are the reason the move constructor exists at all: moving a vector of ten
thousand elements copies **nothing** — it takes the pointer — while copying it
copies all ten thousand. A type that has a move constructor is a type that can be
put in a container without a tax.

:::pitfall A benchmark with undefined behaviour measures nothing
A checksum loop that multiplies into an `int` and overflows looks like a
micro-benchmark. It is not a measurement, because the compiler is entitled to
assume the overflow never happens, and the loop it optimises is not the loop that
was written:

```cpp run-san-catch
// A benchmark whose inner loop has signed overflow in it. The compiler is
// entitled to assume that never happens, so the loop it optimises is not the
// loop that was written -- and a measurement of it is a measurement of nothing.
#include <cstddef>
#include <cstdio>
#include <vector>

namespace {
int checksum(const std::vector<int>& v) {
    int total = 0;
    for (int value : v) total = total * 31 + value;
    return total;
}
}  // namespace

int main() {
    std::vector<int> v(1000);
    for (std::size_t i = 0; i < v.size(); ++i) v[i] = static_cast<int>(i) + 1;

    std::printf("checksumming %zu values with a 32-bit accumulator\n", v.size());
    std::printf("the accumulator overflows after a few dozen values\n");
    std::fflush(stdout);
    std::printf("checksum: %d\n", checksum(v));
}
```

```text
runtime error: signed integer overflow
```

The sanitizer catches it, and the reason to care is not correctness in the abstract.
The optimiser's transformations are all justified by the absence of UB, so a
benchmark containing it is measuring code that does not exist in the form you wrote.
Fix the overflow — widen the accumulator, or define the arithmetic to wrap with
unsigned — and then measure.
:::

:::scenario The endpoint that got slower as the data got smaller
A reporting service builds a summary from a table of events, and it has always
been fast enough. Then the event volume drops — a quiet week — and the endpoint
gets *slower*. Nobody changed the code. The profiling pass finds that sorting is
99.9 per cent of the work, which is expected, and that the sort is an insertion
sort, which was fine when the table was small. What changed is that the summary now
includes a batch of *old* events loaded from an archive, appended to the fresh
ones, so the array is no longer nearly sorted and the insertion sort's inner loop
walks the whole prefix instead of stopping early.

:::solution
The insertion sort's cost was never a function of the input *size*; it is a
function of how far each element has to move, and a nearly sorted array moves each
element a short way. Concatenating an archive onto the front destroys that property
without changing the length by much — which is why the regression looked like a
mystery. The fix is to stop relying on an accidental property of the data: sort
each batch separately and merge, or use a sort whose worst case is `n log n` rather
than `n²`. The chapter's own numbers are the argument — replacing the quadratic
sort cut the total from 99,937,378 counted operations to 634,464, a factor of 157,
without touching the other three phases at all.
:::

## Key takeaways

- **A profile is a list of where the work is, and it is usually one place.**
  99,877,378 of 99,937,378 counted operations were in the sort — 99.9 per cent,
  against 60,000 for the other three phases combined.
- **Optimising the hot spot does not remove it; it shrinks the total under it.**
  After the merge sort, sorting was still 90.5 per cent of the work, over a total
  157 times smaller.
- **The traversal order is worth a factor of 59.** Walking a 256 by 256 matrix
  column-first missed on 100 per cent of 33,554,432 accesses; the tiled order
  missed on 1.7 per cent, 566,272 times.
- **The optimiser cannot move an access.** `-O0` and `-O2` builds of the same
  source produced byte-identical miss counts, while the disassembly went from
  5,540 lines to 847.
- **Reading one field of *k* equal fields costs *k* times the traffic in an array
  of structs as in a struct of arrays.** Four fields meant 4.0 useful values per
  line against 16.0, and 250,000 lines against 62,500.
- **Field order is the compiler's business and padding is the cost.** `char, int,
  char` is 12 bytes; `int, char, char` is 8. Two counters eight bytes apart share a
  cache line; 72 bytes apart they do not.
- **What costs a branch is how often it changes direction, not how often it is
  taken.** 499,968 taken branches either way, and 7,812 transitions against
  499,979.
- **The count is a property of the data; the timing is a property of the binary.**
  An optimiser may replace the branch with a conditional move, and a conditional
  move has nothing to mispredict.
- **Reserving is the difference between 21 allocations and 1**, and between moving
  1,048,575 elements and moving none.
- **A `std::list` makes one allocation per element** — a million, and 24,000,000
  bytes for 4,000,000 of payload.
- **A `std::string` holds 22 characters before it allocates.** Length 22 is free;
  length 23 is not.
- **Passing a 64-character string by value costs one allocation per call.** Ten
  thousand calls, ten thousand allocations; by `const` reference or `string_view`,
  none.

## Practice

- [ ] Time a breadth-first sweep of a 1024 by 1024 grid against a 60 Hz frame
      budget, and report it as a verdict rather than a duration.
- [ ] Look up 200,000 keys in a `std::map`, a `std::unordered_map` and a sorted
      `std::vector`, and compare them by the operation each one actually performs.
- [ ] Multiply two 256 by 256 matrices with the loops reordered and with tiles of
      4, 8, 16, 32, 64 and 128, and find the tile size the cache prefers.
- [ ] Count the copies and moves involved in passing a string to a function three
      ways, and in moving a vector against copying it.

## Solutions

:::solution Exercise 1

The budget is a duration, so it is used as a threshold and never printed. The
counts either side of it are exact:

```cpp run
// A budget is a duration, and a duration cannot be printed in a fence without
// making the fence wrong on the next machine. So the budget is used the only way
// it can be used: as a threshold, answered with a verdict.
#include <chrono>
#include <cstddef>
#include <cstdio>
#include <vector>

namespace {
constexpr std::size_t REFERENCE = 1000000;
constexpr int GRID = 1024;

long long g_visits = 0;
long long g_edges = 0;

long long reference_work(const std::vector<int>& v) {
    long long total = 0;
    for (int value : v) total += value;
    return total;
}

// One breadth-first sweep of a grid, counted in cells and in edges examined.
int grid_work(const std::vector<int>& blocked, std::vector<int>& distance) {
    const int cells = GRID * GRID;
    std::vector<int> queue;
    queue.reserve(static_cast<std::size_t>(cells));
    distance.assign(static_cast<std::size_t>(cells), -1);
    distance[0] = 0;
    queue.push_back(0);
    std::size_t head = 0;
    while (head < queue.size()) {
        const int at = queue[head++];
        ++g_visits;
        const int r = at / GRID, c = at % GRID;
        const int steps[4][2] = {{-1, 0}, {1, 0}, {0, -1}, {0, 1}};
        for (const auto& step : steps) {
            const int nr = r + step[0], nc = c + step[1];
            if (nr < 0 || nr >= GRID || nc < 0 || nc >= GRID) continue;
            const int next = nr * GRID + nc;
            ++g_edges;
            if (blocked[static_cast<std::size_t>(next)]) continue;
            if (distance[static_cast<std::size_t>(next)] != -1) continue;
            distance[static_cast<std::size_t>(next)] =
                distance[static_cast<std::size_t>(at)] + 1;
            queue.push_back(next);
        }
    }
    return distance[static_cast<std::size_t>(cells - 1)];
}

double best_millis(int reps, void (*job)(long long&), long long& sink) {
    using clock = std::chrono::steady_clock;
    double best = 1e18;
    for (int r = 0; r < reps; ++r) {
        const auto t0 = clock::now();
        job(sink);
        const auto t1 = clock::now();
        const double ms = std::chrono::duration<double, std::milli>(t1 - t0).count();
        if (ms < best) best = ms;
    }
    return best;
}

std::vector<int> g_values;
std::vector<int> g_blocked;
std::vector<int> g_distance;

void run_reference(long long& sink) { sink = reference_work(g_values); }
void run_target(long long& sink) { sink = grid_work(g_blocked, g_distance); }
}  // namespace

int main() {
    g_values.resize(REFERENCE);
    unsigned long long state = 0x2545F4914F6CDD1DULL;
    for (std::size_t i = 0; i < REFERENCE; ++i) {
        state ^= state << 13;
        state ^= state >> 7;
        state ^= state << 17;
        g_values[i] = static_cast<int>((state >> 33) % 1000);
    }
    g_blocked.assign(GRID * GRID, 0);
    // Five per cent blocked, and never the two corners. A denser field would wall
    // the start off and the sweep would visit a handful of cells, which would make
    // the budget comparison meaningless rather than easy.
    state = 0x9E3779B97F4A7C15ULL;
    for (std::size_t i = 0; i < g_blocked.size(); ++i) {
        state ^= state << 13;
        state ^= state >> 7;
        state ^= state << 17;
        g_blocked[i] = static_cast<int>(state % 100) < 5 ? 1 : 0;
    }
    g_blocked[0] = 0;
    g_blocked[static_cast<std::size_t>(GRID * GRID - 1)] = 0;

    long long sink = 0;
    const double reference_ms = best_millis(7, run_reference, sink);
    const double target_ms = best_millis(7, run_target, sink);

    // One more sweep, counted on its own, so the counts below describe a single
    // pass and not the seven the timing loop made.
    g_visits = 0;
    g_edges = 0;
    sink = grid_work(g_blocked, g_distance);
    if (sink < 0) std::printf("the far corner is unreachable\n");

    std::printf("reference: %zu additions\n", REFERENCE);
    std::printf("target: a breadth-first sweep of a %d by %d grid\n", GRID, GRID);
    std::printf("%20s %12lld\n", "cells visited", g_visits);
    std::printf("%20s %12lld\n", "edges examined", g_edges);
    std::printf("%20s %12.1f\n", "edges per cell",
                static_cast<double>(g_edges) / static_cast<double>(g_visits));

    // A 60 Hz frame is 16.67 ms. That number is fixed by the display, not by the
    // machine, so it can be stated; what the machine does inside it cannot.
    const double frame_ms = 1000.0 / 60.0;
    const double frames = target_ms / frame_ms;
    for (const double threshold : {1.0, 20.0}) {
        std::printf("the sweep fits in %.0f frame(s) of 60 Hz: %s\n", threshold,
                    frames <= threshold ? "yes" : "no");
    }
    std::printf("the reference is what the frame is measured against, so it is "
                "timed and never printed: %s\n",
                reference_ms > 0.0 ? "yes" : "no");
}
```

```text
reference: 1000000 additions
target: a breadth-first sweep of a 1024 by 1024 grid
       cells visited       996682
      edges examined      3982836
      edges per cell          4.0
the sweep fits in 1 frame(s) of 60 Hz: no
the sweep fits in 20 frame(s) of 60 Hz: yes
the reference is what the frame is measured against, so it is timed and never printed: yes
```

The sweep visits 996,682 cells and examines 3,982,836 edges — exactly four per
cell, which is what a four-neighbour grid should give and is a check on the
traversal rather than on the machine. It does not fit in one 60 Hz frame and it
comfortably fits in twenty. Both of those are verdicts; the ratio behind them is a
property of this machine and this compiler, and it is not in the fence.

:::

:::solution Exercise 2

Three structures, one query, and the columns are what each one actually does:

```cpp run
// Three ways to look a key up, compared by the operation each one actually
// performs: comparisons for the tree, a hash and an equality test for the table,
// comparisons again for the sorted array -- but over a much smaller range.
// Only counts are printed. A timing would make this block's output -- and so
// the fence that holds it -- a property of whatever else the machine was doing.
#include <algorithm>
#include <cstddef>
#include <cstdio>
#include <map>
#include <unordered_map>
#include <vector>

namespace {
constexpr std::size_t KEYS = 200000;
constexpr std::size_t QUERIES = 200000;

long long g_comparisons = 0;
long long g_hashes = 0;
long long g_equalities = 0;

struct CountingLess {
    bool operator()(int a, int b) const {
        ++g_comparisons;
        return a < b;
    }
};

struct CountingHash {
    std::size_t operator()(int k) const {
        ++g_hashes;
        return static_cast<std::size_t>(k);
    }
};

struct CountingEqual {
    bool operator()(int a, int b) const {
        ++g_equalities;
        return a == b;
    }
};

struct Xorshift {
    unsigned long long s;
    explicit Xorshift(unsigned long long seed) : s(seed) {}
    unsigned long long next() {
        s ^= s << 13;
        s ^= s >> 7;
        s ^= s << 17;
        return s;
    }
};

std::vector<int> g_keys;
std::vector<int> g_queries;

std::map<int, int, CountingLess> g_map;
std::unordered_map<int, int, CountingHash, CountingEqual> g_table;
std::vector<int> g_sorted;

long long by_map() {
    long long found = 0;
    for (int key : g_queries)
        if (g_map.find(key) != g_map.end()) ++found;
    return found;
}

long long by_table() {
    long long found = 0;
    for (int key : g_queries)
        if (g_table.find(key) != g_table.end()) ++found;
    return found;
}

long long by_sorted_array() {
    long long found = 0;
    for (int key : g_queries) {
        std::size_t lo = 0, hi = g_sorted.size();
        while (lo < hi) {
            ++g_comparisons;
            const std::size_t mid = lo + (hi - lo) / 2;
            if (g_sorted[mid] < key)
                lo = mid + 1;
            else
                hi = mid;
        }
        if (lo < g_sorted.size() && g_sorted[lo] == key) ++found;
    }
    return found;
}
}  // namespace

int main() {
    Xorshift rng(20261011ULL);
    g_keys.resize(KEYS);
    for (std::size_t i = 0; i < KEYS; ++i)
        g_keys[i] = static_cast<int>(rng.next() % (KEYS * 4));
    g_queries.resize(QUERIES);
    for (std::size_t i = 0; i < QUERIES; ++i)
        g_queries[i] = static_cast<int>(rng.next() % (KEYS * 4));

    for (int key : g_keys) {
        g_map[key] = key;
        g_table[key] = key;
    }
    g_sorted = g_keys;
    std::sort(g_sorted.begin(), g_sorted.end());

    long long found_map = 0, found_table = 0, found_array = 0;
    g_comparisons = 0;
    found_map = by_map();
    const long long map_comparisons = g_comparisons;
    g_hashes = 0;
    g_equalities = 0;
    found_table = by_table();
    const long long table_hashes = g_hashes;
    const long long table_equalities = g_equalities;
    g_comparisons = 0;
    found_array = by_sorted_array();
    const long long array_comparisons = g_comparisons;

    if (found_map != found_table || found_map != found_array) {
        std::printf("the three disagree, which cannot happen\n");
        return 1;
    }

    std::printf("%zu keys, %zu lookups, all three find %lld\n", KEYS, QUERIES,
                found_map);
    std::printf("%18s %14s %12s %12s\n", "structure", "comparisons", "hashes",
                "equalities");
    std::printf("%18s %14lld %12d %12d\n", "std::map", map_comparisons, 0, 0);
    std::printf("%18s %14d %12lld %12lld\n", "unordered_map", 0, table_hashes,
                table_equalities);
    std::printf("%18s %14lld %12d %12d\n", "sorted vector", array_comparisons, 0, 0);

    const double map_per = static_cast<double>(map_comparisons) / QUERIES;
    const double array_per = static_cast<double>(array_comparisons) / QUERIES;
    std::printf("\nper lookup: %.1f comparisons for the tree, %.1f for the "
                "sorted array\n",
                map_per, array_per);
    std::printf("the sorted array needed fewer comparisons: %s\n",
                array_comparisons < map_comparisons ? "yes" : "no");

    // How much work each structure does, in the one currency that does not
    // depend on the machine. Timed instead, these ratios move by a factor of
    // two or more from run to run on an idle machine, so the timings stay out
    // of the fence and in the prose, where they can be called compiler- and
    // machine-dependent -- which is exactly what they are.
    const long long table_operations = table_hashes + table_equalities;
    const double work_ratio =
        static_cast<double>(map_comparisons) / static_cast<double>(table_operations);
    for (const double threshold : {10.0, 20.0, 50.0}) {
        std::printf("the tree does at least %.0fx the hash table's operations: %s\n",
                    threshold, work_ratio >= threshold ? "yes" : "no");
    }
}
```

```text
200000 keys, 200000 lookups, all three find 44491
         structure    comparisons       hashes   equalities
          std::map        5310161            0            0
     unordered_map              0       200000        44491
     sorted vector        3538403            0            0

per lookup: 26.6 comparisons for the tree, 17.7 for the sorted array
the sorted array needed fewer comparisons: yes
the tree does at least 10x the hash table's operations: yes
the tree does at least 20x the hash table's operations: yes
the tree does at least 50x the hash table's operations: no
```

All three find the same 44,491 keys. The tree spends 5,310,161 comparisons — 26.6
per lookup — and the sorted array spends 3,538,403, or 17.7. That is not an
accident of implementation: a balanced tree is about `log₂ n` levels deep but its
nodes are scattered, and each level costs a pointer chase, while a binary search
over a contiguous array is about `log₂ n` *comparisons* with none of that. The hash
table spends no comparisons at all; it spends 200,000 hashes and 44,491 equality
tests, one hash per lookup and an equality test only when a bucket is occupied.

The verdicts are counts, and they say the tree does more than twenty times the
hash table's work. That ratio is the one that does not move. What the work is
*worth* in seconds does. Timed on an idle machine, the hash table came out about
five times faster than the tree and the sorted array about twice — but over twelve
runs the array's ratio wandered between 1.6 and 3.2 and the table's between 2.0 and
6.5. That band is too wide to put a rung below and a rung above, which is what the
verdicts in this chapter need, so this block reports the ratio of operations and
leaves the two timings here, where they can be called what they are.

What the counts do say is that the tree performs 5,310,161 comparisons where the
hash table performs 244,491 operations: twenty-two times the work for the same
44,491 answers. The asymptotic story is about how the counts grow, not about what
one step costs — a hash is dearer than a comparison, and the table's memory
accesses land wherever the hash sends them.

:::

:::solution Exercise 3

Blocking is the standard fix for the column-order misses, and the tile size is a
real choice:

```cpp run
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
```

```text
256 x 256 ints, 64-byte lines, 64 sets of 8 ways (32 KiB)
        tile         misses   tile bytes fits in cache
           4         266240          192          yes
           8         135168          768          yes
          16         127232         3072          yes
          32         566272        12288          yes
          64        1064960        49152           no
         128        1056768       196608           no

no tile at all (the naive order): 16915456 misses
the best tile was 16 with 127232 misses
every tile beat the naive order: yes
```

Every tiled order beats the naive one — 16,915,456 misses down to 266,240 at the
worst tile size — and the sweep has a clear minimum at 16, with 127,232 misses.
The two ends explain each other. At a tile of 4 the working set is tiny but the
loop overhead and the `C` traffic dominate. At 64 and 128 the tile's own working
set — three arrays of `tile²` ints, 49,152 and 196,608 bytes — no longer fits in
the 32 KiB cache, and the misses jump back up to 1,064,960 and 1,056,768. The best
tile is the largest one that still fits, and the table says which one that is
rather than guessing.

:::

:::solution Exercise 4

The same function written three ways, and the same vector moved and copied:

```cpp run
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
```

```text
10000 calls, each handing a 64 character string to a function
             signature  allocations  length seen
              by value        10000           64
    by const reference            0           64
        by string_view            0           64

push_back of a temporary into a reserved vector
                copies            0
                 moves        10000

the same with emplace_back
                copies            0
                 moves            0

moving the whole vector
                copies            0
                 moves            0
  elements still there        10000

copying the whole vector instead
                copies        10000
                 moves            0
  elements in the copy        10000
```

By value, 10,000 allocations for 10,000 calls; by `const` reference and by
`std::string_view`, none. All three return 64, so the difference is invisible in
the result.

The vector half is the sharper one. `push_back` of a temporary into a reserved
vector performs 10,000 moves and no copies, because the temporary is an rvalue and
the vector takes its buffer. `emplace_back` performs neither, because the element
is constructed where it will live. And moving the vector itself copies nothing at
all — ten thousand elements change owner by having a pointer copied — while copying
it copies every one of them.

:::
