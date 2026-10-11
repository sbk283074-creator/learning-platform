// Two load generators against one server, and the number that explains why a
// load test so often reports a latency nobody in production sees.
//
// The server is the same in both runs: two ticks of work per request, with a
// stop-the-world pause of two hundred ticks three times during the run. What
// differs is the generator.
//
//   open loop   -- requests are issued on a schedule, whether or not the last
//                  one has come back. This is what a client population does.
//   closed loop -- a request is issued only when an earlier one returns. This is
//                  what most load-testing tools do, and it cannot send a request
//                  during a stall, because it is waiting for one.
//
// The count that shows the problem is the third column: how many requests each
// generator issued while the server was paused. The closed loop issues none, so
// it has no sample to report, so its p99 is the latency of a system that never
// stalled.
#include <algorithm>
#include <cstddef>
#include <cstdio>
#include <deque>
#include <vector>

namespace {
constexpr long long TOTAL_TICKS = 9000;
constexpr long long SERVICE = 2;
constexpr long long OPEN_GAP = 6;

struct Stall {
    long long start;
    long long ticks;
};
const Stall STALLS[] = {{1000, 200}, {4000, 200}, {7000, 200}};

bool in_stall(long long tick, long long* which) {
    for (std::size_t i = 0; i < sizeof(STALLS) / sizeof(STALLS[0]); ++i) {
        if (tick >= STALLS[i].start && tick < STALLS[i].start + STALLS[i].ticks) {
            if (which) *which = static_cast<long long>(i);
            return true;
        }
    }
    return false;
}

struct Result {
    long long completed = 0;
    long long issued_in_stall = 0;
    long long stalled_longer_than_hundred = 0;
    std::vector<long long> latency;
};

long long percentile(const std::vector<long long>& sorted, int p) {
    const std::size_t n = sorted.size();
    std::size_t rank = (static_cast<std::size_t>(p) * n + 99) / 100;
    if (rank == 0) rank = 1;
    if (rank > n) rank = n;
    return sorted[rank - 1];
}

struct Pending {
    long long arrival;
};

// One tick loop, shared by both generators. `concurrency` of 0 means open loop.
Result simulate(long long concurrency) {
    Result r;
    std::deque<Pending> queue;

    long long next_open_arrival = 0;
    long long to_issue = concurrency;   // closed loop starts with a full window
    long long busy_left = 0;
    long long current_arrival = 0;

    for (long long tick = 0; tick < TOTAL_TICKS; ++tick) {
        if (in_stall(tick, nullptr)) {
            // The server is paused. Nothing arrives from a closed loop, because
            // every request it has is still in flight.
            continue;
        }

        if (concurrency == 0) {
            while (next_open_arrival <= tick) {
                queue.push_back(Pending{next_open_arrival});
                next_open_arrival += OPEN_GAP;
            }
        } else {
            for (long long i = 0; i < to_issue; ++i) queue.push_back(Pending{tick});
            to_issue = 0;
        }

        if (busy_left == 0 && !queue.empty()) {
            const Pending p = queue.front();
            queue.pop_front();
            current_arrival = p.arrival;
            busy_left = SERVICE;
        }

        if (busy_left > 0) {
            --busy_left;
            if (busy_left == 0) {
                const long long latency = tick - current_arrival + 1;
                r.latency.push_back(latency);
                ++r.completed;
                if (latency >= 100) ++r.stalled_longer_than_hundred;
                if (concurrency > 0) to_issue = 1;
            }
        }
    }

    // How many requests this generator put on the wire while the server was
    // paused: for the open loop, the schedule says; for the closed loop, zero by
    // construction, because it was waiting.
    if (concurrency == 0) {
        for (const Stall& s : STALLS) {
            for (long long t = s.start; t < s.start + s.ticks; ++t) {
                if (t % OPEN_GAP == 0) ++r.issued_in_stall;
            }
        }
    }
    return r;
}
}  // namespace

int main() {
    const Result open = simulate(0);
    const Result one = simulate(1);
    const Result eight = simulate(8);

    std::printf("one server, %lld ticks of work per request, three stalls of %lld "
                "ticks\n\n", SERVICE, STALLS[0].ticks);
    std::printf("%12s %11s %12s %12s %12s %12s\n", "generator", "completed",
                "issued/stall", "p50", "p99", "worst");

    struct Row {
        const char* name;
        const Result* r;
    };
    const Row rows[] = {{"open loop", &open}, {"closed, 1", &one},
                        {"closed, 8", &eight}};
    for (const Row& row : rows) {
        std::vector<long long> sorted = row.r->latency;
        std::sort(sorted.begin(), sorted.end());
        std::printf("%12s %11lld %12lld %12lld %12lld %12lld\n", row.name,
                    row.r->completed, row.r->issued_in_stall,
                    percentile(sorted, 50), percentile(sorted, 99),
                    sorted.back());
    }

    std::vector<long long> open_sorted = open.latency;
    std::sort(open_sorted.begin(), open_sorted.end());
    std::vector<long long> one_sorted = one.latency;
    std::sort(one_sorted.begin(), one_sorted.end());

    std::printf("\nlatencies are ticks in the system, so they are counts\n");
    std::printf("the closed loop issued nothing during a stall: %s\n",
                one.issued_in_stall == 0 && eight.issued_in_stall == 0 ? "yes"
                                                                      : "no");
    std::printf("the open loop issued %lld requests during the three stalls\n",
                open.issued_in_stall);
    std::printf("the open loop's p99 is at least ten times the closed loop's: %s\n",
                percentile(open_sorted, 99) >=
                        10 * percentile(one_sorted, 99)
                    ? "yes" : "no");
    std::printf("the closed loop completed %lld requests and the open loop %lld, "
                "so the closed\nloop sampled %.1f times as much and still missed "
                "the stall\n",
                one.completed, open.completed,
                static_cast<double>(one.completed) /
                    static_cast<double>(open.completed));
    std::printf("requests the closed loop saw at 100 ticks or more: %lld of %lld\n",
                one.stalled_longer_than_hundred, one.completed);
    std::printf("requests the open loop saw at 100 ticks or more: %lld of %lld\n",
                open.stalled_longer_than_hundred, open.completed);
}
