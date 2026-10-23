// Dijkstra with a binary heap, checked against the slow version that cannot be
// wrong, and counted while it runs.
//
// The interesting number is not the running time. It is how many entries the heap
// holds that are already out of date: a decrease-key would remove them, and the
// lazy version leaves them in and skips them on the way out.
#include <cstdio>
#include <queue>
#include <utility>
#include <vector>

namespace {
long long g_relaxed = 0;
long long g_pushes = 0;
long long g_stale = 0;
constexpr int kInf = 1 << 30;

unsigned next_random(unsigned& x) {
    x ^= x << 13;
    x ^= x >> 17;
    x ^= x << 5;
    return x;
}

struct Edge {
    int to;
    int weight;
};

std::vector<std::vector<Edge>> make_graph(int v, int e, unsigned seed) {
    std::vector<std::vector<Edge>> g(static_cast<std::size_t>(v));
    unsigned x = seed;
    int added = 0;
    while (added < e) {
        const int u = static_cast<int>(next_random(x) % v);
        const int w = static_cast<int>(next_random(x) % v);
        if (u == w) continue;
        const int weight = 1 + static_cast<int>(next_random(x) % 100);
        g[static_cast<std::size_t>(u)].push_back(Edge{w, weight});
        ++added;
    }
    return g;
}

std::vector<int> dijkstra_heap(const std::vector<std::vector<Edge>>& g, int source) {
    const int v = static_cast<int>(g.size());
    std::vector<int> dist(static_cast<std::size_t>(v), kInf);
    using Item = std::pair<int, int>;  // (distance, vertex)
    std::priority_queue<Item, std::vector<Item>, std::greater<Item>> heap;

    g_relaxed = g_pushes = g_stale = 0;
    dist[static_cast<std::size_t>(source)] = 0;
    heap.push(Item{0, source});
    ++g_pushes;

    while (!heap.empty()) {
        const Item top = heap.top();
        heap.pop();
        const int d = top.first;
        const int u = top.second;
        if (d > dist[static_cast<std::size_t>(u)]) {
            ++g_stale;  // an older, longer path to u -- skip it
            continue;
        }
        for (const Edge& edge : g[static_cast<std::size_t>(u)]) {
            ++g_relaxed;
            const int candidate = d + edge.weight;
            if (candidate < dist[static_cast<std::size_t>(edge.to)]) {
                dist[static_cast<std::size_t>(edge.to)] = candidate;
                heap.push(Item{candidate, edge.to});
                ++g_pushes;
            }
        }
    }
    return dist;
}

// The quadratic version: no heap, just a linear scan for the nearest unsettled
// vertex. Too slow to run at scale, and impossible to get wrong.
std::vector<int> dijkstra_scan(const std::vector<std::vector<Edge>>& g, int source) {
    const int v = static_cast<int>(g.size());
    std::vector<int> dist(static_cast<std::size_t>(v), kInf);
    std::vector<char> done(static_cast<std::size_t>(v), 0);
    dist[static_cast<std::size_t>(source)] = 0;

    for (int step = 0; step < v; ++step) {
        int best = -1;
        for (int i = 0; i < v; ++i)
            if (!done[static_cast<std::size_t>(i)] &&
                dist[static_cast<std::size_t>(i)] != kInf &&
                (best < 0 || dist[static_cast<std::size_t>(i)] <
                                 dist[static_cast<std::size_t>(best)]))
                best = i;
        if (best < 0) break;
        done[static_cast<std::size_t>(best)] = 1;
        for (const Edge& edge : g[static_cast<std::size_t>(best)]) {
            const int candidate = dist[static_cast<std::size_t>(best)] + edge.weight;
            if (candidate < dist[static_cast<std::size_t>(edge.to)])
                dist[static_cast<std::size_t>(edge.to)] = candidate;
        }
    }
    return dist;
}
}  // namespace

int main() {
    // The check: two implementations, one graph small enough for the slow one.
    const int Vc = 2000;
    const auto small = make_graph(Vc, 6000, 9001u);
    const std::vector<int> heap_dist = dijkstra_heap(small, 0);
    const std::vector<int> scan_dist = dijkstra_scan(small, 0);
    int disagreements = 0;
    for (int i = 0; i < Vc; ++i)
        if (heap_dist[static_cast<std::size_t>(i)] !=
            scan_dist[static_cast<std::size_t>(i)])
            ++disagreements;
    std::printf("V = %d, E = 6000: heap and scan disagree on %d distances\n", Vc,
                disagreements);

    // The scale run.
    const int V = 100000;
    const int E = 300000;
    const auto g = make_graph(V, E, 271828u);
    const std::vector<int> dist = dijkstra_heap(g, 0);

    long long reachable = 0;
    long long total = 0;
    int farthest = 0;
    for (int i = 0; i < V; ++i)
        if (dist[static_cast<std::size_t>(i)] != kInf) {
            ++reachable;
            total += dist[static_cast<std::size_t>(i)];
            if (dist[static_cast<std::size_t>(i)] > farthest)
                farthest = dist[static_cast<std::size_t>(i)];
        }

    std::printf("\nV = %d, E = %d, weights 1..100, source 0\n", V, E);
    std::printf("%-38s %12lld\n", "vertices reached", reachable);
    std::printf("%-38s %12lld\n", "edges relaxed", g_relaxed);
    std::printf("%-38s %12lld\n", "heap pushes", g_pushes);
    std::printf("%-38s %12lld\n", "pops skipped as out of date", g_stale);
    std::printf("%-38s %12d\n", "longest shortest-path distance", farthest);
    std::printf("%-38s %12lld\n", "sum of all distances", total);

    // The heap holds one entry per improvement, not one per vertex.
    std::printf("\npushed per vertex reached: %.2f\n",
                static_cast<double>(g_pushes) / static_cast<double>(reachable));
}
