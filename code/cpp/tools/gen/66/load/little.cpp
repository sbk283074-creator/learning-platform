// Little's law, run rather than quoted.
//
// L = lambda * W says that the average number of requests in the system equals
// the arrival rate times the average time each one spends there. It is a theorem
// about any system that conserves requests, not a finding about this one, and
// the reason to compute it is that it lets you get the third number from the two
// you can measure.
//
// The identity is checked here as integers: the sum, over every tick, of how
// many requests were in the system must equal the sum, over every request, of
// how many ticks it was in the system. Both are counts.
#include <cstddef>
#include <cstdio>
#include <deque>

namespace {
constexpr std::size_t REQUESTS = 5000;
constexpr long long JITTER = 2;
constexpr long long FAST = 2;
constexpr long long SLOW = 200;
constexpr long long STALL_EVERY = 1000;

struct Rng {
    unsigned long long state;
    unsigned long long next() {
        state ^= state << 13;
        state ^= state >> 7;
        state ^= state << 17;
        return state;
    }
};

struct Request {
    long long arrival;
    long long service;
};

struct Result {
    long long ticks = 0;
    long long by_tick = 0;    // summed over ticks: how many were in the system
    long long by_request = 0; // summed over requests: how long each one stayed
    long long peak = 0;       // the most in the system at any one time
    long long waited_over_fifty = 0;
};

Result run(long long mean_gap) {
    Rng rng{20261011ULL};
    std::deque<Request> queue;
    Result r;

    std::size_t arrived = 0;
    long long next_arrival = 0;
    long long busy_left = 0;
    long long current_arrival = 0;

    long long tick = 0;
    for (; arrived < REQUESTS || !queue.empty() || busy_left > 0; ++tick) {
        while (arrived < REQUESTS && next_arrival == tick) {
            const bool stall = (arrived % STALL_EVERY) == 0;
            queue.push_back(Request{tick, stall ? SLOW : FAST});
            ++arrived;
            const long long span = 2 * JITTER + 1;
            next_arrival += mean_gap - JITTER +
                            static_cast<long long>(rng.next() % span);
        }

        if (busy_left == 0 && !queue.empty()) {
            const Request req = queue.front();
            queue.pop_front();
            current_arrival = req.arrival;
            if (tick - req.arrival > 50) ++r.waited_over_fifty;
            busy_left = req.service;
        }

        // Counted before the tick's work, so a request that departs at the end
        // of this tick is counted as having been here for it.
        const long long in_system =
            static_cast<long long>(queue.size()) + (busy_left > 0 ? 1 : 0);
        r.by_tick += in_system;
        if (in_system > r.peak) r.peak = in_system;

        if (busy_left > 0) {
            --busy_left;
            if (busy_left == 0) {
                // Departs at the end of this tick, having been present for every
                // tick from its arrival to now, inclusive.
                r.by_request += tick - current_arrival + 1;
            }
        }
    }
    r.ticks = tick;
    return r;
}
}  // namespace

int main() {
    const long long gaps[] = {4, 5, 6, 8, 12, 20};

    std::printf("%zu requests per run, one stall in %lld taking %lld ticks\n\n",
                REQUESTS, STALL_EVERY, SLOW);
    std::printf("%5s %11s %9s %9s %9s %10s %6s\n", "gap", "lambda/100", "ticks",
                "mean W", "mean L", "lambda*W", "peak");

    bool identity_holds = true;
    bool product_holds = true;
    bool peak_over_mean = true;
    double mean_at_four = 0.0;
    double mean_at_twenty = 0.0;
    long long peak_at_four = 0;
    long long peak_at_twenty = 0;
    for (long long gap : gaps) {
        const Result r = run(gap);
        const double lambda = static_cast<double>(REQUESTS) /
                              static_cast<double>(r.ticks);
        const double mean_w = static_cast<double>(r.by_request) /
                              static_cast<double>(REQUESTS);
        const double mean_l = static_cast<double>(r.by_tick) /
                              static_cast<double>(r.ticks);
        if (r.by_tick != r.by_request) identity_holds = false;
        if (lambda * mean_w < mean_l - 0.005 || lambda * mean_w > mean_l + 0.005) {
            product_holds = false;
        }
        if (r.peak < 2 * mean_l) peak_over_mean = false;
        if (gap == 4) {
            mean_at_four = mean_l;
            peak_at_four = r.peak;
        }
        if (gap == 20) {
            mean_at_twenty = mean_l;
            peak_at_twenty = r.peak;
        }
        std::printf("%5lld %11.2f %9lld %9.2f %9.2f %10.2f %6lld\n", gap,
                    100.0 * lambda, r.ticks, mean_w, mean_l, lambda * mean_w,
                    r.peak);
    }

    std::printf("\nlambda is requests per tick; W is the mean ticks a request "
                "spends in the system\n");
    std::printf("the sum over ticks equals the sum over requests: %s\n",
                identity_holds ? "yes" : "no");
    std::printf("the computed lambda*W equals the measured mean L: %s\n",
                product_holds ? "yes" : "no");
    std::printf("the peak is at least twice the mean at every arrival rate: %s\n",
                peak_over_mean ? "yes" : "no");
    std::printf("from a gap of 4 to a gap of 20 the mean falls by a factor of "
                "%.1f\n", mean_at_four / mean_at_twenty);
    std::printf("and the peak falls by a factor of %.1f, from %lld to %lld\n",
                static_cast<double>(peak_at_four) /
                    static_cast<double>(peak_at_twenty),
                peak_at_four, peak_at_twenty);
    std::printf("so the mean tracks the load and the peak tracks the stall: %s\n",
                mean_at_four / mean_at_twenty >
                        3.0 * (static_cast<double>(peak_at_four) /
                               static_cast<double>(peak_at_twenty))
                    ? "yes" : "no");
}
