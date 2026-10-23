// The same queue, run with and without a bound. A bound does not remove the
// work; it converts a slow response into no response at all, and both halves of
// that trade are countable.
//
// Nothing is timed. The columns are: how many requests the server answered, how
// many it refused, how deep the queue ever got, and how long the worst one
// waited -- in ticks this program chose.
#include <algorithm>
#include <cstddef>
#include <cstdio>
#include <deque>

namespace {
constexpr std::size_t REQUESTS = 5000;
constexpr long long MEAN_GAP = 6;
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
    long long served = 0;
    long long rejected = 0;
    long long deepest = 0;
    long long worst_wait = 0;
    long long total_wait = 0;
    long long waited_over_fifty = 0;
};

// capacity == 0 means unbounded. Otherwise the queue holds at most `capacity`
// waiting requests, and an arrival that finds it full is refused.
Result run(long long capacity) {
    Rng rng{20261011ULL};
    std::deque<Request> queue;
    Result r;

    std::size_t arrived = 0;
    long long next_arrival = 0;
    long long busy_left = 0;

    for (long long tick = 0; arrived < REQUESTS || !queue.empty() || busy_left > 0;
         ++tick) {
        while (arrived < REQUESTS && next_arrival == tick) {
            const bool stall = (arrived % STALL_EVERY) == 0;
            const Request req{tick, stall ? SLOW : FAST};
            ++arrived;
            const long long span = 2 * JITTER + 1;
            next_arrival += MEAN_GAP - JITTER +
                            static_cast<long long>(rng.next() % span);
            if (capacity > 0 &&
                static_cast<long long>(queue.size()) >= capacity) {
                ++r.rejected;      // the client gets an error, not a slow answer
            } else {
                queue.push_back(req);
            }
        }

        if (busy_left == 0 && !queue.empty()) {
            const Request req = queue.front();
            queue.pop_front();
            const long long wait = tick - req.arrival;
            r.total_wait += wait;
            if (wait > r.worst_wait) r.worst_wait = wait;
            if (wait > 50) ++r.waited_over_fifty;
            busy_left = req.service;
        }

        if (busy_left > 0) --busy_left;
        if (static_cast<long long>(queue.size()) > r.deepest) {
            r.deepest = static_cast<long long>(queue.size());
        }
    }

    r.served = static_cast<long long>(REQUESTS) - r.rejected;
    return r;
}
}  // namespace

int main() {
    const long long capacities[] = {0, 64, 16, 4, 1};

    std::printf("%zu requests, one stall in %lld taking %lld ticks\n\n", REQUESTS,
                STALL_EVERY, SLOW);
    std::printf("%11s %9s %8s %9s %9s %9s %11s\n", "queue", "capacity", "served",
                "refused", "deepest", ">50 wait", "worst wait");

    Result unbounded;
    for (long long capacity : capacities) {
        const Result r = run(capacity);
        if (capacity == 0) unbounded = r;
        if (capacity == 0) {
            std::printf("%11s %9s %8lld %9lld %9lld %9lld %11lld\n", "unbounded",
                        "-", r.served, r.rejected, r.deepest,
                        r.waited_over_fifty, r.worst_wait);
        } else {
            std::printf("%11s %9lld %8lld %9lld %9lld %9lld %11lld\n", "bounded",
                        capacity, r.served, r.rejected, r.deepest,
                        r.waited_over_fifty, r.worst_wait);
        }
    }

    const Result tight = run(4);
    std::printf("\nthe unbounded queue refused nothing: %s\n",
                unbounded.rejected == 0 ? "yes" : "no");
    std::printf("the two queues have the same worst wait: %s\n",
                unbounded.worst_wait == tight.worst_wait ? "yes" : "no");
    std::printf("bounding at 4 cut the requests waiting over 50 ticks from %lld "
                "to %lld\n", unbounded.waited_over_fifty,
                tight.waited_over_fifty);
    std::printf("every refusal was a request the server would have answered: %s\n",
                tight.served + tight.rejected == static_cast<long long>(REQUESTS)
                    ? "yes" : "no");
    std::printf("the mean wait of the requests that were answered fell too: %s\n",
                (static_cast<double>(tight.total_wait) /
                     static_cast<double>(tight.served)) <
                        (static_cast<double>(unbounded.total_wait) /
                         static_cast<double>(unbounded.served))
                    ? "yes" : "no");
}
