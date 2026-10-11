// Breadth-first search, and a certificate that its distances are optimal.
//
// BFS is O(V + E) because every adjacency entry is examined exactly once. The
// interesting part is the last two checks: they verify, in O(E), that no shorter
// path exists -- which is a proof rather than a spot check.
#include <cstdio>
#include <queue>
#include <vector>

namespace {
long long g_examined = 0;
constexpr int kInf = 1 << 30;

unsigned next_random(unsigned& x) {
    x ^= x << 13;
    x ^= x >> 17;
    x ^= x << 5;
    return x;
}
}  // namespace

int main() {
    const int V = 100000;
    const int E = 300000;

    std::vector<int> head(static_cast<std::size_t>(V) + 1, 0);
    std::vector<int> to;
    to.reserve(static_cast<std::size_t>(2 * E));

    // Build the edge list first, then the adjacency in compressed form.
    std::vector<int> eu, ev;
    eu.reserve(static_cast<std::size_t>(E));
    ev.reserve(static_cast<std::size_t>(E));
    unsigned x = 424242u;
    while (static_cast<int>(eu.size()) < E) {
        const int u = static_cast<int>(next_random(x) % V);
        const int v = static_cast<int>(next_random(x) % V);
        if (u != v) {
            eu.push_back(u);
            ev.push_back(v);
        }
    }

    std::vector<int> degree(static_cast<std::size_t>(V), 0);
    for (int i = 0; i < E; ++i) {
        ++degree[static_cast<std::size_t>(eu[i])];
        ++degree[static_cast<std::size_t>(ev[i])];
    }
    for (int i = 0; i < V; ++i)
        head[static_cast<std::size_t>(i) + 1] =
            head[static_cast<std::size_t>(i)] + degree[static_cast<std::size_t>(i)];
    std::vector<int> fill(head.begin(), head.end() - 1);
    for (int i = 0; i < E; ++i) {
        const int u = eu[static_cast<std::size_t>(i)];
        const int v = ev[static_cast<std::size_t>(i)];
        to[static_cast<std::size_t>(fill[static_cast<std::size_t>(u)]++)] = v;
        to[static_cast<std::size_t>(fill[static_cast<std::size_t>(v)]++)] = u;
    }

    // The search.
    std::vector<int> dist(static_cast<std::size_t>(V), kInf);
    std::vector<int> parent(static_cast<std::size_t>(V), -1);
    std::queue<int> q;

    const int source = 0;
    dist[static_cast<std::size_t>(source)] = 0;
    q.push(source);
    long long pushes = 0;

    while (!q.empty()) {
        const int u = q.front();
        q.pop();
        ++pushes;
        for (int i = head[static_cast<std::size_t>(u)];
             i < head[static_cast<std::size_t>(u) + 1]; ++i) {
            ++g_examined;
            const int v = to[static_cast<std::size_t>(i)];
            if (dist[static_cast<std::size_t>(v)] == kInf) {
                dist[static_cast<std::size_t>(v)] =
                    dist[static_cast<std::size_t>(u)] + 1;
                parent[static_cast<std::size_t>(v)] = u;
                q.push(v);
            }
        }
    }

    long long reachable = 0;
    int eccentricity = 0;
    for (int i = 0; i < V; ++i)
        if (dist[static_cast<std::size_t>(i)] != kInf) {
            ++reachable;
            if (dist[static_cast<std::size_t>(i)] > eccentricity)
                eccentricity = dist[static_cast<std::size_t>(i)];
        }

    // Certificate 1: no edge spans a gap larger than one level.
    int gaps = 0;
    for (int i = 0; i < E; ++i) {
        const int a = dist[static_cast<std::size_t>(eu[static_cast<std::size_t>(i)])];
        const int b = dist[static_cast<std::size_t>(ev[static_cast<std::size_t>(i)])];
        if (a != kInf && b != kInf && (a - b > 1 || b - a > 1)) ++gaps;
    }

    // Certificate 2: every reachable vertex at level > 0 has a neighbour at the
    // level below it, so no distance can be reduced.
    int unsupported = 0;
    for (int v = 0; v < V; ++v) {
        const int d = dist[static_cast<std::size_t>(v)];
        if (d <= 0 || d == kInf) continue;
        bool found = false;
        for (int i = head[static_cast<std::size_t>(v)];
             i < head[static_cast<std::size_t>(v) + 1] && !found; ++i)
            if (dist[static_cast<std::size_t>(to[static_cast<std::size_t>(i)])] == d - 1)
                found = true;
        if (!found) ++unsupported;
    }

    std::printf("V = %d, E = %d, undirected entries = %d\n", V, E, 2 * E);
    std::printf("reachable from vertex 0: %lld\n", reachable);
    std::printf("queue pushes (one per vertex reached): %lld\n", pushes);
    std::printf("adjacency entries examined: %lld\n", g_examined);
    std::printf("eccentricity of the source: %d\n", eccentricity);
    std::printf("\nedges spanning more than one level: %d\n", gaps);
    std::printf("vertices with no predecessor at the level below: %d\n",
                unsupported);
}
