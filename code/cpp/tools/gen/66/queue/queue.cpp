// A server modelled as a queue, so that the thing a load test reports as a
// duration becomes a count.
//
// Time here is a tick, and a tick is a number this program chooses, not a clock
// it reads. Every quantity printed is exact: the number of requests, the tick
// each one waited, the depth of the queue. Nothing is timed, so nothing moves
// when the machine is busy.
//
// The service time is deliberately boring -- two ticks -- except for one request
// in a hundred that takes two hundred. That is what a real server looks like: a
// tight distribution with a tail, and the tail is the whole story.
#include <algorithm>
#include <cstddef>
#include <cstdio>
#include <deque>
#include <vector>

namespace {
constexpr std::size_t REQUESTS = 5000;
constexpr long long MEAN_GAP = 6;      // arrivals average one every 6 ticks
constexpr long long JITTER = 2;        // ... spread over MEAN_GAP +/- JITTER
constexpr long long FAST = 2;          // ticks of work for a normal request
constexpr long long SLOW = 200;        // ticks of work for the 1-in-100 stall
constexpr long long STALL_EVERY = 1000;

// A named generator, so the stream is the same on every machine and in every
// run. std::rand is not evidence: its sequence is not part of any standard.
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

long long percentile(const std::vector<long long>& sorted, int p) {
    // Nearest rank: the smallest value at or above the p-th percentile. Exact,
    // and defined for every p and every n.
    const std::size_t n = sorted.size();
    std::size_t rank = (static_cast<std::size_t>(p) * n + 99) / 100;
    if (rank == 0) rank = 1;
    if (rank > n) rank = n;
    return sorted[rank - 1];
}
}  // namespace

int main() {
    Rng rng{20261011ULL};

    std::deque<Request> queue;
    std::vector<long long> waits;
    waits.reserve(REQUESTS);

    std::size_t arrived = 0;
    long long next_arrival = 0;
    long long busy_left = 0;      // ticks of work left on the request in service
    long long slow_requests = 0;
    long long deepest = 0;
    long long time_in_system = 0; // summed over ticks, for the check below

    for (long long tick = 0; arrived < REQUESTS || !queue.empty() || busy_left > 0;
         ++tick) {
        // 1. Everything scheduled to arrive at this tick joins the queue.
        while (arrived < REQUESTS && next_arrival == tick) {
            const bool stall = (arrived % STALL_EVERY) == 0;
            if (stall) ++slow_requests;
            queue.push_back(Request{tick, stall ? SLOW : FAST});
            ++arrived;
            const long long span = 2 * JITTER + 1;
            next_arrival += MEAN_GAP - JITTER +
                            static_cast<long long>(rng.next() % span);
        }

        // 2. If the server is idle, it takes the head of the queue.
        if (busy_left == 0 && !queue.empty()) {
            const Request r = queue.front();
            queue.pop_front();
            waits.push_back(tick - r.arrival);
            busy_left = r.service;
        }

        // 3. One tick of work.
        if (busy_left > 0) --busy_left;

        // 4. Whatever is still here has been in the system for this tick.
        time_in_system += static_cast<long long>(queue.size()) +
                          (busy_left > 0 ? 1 : 0);
        if (static_cast<long long>(queue.size()) > deepest) {
            deepest = static_cast<long long>(queue.size());
        }
    }

    std::vector<long long> sorted = waits;
    std::sort(sorted.begin(), sorted.end());

    long long total_wait = 0;
    for (long long w : waits) total_wait += w;

    const long long p50 = percentile(sorted, 50);
    const long long p90 = percentile(sorted, 90);
    const long long p99 = percentile(sorted, 99);
    const long long worst = sorted.back();

    long long over_ten = 0;
    long long over_fifty = 0;
    for (long long w : waits) {
        if (w > 10) ++over_ten;
        if (w > 50) ++over_fifty;
    }

    std::printf("%zu requests, arrivals averaging one every %lld ticks\n",
                REQUESTS, MEAN_GAP);
    std::printf("%lld ticks of work each, except one in %lld which takes %lld\n\n",
                FAST, STALL_EVERY, SLOW);

    std::printf("%14s %12s\n", "statistic", "wait ticks");
    std::printf("%14s %12lld\n", "median", p50);
    std::printf("%14s %12lld\n", "p90", p90);
    std::printf("%14s %12lld\n", "p99", p99);
    std::printf("%14s %12lld\n", "worst", worst);
    std::printf("%14s %12.1f\n", "mean",
                static_cast<double>(total_wait) / static_cast<double>(REQUESTS));

    std::printf("\n%14s %12lld\n", "slow requests", slow_requests);
    std::printf("%14s %12lld\n", "waited > 10", over_ten);
    std::printf("%14s %12lld\n", "waited > 50", over_fifty);
    std::printf("%14s %12lld\n", "deepest queue", deepest);
    std::printf("%14s %12lld\n", "ticks of work", time_in_system);

    const double mean = static_cast<double>(total_wait) /
                        static_cast<double>(REQUESTS);
    std::printf("\nthe mean wait is less than a tenth of the p99: %s\n",
                mean * 10.0 < static_cast<double>(p99) ? "yes" : "no");
    std::printf("fewer than one request in ten waited more than 10 ticks: %s\n",
                over_ten * 10 < static_cast<long long>(REQUESTS) ? "yes" : "no");
    std::printf("the worst wait is at least twenty times the mean wait: %s\n",
                static_cast<double>(worst) >= 20.0 * mean ? "yes" : "no");
}
