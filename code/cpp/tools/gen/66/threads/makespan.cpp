// Four ways to hand a thousand tasks to four workers, compared by counts.
//
// The tasks here are not uniform: a hundred consecutive ones cost twenty times
// what the others cost. That is the ordinary shape of real work -- a batch of
// expensive records inside a long run of cheap ones -- and it is what decides
// whether a scheduling strategy is balanced.
//
// Makespan is in ticks this program chose, so it is a count. So is idle time:
// the total worker-ticks minus the total work.
#include <algorithm>
#include <cstddef>
#include <cstdio>
#include <deque>
#include <vector>

namespace {
constexpr std::size_t TASKS = 1000;
constexpr std::size_t WORKERS = 4;
constexpr std::size_t HEAVY_FROM = 400;
constexpr std::size_t HEAVY_TO = 500;
constexpr long long HEAVY_COST = 20;
constexpr long long LIGHT_COST = 1;

long long cost(std::size_t i) {
    return (i >= HEAVY_FROM && i < HEAVY_TO) ? HEAVY_COST : LIGHT_COST;
}

struct Result {
    const char* name;
    long long makespan;
    long long busiest;
    long long quietest;
};

long long total_work() {
    long long sum = 0;
    for (std::size_t i = 0; i < TASKS; ++i) sum += cost(i);
    return sum;
}

Result summarise(const char* name, const std::vector<long long>& load) {
    Result r{name, 0, 0, load[0]};
    for (long long l : load) {
        if (l > r.makespan) r.makespan = l;
        if (l > r.busiest) r.busiest = l;
        if (l < r.quietest) r.quietest = l;
    }
    return r;
}

// Worker w takes every WORKERS-th task: the cost pattern is spread evenly.
Result round_robin() {
    std::vector<long long> load(WORKERS, 0);
    for (std::size_t i = 0; i < TASKS; ++i) load[i % WORKERS] += cost(i);
    return summarise("round-robin", load);
}

// Worker w takes a contiguous quarter: whatever is in that quarter, it gets.
Result contiguous() {
    std::vector<long long> load(WORKERS, 0);
    const std::size_t chunk = TASKS / WORKERS;
    for (std::size_t i = 0; i < TASKS; ++i) load[i / chunk] += cost(i);
    return summarise("contiguous", load);
}

// A shared queue: each task goes to whichever worker is free soonest. This is
// the exact optimum for a greedy list scheduler, and it needs no clock.
Result shared_queue() {
    std::vector<long long> finish(WORKERS, 0);
    for (std::size_t i = 0; i < TASKS; ++i) {
        std::size_t best = 0;
        for (std::size_t w = 1; w < WORKERS; ++w) {
            if (finish[w] < finish[best]) best = w;
        }
        finish[best] += cost(i);
    }
    return summarise("shared queue", finish);
}

// Per-worker queues that start contiguous, with an idle worker stealing half of
// the longest remaining queue. Simulated tick by tick, because the whole point
// is that the stealing happens later.
Result work_stealing() {
    std::vector<std::deque<long long>> queue(WORKERS);
    const std::size_t chunk = TASKS / WORKERS;
    for (std::size_t i = 0; i < TASKS; ++i) queue[i / chunk].push_back(cost(i));

    std::vector<long long> busy_left(WORKERS, 0);
    std::vector<long long> load(WORKERS, 0);

    for (;;) {
        bool any = false;
        for (std::size_t w = 0; w < WORKERS; ++w) {
            if (busy_left[w] > 0 || !queue[w].empty()) any = true;
        }
        if (!any) break;

        for (std::size_t w = 0; w < WORKERS; ++w) {
            if (busy_left[w] == 0 && !queue[w].empty()) {
                busy_left[w] = queue[w].front();
                queue[w].pop_front();
            }
            if (busy_left[w] > 0) {
                --busy_left[w];
                ++load[w];
            }
        }

        for (std::size_t w = 0; w < WORKERS; ++w) {
            if (busy_left[w] > 0 || !queue[w].empty()) continue;
            std::size_t richest = 0;
            for (std::size_t v = 1; v < WORKERS; ++v) {
                if (queue[v].size() > queue[richest].size()) richest = v;
            }
            const std::size_t steal = queue[richest].size() / 2;
            for (std::size_t k = 0; k < steal; ++k) {
                queue[w].push_back(queue[richest].back());
                queue[richest].pop_back();
            }
        }
    }
    return summarise("work stealing", load);
}
}  // namespace

int main() {
    const long long work = total_work();
    const Result results[] = {round_robin(), contiguous(), shared_queue(),
                              work_stealing()};

    std::printf("%zu tasks on %zu workers; tasks %zu to %zu cost %lld, the rest "
                "%lld\n\n", TASKS, WORKERS, HEAVY_FROM, HEAVY_TO - 1, HEAVY_COST,
                LIGHT_COST);
    std::printf("%14s %10s %10s %10s %10s\n", "strategy", "makespan", "idle",
                "busiest", "quietest");
    for (const Result& r : results) {
        const long long idle = r.makespan * static_cast<long long>(WORKERS) - work;
        std::printf("%14s %10lld %10lld %10lld %10lld\n", r.name, r.makespan, idle,
                    r.busiest, r.quietest);
    }

    const Result rr = results[0];
    const Result ct = results[1];
    const Result st = results[3];
    std::printf("\nidle is makespan times workers minus the %lld ticks of real "
                "work\n", work);
    std::printf("round-robin left every worker with exactly the same load: %s\n",
                rr.quietest == rr.busiest ? "yes" : "no");
    std::printf("contiguous gave one worker %.1f times the quietest worker's "
                "load\n", static_cast<double>(ct.busiest) /
                               static_cast<double>(ct.quietest));
    std::printf("contiguous wasted %lld worker-ticks and round-robin wasted %lld\n",
                ct.makespan * static_cast<long long>(WORKERS) - work,
                rr.makespan * static_cast<long long>(WORKERS) - work);
    std::printf("stealing closed most of the gap: %s\n",
                st.makespan < ct.makespan / 2 ? "yes" : "no");
    std::printf("stealing still finished after the shared queue: %s\n",
                st.makespan > results[2].makespan ? "yes" : "no");
}
