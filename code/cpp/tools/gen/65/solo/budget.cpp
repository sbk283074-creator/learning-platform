// A budget is a duration, and a duration cannot be printed in a fence without
// making the fence wrong on the next machine. So the budget is used the only way
// it can be used: as a threshold, answered with a verdict.
#include <chrono>
#include <cstddef>
#include <cstdio>
#include <vector>

namespace {
constexpr std::size_t REFERENCE = 1000000;
constexpr int GRID = 1024;

long long g_visits = 0;
long long g_edges = 0;

long long reference_work(const std::vector<int>& v) {
    long long total = 0;
    for (int value : v) total += value;
    return total;
}

// One breadth-first sweep of a grid, counted in cells and in edges examined.
int grid_work(const std::vector<int>& blocked, std::vector<int>& distance) {
    const int cells = GRID * GRID;
    std::vector<int> queue;
    queue.reserve(static_cast<std::size_t>(cells));
    distance.assign(static_cast<std::size_t>(cells), -1);
    distance[0] = 0;
    queue.push_back(0);
    std::size_t head = 0;
    while (head < queue.size()) {
        const int at = queue[head++];
        ++g_visits;
        const int r = at / GRID, c = at % GRID;
        const int steps[4][2] = {{-1, 0}, {1, 0}, {0, -1}, {0, 1}};
        for (const auto& step : steps) {
            const int nr = r + step[0], nc = c + step[1];
            if (nr < 0 || nr >= GRID || nc < 0 || nc >= GRID) continue;
            const int next = nr * GRID + nc;
            ++g_edges;
            if (blocked[static_cast<std::size_t>(next)]) continue;
            if (distance[static_cast<std::size_t>(next)] != -1) continue;
            distance[static_cast<std::size_t>(next)] =
                distance[static_cast<std::size_t>(at)] + 1;
            queue.push_back(next);
        }
    }
    return distance[static_cast<std::size_t>(cells - 1)];
}

double best_millis(int reps, void (*job)(long long&), long long& sink) {
    using clock = std::chrono::steady_clock;
    double best = 1e18;
    for (int r = 0; r < reps; ++r) {
        const auto t0 = clock::now();
        job(sink);
        const auto t1 = clock::now();
        const double ms = std::chrono::duration<double, std::milli>(t1 - t0).count();
        if (ms < best) best = ms;
    }
    return best;
}

std::vector<int> g_values;
std::vector<int> g_blocked;
std::vector<int> g_distance;

void run_reference(long long& sink) { sink = reference_work(g_values); }
void run_target(long long& sink) { sink = grid_work(g_blocked, g_distance); }
}  // namespace

int main() {
    g_values.resize(REFERENCE);
    unsigned long long state = 0x2545F4914F6CDD1DULL;
    for (std::size_t i = 0; i < REFERENCE; ++i) {
        state ^= state << 13;
        state ^= state >> 7;
        state ^= state << 17;
        g_values[i] = static_cast<int>((state >> 33) % 1000);
    }
    g_blocked.assign(GRID * GRID, 0);
    // Five per cent blocked, and never the two corners. A denser field would wall
    // the start off and the sweep would visit a handful of cells, which would make
    // the budget comparison meaningless rather than easy.
    state = 0x9E3779B97F4A7C15ULL;
    for (std::size_t i = 0; i < g_blocked.size(); ++i) {
        state ^= state << 13;
        state ^= state >> 7;
        state ^= state << 17;
        g_blocked[i] = static_cast<int>(state % 100) < 5 ? 1 : 0;
    }
    g_blocked[0] = 0;
    g_blocked[static_cast<std::size_t>(GRID * GRID - 1)] = 0;

    long long sink = 0;
    const double reference_ms = best_millis(7, run_reference, sink);
    const double target_ms = best_millis(7, run_target, sink);

    // One more sweep, counted on its own, so the counts below describe a single
    // pass and not the seven the timing loop made.
    g_visits = 0;
    g_edges = 0;
    sink = grid_work(g_blocked, g_distance);
    if (sink < 0) std::printf("the far corner is unreachable\n");

    std::printf("reference: %zu additions\n", REFERENCE);
    std::printf("target: a breadth-first sweep of a %d by %d grid\n", GRID, GRID);
    std::printf("%20s %12lld\n", "cells visited", g_visits);
    std::printf("%20s %12lld\n", "edges examined", g_edges);
    std::printf("%20s %12.1f\n", "edges per cell",
                static_cast<double>(g_edges) / static_cast<double>(g_visits));

    // A 60 Hz frame is 16.67 ms. That number is fixed by the display, not by the
    // machine, so it can be stated; what the machine does inside it cannot.
    const double frame_ms = 1000.0 / 60.0;
    const double frames = target_ms / frame_ms;
    for (const double threshold : {1.0, 20.0}) {
        std::printf("the sweep fits in %.0f frame(s) of 60 Hz: %s\n", threshold,
                    frames <= threshold ? "yes" : "no");
    }
    std::printf("the reference is what the frame is measured against, so it is "
                "timed and never printed: %s\n",
                reference_ms > 0.0 ? "yes" : "no");
}
