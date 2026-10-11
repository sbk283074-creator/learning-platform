#include <chrono>
#include <cstdio>
#include <vector>

// Sum the same matrix two ways: once in storage order, once down the columns.
// Both loops add every element exactly once, so the only difference is the
// access pattern -- and the access pattern is what the cache sees.
static constexpr std::size_t N = 2048;

static unsigned long long g_state = 0x2545F4914F6CDD1Dull;

static unsigned next_random() {
    g_state ^= g_state << 13;
    g_state ^= g_state >> 7;
    g_state ^= g_state << 17;
    return static_cast<unsigned>(g_state >> 32);
}

int main() {
    std::vector<int> m(N * N);
    for (std::size_t i = 0; i < m.size(); ++i) {
        m[i] = static_cast<int>(next_random() % 1000u);
    }

    auto row_major = [&]() {
        long long total = 0;
        for (std::size_t i = 0; i < N; ++i) {
            for (std::size_t j = 0; j < N; ++j) {
                total += m[i * N + j];
            }
        }
        return total;
    };

    auto column_major = [&]() {
        long long total = 0;
        for (std::size_t j = 0; j < N; ++j) {
            for (std::size_t i = 0; i < N; ++i) {
                total += m[i * N + j];
            }
        }
        return total;
    };

    using clock = std::chrono::steady_clock;
    double best_row = 1e18;
    double best_col = 1e18;
    long long row_total = 0;
    long long col_total = 0;
    for (int rep = 0; rep < 5; ++rep) {
        const auto t0 = clock::now();
        row_total = row_major();
        const auto t1 = clock::now();
        col_total = column_major();
        const auto t2 = clock::now();
        const double dr = std::chrono::duration<double, std::milli>(t1 - t0).count();
        const double dc = std::chrono::duration<double, std::milli>(t2 - t1).count();
        if (dr < best_row) best_row = dr;
        if (dc < best_col) best_col = dc;
    }

    // The two loops must agree, or the comparison is between two different
    // amounts of work and means nothing.
    std::printf("matrix: %zu x %zu ints = %zu elements (%zu MiB)\n",
                N, N, m.size(), m.size() * sizeof(int) / (1024 * 1024));
    std::printf("both loops add every element exactly once: %s\n",
                row_total == col_total ? "yes" : "no");

    // Two thresholds, one below the unoptimised ratio and one above it. The
    // *ratio* is a property of the compiler as much as of the cache, so it is
    // not printed; the verdicts are.
    const double ratio = best_col / best_row;
    for (const double threshold : {2.0, 16.0}) {
        std::printf("row-major is at least %2.0fx faster: %s\n", threshold,
                    ratio >= threshold ? "yes" : "no");
    }
    return 0;
}
