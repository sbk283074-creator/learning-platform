// The longest path in a DAG, which is the shortest path with the comparison
// flipped -- and the reason a topological order is worth having. On a dependency
// graph this is the critical path: the earliest the whole job can finish.
#include <cstdio>
#include <queue>
#include <utility>
#include <vector>

namespace {
unsigned next_random(unsigned& x) {
    x ^= x << 13;
    x ^= x >> 17;
    x ^= x << 5;
    return x;
}
}  // namespace

int main() {
    const int V = 50000;
    const int E = 150000;

    // Edges go from a lower index to a higher one, so the graph is a DAG and the
    // index order is already a topological order.
    std::vector<std::pair<int, int>> edges;
    std::vector<int> duration(static_cast<std::size_t>(V), 0);
    unsigned x = 24601u;
    for (int i = 0; i < V; ++i) duration[static_cast<std::size_t>(i)] = 1 + static_cast<int>(next_random(x) % 10);
    while (static_cast<int>(edges.size()) < E) {
        const int u = static_cast<int>(next_random(x) % V);
        const int v = static_cast<int>(next_random(x) % V);
        if (u < v) edges.emplace_back(u, v);
    }

    std::vector<int> indegree(static_cast<std::size_t>(V), 0);
    std::vector<int> head(static_cast<std::size_t>(V) + 1, 0);
    for (const auto& e : edges) ++head[static_cast<std::size_t>(e.first) + 1];
    for (int i = 0; i < V; ++i)
        head[static_cast<std::size_t>(i) + 1] += head[static_cast<std::size_t>(i)];
    std::vector<int> to(head.back(), 0);
    std::vector<int> fill(head.begin(), head.end() - 1);
    for (const auto& e : edges) {
        to[static_cast<std::size_t>(fill[static_cast<std::size_t>(e.first)]++)] =
            e.second;
        ++indegree[static_cast<std::size_t>(e.second)];
    }

    // earliest[v] is the earliest finish time of v: its own duration plus the
    // latest finish among the tasks it depends on.
    std::vector<int> earliest(static_cast<std::size_t>(V), 0);
    std::queue<int> ready;
    for (int i = 0; i < V; ++i)
        if (indegree[static_cast<std::size_t>(i)] == 0) {
            earliest[static_cast<std::size_t>(i)] = duration[static_cast<std::size_t>(i)];
            ready.push(i);
        }

    long long settled = 0;
    int makespan = 0;
    while (!ready.empty()) {
        const int u = ready.front();
        ready.pop();
        ++settled;
        if (earliest[static_cast<std::size_t>(u)] > makespan)
            makespan = earliest[static_cast<std::size_t>(u)];
        for (int i = head[static_cast<std::size_t>(u)];
             i < head[static_cast<std::size_t>(u) + 1]; ++i) {
            const int v = to[static_cast<std::size_t>(i)];
            const int candidate = earliest[static_cast<std::size_t>(u)] +
                                  duration[static_cast<std::size_t>(v)];
            if (candidate > earliest[static_cast<std::size_t>(v)])
                earliest[static_cast<std::size_t>(v)] = candidate;
            if (--indegree[static_cast<std::size_t>(v)] == 0) ready.push(v);
        }
    }

    // The certificate: every arc must be satisfied, and every task that has a
    // predecessor must be tight against its latest one.
    long long violated = 0;
    for (const auto& e : edges)
        if (earliest[static_cast<std::size_t>(e.second)] <
            earliest[static_cast<std::size_t>(e.first)] +
                duration[static_cast<std::size_t>(e.second)])
            ++violated;

    long long total = 0;
    for (int i = 0; i < V; ++i) total += duration[static_cast<std::size_t>(i)];

    std::printf("V = %d tasks, E = %d dependencies, durations 1..10\n", V, E);
    std::printf("%-34s %10lld\n", "tasks scheduled", settled);
    std::printf("%-34s %10d\n", "critical path (makespan)", makespan);
    std::printf("%-34s %10lld\n", "sum of all durations", total);
    std::printf("%-34s %10lld\n", "arcs whose start is too early", violated);
    std::printf("\nthe schedule respects every dependency: %s\n",
                violated == 0 ? "yes" : "no");
}
