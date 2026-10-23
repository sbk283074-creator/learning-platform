// The accept backlog, counted.
//
// A listening socket has a queue of connections the kernel has completed but the
// application has not accepted yet. When that queue is full, further connections
// are not queued -- they are dropped, and the client finds out by timing out and
// retrying. The backlog is therefore a number with two effects, and both of them
// are counts: how deep the queue ever gets, and how many connections never made
// it.
//
// The arrival pattern here is the one that makes a backlog matter: a burst, then
// a quiet period. The application accepts at a fixed rate throughout.
#include <cstddef>
#include <cstdio>
#include <deque>

namespace {
constexpr long long TOTAL_TICKS = 6000;
constexpr long long BURST_END = 500;    // one arrival per tick up to here
constexpr long long QUIET_GAP = 10;     // one arrival every ten ticks after
constexpr long long ACCEPT_EVERY = 4;   // the application accepts one per four

struct Result {
    long long arrivals = 0;
    long long accepted = 0;
    long long refused = 0;
    long long deepest = 0;
    long long worst_wait = 0;
};

// backlog == 0 means the queue is unbounded, which is what a very large backlog
// approximates.
Result run(long long backlog) {
    Result r;
    std::deque<long long> arrived_at;   // the tick each queued connection arrived
    long long next_quiet = BURST_END;
    long long accept_timer = 0;

    for (long long tick = 0; tick < TOTAL_TICKS; ++tick) {
        const bool arrives =
            (tick < BURST_END) || (tick == next_quiet && tick >= BURST_END);
        if (tick == next_quiet && tick >= BURST_END) next_quiet += QUIET_GAP;

        if (arrives) {
            ++r.arrivals;
            if (backlog > 0 && static_cast<long long>(arrived_at.size()) >= backlog) {
                ++r.refused;      // dropped by the kernel; the client will retry
            } else {
                arrived_at.push_back(tick);
                if (static_cast<long long>(arrived_at.size()) > r.deepest) {
                    r.deepest = static_cast<long long>(arrived_at.size());
                }
            }
        }

        accept_timer = (accept_timer + 1) % ACCEPT_EVERY;
        if (accept_timer == 0 && !arrived_at.empty()) {
            const long long arrived = arrived_at.front();
            arrived_at.pop_front();
            ++r.accepted;
            const long long wait = tick - arrived;
            if (wait > r.worst_wait) r.worst_wait = wait;
        }
    }
    return r;
}
}  // namespace

int main() {
    const long long backlogs[] = {1, 4, 16, 64, 1024};

    std::printf("a burst of %lld connections, then one every %lld ticks, for %lld "
                "ticks\n", BURST_END, QUIET_GAP, TOTAL_TICKS);
    std::printf("the application accepts one every %lld ticks\n\n", ACCEPT_EVERY);
    std::printf("%10s %10s %10s %10s %11s\n", "backlog", "accepted", "refused",
                "deepest", "worst wait");

    Result results[5];
    for (std::size_t i = 0; i < 5; ++i) {
        results[i] = run(backlogs[i]);
        std::printf("%10lld %10lld %10lld %10lld %11lld\n", backlogs[i],
                    results[i].accepted, results[i].refused, results[i].deepest,
                    results[i].worst_wait);
    }

    const Result tiny = results[0];
    const Result big = results[4];

    std::printf("\nthe kernel drops a connection it cannot queue; the client sees "
                "a timeout\n");
    std::printf("a backlog of 1 refused %lld and a backlog of 64 refused %lld\n",
                tiny.refused, results[3].refused);
    std::printf("a backlog of 1024 refused nothing: %s\n",
                big.refused == 0 ? "yes" : "no");
    std::printf("every arrival was either accepted or refused: %s\n",
                tiny.accepted + tiny.refused == tiny.arrivals &&
                        big.accepted + big.refused == big.arrivals
                    ? "yes" : "no");
    std::printf("the worst wait grows with the backlog: %s\n",
                big.worst_wait > tiny.worst_wait ? "yes" : "no");
    std::printf("a bigger backlog trades refusals for a longer queue: %s\n",
                big.refused < tiny.refused && big.worst_wait > tiny.worst_wait
                    ? "yes" : "no");
}
