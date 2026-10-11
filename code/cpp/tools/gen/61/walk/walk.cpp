#include <chrono>
#include <cstdio>
#include <list>
#include <vector>

// The same n ints, traversed to the end, in a vector and in a list. The list has
// the same elements and the same sum -- and whether that costs more is not a
// question the source can answer, because the answer depends on the compiler.
// The block prints verdicts, not durations.
static constexpr std::size_t N = 1u << 20;

int main() {
    std::vector<int> v(N);
    for (std::size_t i = 0; i < N; ++i) {
        v[i] = static_cast<int>(i);
    }
    const std::list<int> l(v.begin(), v.end());

    auto sum_vector = [&v]() {
        long long total = 0;
        for (const int x : v) {
            total += x;
        }
        return total;
    };

    auto sum_list = [&l]() {
        long long total = 0;
        for (const int x : l) {
            total += x;
        }
        return total;
    };

    using clock = std::chrono::steady_clock;
    double best_vector = 1e18;
    double best_list = 1e18;
    long long vector_total = 0;
    long long list_total = 0;
    for (int rep = 0; rep < 5; ++rep) {
        const auto t0 = clock::now();
        vector_total = sum_vector();
        const auto t1 = clock::now();
        list_total = sum_list();
        const auto t2 = clock::now();
        const double dv = std::chrono::duration<double, std::milli>(t1 - t0).count();
        const double dl = std::chrono::duration<double, std::milli>(t2 - t1).count();
        if (dv < best_vector) best_vector = dv;
        if (dl < best_list) best_list = dl;
    }

    std::printf("elements: %zu, and both sums agree: %s\n", N,
                vector_total == list_total ? "yes" : "no");

    const double ratio = best_list / best_vector;
    for (const double threshold : {2.0, 8.0}) {
        std::printf("vector traversal is at least %2.0fx faster: %s\n", threshold,
                    ratio >= threshold ? "yes" : "no");
    }
    return 0;
}
