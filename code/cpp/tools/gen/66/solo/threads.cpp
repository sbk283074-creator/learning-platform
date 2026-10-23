// When one thread is enough, and when it is not -- answered by counting rather
// than by trying it.
//
// Two workloads, one server, a sweep over the number of workers:
//
//   uniform -- every request costs the same. The queue is a waiting room, and a
//              second worker has nothing to do.
//   skewed  -- one request in twenty costs twenty-five times as much. Now the
//              queue is a traffic jam, and the second worker matters.
//
// The counts are: how many requests were answered, how long the worst one
// waited, and how many workers were ever busy. Nothing is timed.
#include <algorithm>
#include <cstddef>
#include <cstdio>
#include <deque>
#include <vector>

namespace {
constexpr long long TOTAL_TICKS = 4000;
constexpr long long MEAN_GAP = 12;
constexpr long long JITTER = 3;
constexpr long long FAST = 4;
constexpr long long SLOW = 100;
constexpr long long SLOW_EVERY = 20;

struct Rng {
    unsigned long long state;
    unsigned long long next() {
        state ^= state << 13;
        state ^= state >> 7;
        state ^= state << 17;
        return state;
    }
};

struct Result {
    long long arrived = 0;
    long long served = 0;
    long long worst_wait = 0;
    long long waited_over_twenty = 0;
    long long workers_used = 0;
    long long deepest = 0;
};

struct Request {
    long long arrival;
    long long service;
};

Result run(long long workers, bool skewed) {
    Rng rng{skewed ? 20261011ULL : 777ULL};
    std::deque<Request> queue;
    std::vector<long long> busy_left(workers, 0);
    Result r;

    long long next_arrival = 0;
    long long ordinal = 0;

    for (long long tick = 0; tick < TOTAL_TICKS; ++tick) {
        while (next_arrival == tick) {
            const bool slow = skewed && (ordinal % SLOW_EVERY == 0);
            queue.push_back(Request{tick, slow ? SLOW : FAST});
            ++r.arrived;
            ++ordinal;
            const long long span = 2 * JITTER + 1;
            next_arrival += MEAN_GAP - JITTER +
                            static_cast<long long>(rng.next() % span);
        }

        for (long long w = 0; w < workers; ++w) {
            if (busy_left[w] == 0 && !queue.empty()) {
                const Request req = queue.front();
                queue.pop_front();
                ++r.served;
                const long long wait = tick - req.arrival;
                if (wait > r.worst_wait) r.worst_wait = wait;
                if (wait > 20) ++r.waited_over_twenty;
                busy_left[w] = req.service;
            }
            if (busy_left[w] > 0) --busy_left[w];
        }

        if (static_cast<long long>(queue.size()) > r.deepest) {
            r.deepest = static_cast<long long>(queue.size());
        }
    }

    for (long long w = 0; w < workers; ++w) {
        if (busy_left[w] > 0) ++r.workers_used;
    }
    return r;
}
}  // namespace

int main() {
    const long long worker_counts[] = {1, 2, 4, 8};

    std::printf("%lld ticks, arrivals averaging one every %lld\n", TOTAL_TICKS,
                MEAN_GAP);
    std::printf("uniform: every request costs %lld ticks\n", FAST);
    std::printf("skewed:  one request in %lld costs %lld ticks, the rest %lld\n\n",
                SLOW_EVERY, SLOW, FAST);
    std::printf("%9s %7s %10s %9s %11s %11s\n", "workload", "workers", "answered",
                "deepest", "worst wait", "waited >20");

    Result uniform_one, uniform_two, skewed_one, skewed_two;
    for (int k = 0; k < 2; ++k) {
        const bool skewed = (k == 1);
        for (long long w : worker_counts) {
            const Result r = run(w, skewed);
            std::printf("%9s %7lld %10lld %9lld %11lld %11lld\n",
                        skewed ? "skewed" : "uniform", w, r.served, r.deepest,
                        r.worst_wait, r.waited_over_twenty);
            if (!skewed && w == 1) uniform_one = r;
            if (!skewed && w == 2) uniform_two = r;
            if (skewed && w == 1) skewed_one = r;
            if (skewed && w == 2) skewed_two = r;
        }
    }

    std::printf("\nthe queue is what the arrivals leave behind\n");
    std::printf("with uniform work no request ever waited: %s\n",
                uniform_one.worst_wait == 0 && uniform_two.worst_wait == 0 ? "yes"
                                                                          : "no");
    std::printf("with skewed work and one worker, %lld of %lld requests waited "
                "over 20 ticks\n", skewed_one.waited_over_twenty,
                skewed_one.served);
    std::printf("with two workers, %lld did\n", skewed_two.waited_over_twenty);
    std::printf("one worker answered %lld of the %lld skewed requests and two "
                "answered %lld\n", skewed_one.served, skewed_one.arrived,
                skewed_two.served);
    std::printf("so the second worker bought latency, not throughput: %s\n",
                skewed_one.served == skewed_two.served &&
                        skewed_two.worst_wait < skewed_one.worst_wait
                    ? "yes" : "no");
    std::printf("and it bought nothing at all on the uniform workload: %s\n",
                uniform_one.deepest == uniform_two.deepest &&
                        uniform_one.worst_wait == uniform_two.worst_wait
                    ? "yes" : "no");
}
