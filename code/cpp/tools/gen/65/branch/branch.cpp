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
