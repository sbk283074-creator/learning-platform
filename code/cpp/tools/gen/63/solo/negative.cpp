// One negative edge is enough to break Dijkstra, and Bellman-Ford fixes it.
//
// Dijkstra marks a vertex finished when it is popped, on the argument that no
// later path can be shorter. A negative edge is exactly the case where that
// argument fails.
#include <cstdio>
#include <queue>
#include <utility>
#include <vector>

namespace {
constexpr int kInf = 1 << 30;

struct Arc {
    int from;
    int to;
    int cost;
};
}  // namespace

// The textbook version: once a vertex is popped it is done, and never revisited.
std::vector<int> dijkstra(const std::vector<std::vector<std::pair<int, int>>>& adj,
                          int n, int source) {
    std::vector<int> dist(static_cast<std::size_t>(n), kInf);
    std::vector<char> done(static_cast<std::size_t>(n), 0);
    using Item = std::pair<int, int>;
    std::priority_queue<Item, std::vector<Item>, std::greater<Item>> heap;

    dist[static_cast<std::size_t>(source)] = 0;
    heap.push(Item{0, source});
    while (!heap.empty()) {
        const Item top = heap.top();
        heap.pop();
        const int u = top.second;
        if (done[static_cast<std::size_t>(u)]) continue;
        done[static_cast<std::size_t>(u)] = 1;  // finished, and never looked at again
        for (const auto& edge : adj[static_cast<std::size_t>(u)]) {
            const int candidate = top.first + edge.second;
            if (candidate < dist[static_cast<std::size_t>(edge.first)]) {
                dist[static_cast<std::size_t>(edge.first)] = candidate;
                heap.push(Item{candidate, edge.first});
            }
        }
    }
    return dist;
}

std::vector<int> bellman_ford(const std::vector<Arc>& arcs, int n, int source) {
    std::vector<int> dist(static_cast<std::size_t>(n), kInf);
    dist[static_cast<std::size_t>(source)] = 0;
    for (int round = 0; round < n - 1; ++round) {
        bool changed = false;
        for (const Arc& a : arcs) {
            if (dist[static_cast<std::size_t>(a.from)] == kInf) continue;
            const int candidate = dist[static_cast<std::size_t>(a.from)] + a.cost;
            if (candidate < dist[static_cast<std::size_t>(a.to)]) {
                dist[static_cast<std::size_t>(a.to)] = candidate;
                changed = true;
            }
        }
        if (!changed) break;
    }
    return dist;
}

int main() {
    const int n = 4;
    const std::vector<Arc> arcs{{0, 1, 1}, {0, 2, 2}, {2, 1, -2}, {1, 3, 1}};

    std::vector<std::vector<std::pair<int, int>>> adj(static_cast<std::size_t>(n));
    for (const Arc& a : arcs)
        adj[static_cast<std::size_t>(a.from)].push_back({a.to, a.cost});

    const std::vector<int> fast = dijkstra(adj, n, 0);
    const std::vector<int> safe = bellman_ford(arcs, n, 0);

    std::printf("four vertices, four arcs\n");
    for (const Arc& a : arcs)
        std::printf("  %d -> %d costs %d\n", a.from, a.to, a.cost);
    std::printf("\n%-24s %10s %10s %10s\n", "distance from 0 to", "1", "2", "3");
    std::printf("%-24s %10d %10d %10d\n", "Dijkstra", fast[1], fast[2], fast[3]);
    std::printf("%-24s %10d %10d %10d\n", "Bellman-Ford", safe[1], safe[2],
                safe[3]);
    std::printf("\n%-34s %10d\n", "Dijkstra is wrong about vertex 3 by",
                fast[3] - safe[3]);

    // Where the disagreement is: Dijkstra settles vertex 1 at distance 1 before
    // it has seen the arc 2 -> 1, and never looks at vertex 1 again.
    std::printf("the path Dijkstra missed: 0 -> 2 -> 1 -> 3 = %d + %d + %d = %d\n",
                arcs[1].cost, arcs[2].cost, arcs[3].cost,
                arcs[1].cost + arcs[2].cost + arcs[3].cost);
}
