// Utilisation, and why a graph of it is a bad capacity signal.
//
// Utilisation is the fraction of the time the server was busy, and it is the
// number on every dashboard. It is also a count, so it can be swept exactly. The
// thing the sweep shows is that utilisation is not proportional to how bad the
// queue is: between a third busy and three quarters busy, the utilisation moves
// by a factor of two and the queue moves by a factor of sixteen.
#include <cstddef>
#include <cstdio>
#include <deque>

namespace {
constexpr std::size_t REQUESTS = 20000;
constexpr long long JITTER = 2;
constexpr long long SERVICE = 2;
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

struct Queued {
    long long arrival;
    long long service;
};

struct Result {
    long long ticks = 0;
    long long busy = 0;
    long long deepest = 0;
    long long waited_over_twenty = 0;
    long long queue_ticks = 0;
};

Result run(long long mean_gap) {
    Rng rng{20261011ULL};
    std::deque<Queued> queue;
    Result r;

    std::size_t arrived = 0;
    long long next_arrival = 0;
    long long busy_left = 0;

    long long tick = 0;
    for (; arrived < REQUESTS || !queue.empty() || busy_left > 0; ++tick) {
        while (arrived < REQUESTS && next_arrival == tick) {
            const bool stall = (arrived % STALL_EVERY) == 0;
            queue.push_back(Queued{tick, stall ? SLOW : SERVICE});
            ++arrived;
            const long long span = 2 * JITTER + 1;
            next_arrival += mean_gap - JITTER +
                            static_cast<long long>(rng.next() % span);
        }

        if (busy_left == 0 && !queue.empty()) {
            const Queued q = queue.front();
            queue.pop_front();
            if (tick - q.arrival > 20) ++r.waited_over_twenty;
            busy_left = q.service;
        }
        if (busy_left > 0) {
            ++r.busy;
            --busy_left;
        }

        r.queue_ticks += static_cast<long long>(queue.size());
        if (static_cast<long long>(queue.size()) > r.deepest) {
            r.deepest = static_cast<long long>(queue.size());
        }
    }

    r.ticks = tick;
    return r;
}

long long mean_queue_x100(const Result& r) {
    return 100 * r.queue_ticks / (r.ticks == 0 ? 1 : r.ticks);
}
}  // namespace

int main() {
    const long long gaps[] = {8, 6, 5, 4, 3};

    std::printf("%zu requests, %lld ticks of work each, one in %lld costing %lld\n\n",
                REQUESTS, SERVICE, STALL_EVERY, SLOW);
    std::printf("%6s %13s %12s %10s %12s\n", "gap", "utilisation", "mean queue",
                "deepest", "waited >20");

    Result quiet;
    Result busy;
    for (long long gap : gaps) {
        const Result r = run(gap);
        if (gap == gaps[0]) quiet = r;
        if (gap == gaps[4]) busy = r;
        std::printf("%6lld %12.1f%% %12.2f %10lld %12lld\n", gap,
                    100.0 * static_cast<double>(r.busy) /
                        static_cast<double>(r.ticks),
                    static_cast<double>(mean_queue_x100(r)) / 100.0, r.deepest,
                    r.waited_over_twenty);
    }

    const double busy_pct = 100.0 * static_cast<double>(busy.busy) /
                            static_cast<double>(busy.ticks);
    const double quiet_pct = 100.0 * static_cast<double>(quiet.busy) /
                             static_cast<double>(quiet.ticks);
    const double busy_queue = static_cast<double>(mean_queue_x100(busy));
    const double quiet_queue = static_cast<double>(mean_queue_x100(quiet));

    std::printf("\nmean queue is the average number waiting, in requests\n");
    std::printf("utilisation rose from %.1f to %.1f per cent, a factor of %.1f\n",
                quiet_pct, busy_pct, busy_pct / quiet_pct);
    std::printf("the mean queue rose from %.2f to %.2f, a factor of %.1f\n",
                quiet_queue / 100.0, busy_queue / 100.0,
                busy_queue / quiet_queue);
    std::printf("the queue grows faster than the utilisation does: %s\n",
                busy_queue / quiet_queue > busy_pct / quiet_pct ? "yes" : "no");
    std::printf("at %lld ticks between arrivals the queue still empties: %s\n",
                gaps[0], quiet.deepest < 40 ? "yes" : "no");
    std::printf("the busiest row is over seventy per cent busy: %s\n",
                busy_pct > 70.0 ? "yes" : "no");
    std::printf("the busiest row is under eighty per cent busy: %s\n",
                busy_pct < 80.0 ? "yes" : "no");
}
