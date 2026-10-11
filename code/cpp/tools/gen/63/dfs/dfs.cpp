// Depth-first search, written two ways, on the input that separates them.
//
// A path graph 0-1-2-...-N-1 is the worst case for the recursive formulation: the
// recursion goes N deep. The iterative formulation holds the same search in an
// explicit stack, and on this graph that stack never holds more than two entries.
#include <cstdio>
#include <utility>
#include <vector>

namespace {
long long g_examined = 0;
int g_max_depth = 0;
std::size_t g_max_stack = 0;
}  // namespace

// Compressed adjacency: `head[u]` is where vertex u's neighbours start in `to`.
struct Graph {
    std::vector<int> head;
    std::vector<int> to;
};

Graph build(int v, const std::vector<std::pair<int, int>>& edges) {
    Graph g;
    g.head.assign(static_cast<std::size_t>(v) + 1, 0);
    for (const auto& e : edges) {
        ++g.head[static_cast<std::size_t>(e.first) + 1];
        ++g.head[static_cast<std::size_t>(e.second) + 1];
    }
    for (int i = 0; i < v; ++i)
        g.head[static_cast<std::size_t>(i) + 1] += g.head[static_cast<std::size_t>(i)];

    g.to.assign(g.head.back(), 0);
    std::vector<int> fill(g.head.begin(), g.head.end() - 1);
    for (const auto& e : edges) {
        g.to[static_cast<std::size_t>(fill[static_cast<std::size_t>(e.first)]++)] =
            e.second;
        g.to[static_cast<std::size_t>(fill[static_cast<std::size_t>(e.second)]++)] =
            e.first;
    }
    return g;
}

void dfs_recursive(const Graph& g, int u, std::vector<char>& seen, int depth,
                   long long& visited) {
    if (depth > g_max_depth) g_max_depth = depth;
    seen[static_cast<std::size_t>(u)] = 1;
    ++visited;
    for (int i = g.head[static_cast<std::size_t>(u)];
         i < g.head[static_cast<std::size_t>(u) + 1]; ++i) {
        ++g_examined;
        const int v = g.to[static_cast<std::size_t>(i)];
        if (!seen[static_cast<std::size_t>(v)])
            dfs_recursive(g, v, seen, depth + 1, visited);
    }
}

int main() {
    const int N = 50000;

    std::vector<std::pair<int, int>> edges;
    edges.reserve(static_cast<std::size_t>(N));
    for (int i = 0; i + 1 < N; ++i) edges.emplace_back(i, i + 1);
    const Graph g = build(N, edges);

    std::vector<char> seen(static_cast<std::size_t>(N), 0);
    long long visited = 0;
    g_examined = 0;
    g_max_depth = 0;
    dfs_recursive(g, 0, seen, 0, visited);
    const long long recursive_examined = g_examined;
    const int recursive_depth = g_max_depth;

    // The same search with its state on the heap instead of the call stack.
    std::vector<char> seen2(static_cast<std::size_t>(N), 0);
    std::vector<int> stack;
    stack.push_back(0);
    seen2[0] = 1;
    long long visited2 = 0;
    g_examined = 0;
    g_max_stack = 0;
    while (!stack.empty()) {
        if (stack.size() > g_max_stack) g_max_stack = stack.size();
        const int u = stack.back();
        stack.pop_back();
        ++visited2;
        for (int i = g.head[static_cast<std::size_t>(u)];
             i < g.head[static_cast<std::size_t>(u) + 1]; ++i) {
            ++g_examined;
            const int v = g.to[static_cast<std::size_t>(i)];
            if (!seen2[static_cast<std::size_t>(v)]) {
                seen2[static_cast<std::size_t>(v)] = 1;
                stack.push_back(v);
            }
        }
    }
    const long long iterative_examined = g_examined;

    std::printf("a path graph on N = %d vertices\n\n", N);
    std::printf("%-34s %14s %14s\n", "formulation", "recursive", "iterative");
    std::printf("%-34s %14lld %14lld\n", "vertices visited", visited, visited2);
    std::printf("%-34s %14lld %14lld\n", "adjacency entries examined",
                recursive_examined, iterative_examined);
    std::printf("%-34s %14d %14zu\n", "deepest state held", recursive_depth,
                g_max_stack);

    long long reached = 0;
    for (int i = 0; i < N; ++i)
        if (seen[static_cast<std::size_t>(i)] && seen2[static_cast<std::size_t>(i)])
            ++reached;
    std::printf("\nvertices reached by both: %lld of %d\n", reached, N);
}
