// Topological order by Kahn's algorithm, and the cycle it detects for free.
//
// The algorithm emits a vertex only when its in-degree reaches zero, so if it
// emits fewer than V vertices the ones it left behind are exactly the ones a cycle
// can reach. That is not a special case bolted on -- it is what the counter means.
#include <cstdio>
#include <queue>
#include <vector>

namespace {
unsigned next_random(unsigned& x) {
    x ^= x << 13;
    x ^= x >> 17;
    x ^= x << 5;
    return x;
}

struct Result {
    long long emitted;
    long long max_indegree;
    bool ordered;  // every edge runs forwards in the emitted order
};
}  // namespace

// Edges run from a lower index to a higher one, so the graph is acyclic by
// construction -- until `extra` adds an edge that points backwards.
Result run(int V, const std::vector<std::pair<int, int>>& edges,
           const std::vector<std::pair<int, int>>& extra) {
    std::vector<int> indegree(static_cast<std::size_t>(V), 0);
    std::vector<int> head(static_cast<std::size_t>(V) + 1, 0);
    for (const auto& e : edges) ++head[static_cast<std::size_t>(e.first) + 1];
    for (const auto& e : extra) ++head[static_cast<std::size_t>(e.first) + 1];
    for (int i = 0; i < V; ++i)
        head[static_cast<std::size_t>(i) + 1] += head[static_cast<std::size_t>(i)];

    std::vector<int> to(head.back(), 0);
    std::vector<int> fill(head.begin(), head.end() - 1);
    for (const auto& e : edges) {
        to[static_cast<std::size_t>(fill[static_cast<std::size_t>(e.first)]++)] =
            e.second;
        ++indegree[static_cast<std::size_t>(e.second)];
    }
    for (const auto& e : extra) {
        to[static_cast<std::size_t>(fill[static_cast<std::size_t>(e.first)]++)] =
            e.second;
        ++indegree[static_cast<std::size_t>(e.second)];
    }

    long long max_indegree = 0;
    std::queue<int> ready;
    for (int i = 0; i < V; ++i) {
        if (indegree[static_cast<std::size_t>(i)] > max_indegree)
            max_indegree = indegree[static_cast<std::size_t>(i)];
        if (indegree[static_cast<std::size_t>(i)] == 0) ready.push(i);
    }

    std::vector<int> position(static_cast<std::size_t>(V), -1);
    long long emitted = 0;
    while (!ready.empty()) {
        const int u = ready.front();
        ready.pop();
        position[static_cast<std::size_t>(u)] = static_cast<int>(emitted);
        ++emitted;
        for (int i = head[static_cast<std::size_t>(u)];
             i < head[static_cast<std::size_t>(u) + 1]; ++i) {
            const int v = to[static_cast<std::size_t>(i)];
            if (--indegree[static_cast<std::size_t>(v)] == 0) ready.push(v);
        }
    }

    // The certificate: in a real topological order, every edge runs forwards.
    bool ordered = true;
    for (const auto& e : edges)
        if (position[static_cast<std::size_t>(e.first)] >=
            position[static_cast<std::size_t>(e.second)])
            ordered = false;
    for (const auto& e : extra)
        if (position[static_cast<std::size_t>(e.first)] >=
            position[static_cast<std::size_t>(e.second)])
            ordered = false;

    return Result{emitted, max_indegree, ordered};
}

int main() {
    const int V = 100000;
    const int E = 300000;

    std::vector<std::pair<int, int>> edges;
    edges.reserve(static_cast<std::size_t>(E));
    unsigned x = 31415u;
    while (static_cast<int>(edges.size()) < E) {
        const int u = static_cast<int>(next_random(x) % V);
        const int v = static_cast<int>(next_random(x) % V);
        if (u < v) edges.emplace_back(u, v);  // forward only: acyclic
    }

    const Result dag = run(V, edges, {});
    std::printf("V = %d, E = %d, every edge from a lower index to a higher one\n",
                V, E);
    std::printf("%-44s %10lld\n", "vertices emitted", dag.emitted);
    std::printf("%-44s %10lld\n", "largest in-degree", dag.max_indegree);
    std::printf("%-44s %10s\n", "every edge runs forwards in the order",
                dag.ordered ? "yes" : "no");

    // One edge that points backwards. Reversing an edge that already exists closes
    // a two-cycle for certain, which a back edge between arbitrary vertices would
    // not: a cycle needs a path there *and* the edge back.
    const std::pair<int, int> first = edges.front();
    std::vector<std::pair<int, int>> back{{first.second, first.first}};
    const Result cyclic = run(V, edges, back);
    std::printf("\nwith the edge %d -> %d added, closing the cycle %d -> %d -> %d\n",
                back[0].first, back[0].second, first.first, first.second,
                first.first);
    std::printf("%-44s %10lld\n", "vertices emitted", cyclic.emitted);
    std::printf("%-44s %10lld\n", "left out of the order", V - cyclic.emitted);
    std::printf("%-44s %10s\n", "every edge runs forwards in the order",
                cyclic.ordered ? "yes" : "no");
}
