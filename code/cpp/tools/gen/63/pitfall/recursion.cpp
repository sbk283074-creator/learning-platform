// A recursive depth-first search over a path graph of a million vertices.
//
// The recursion depth is the length of the path. Each frame has to live somewhere,
// and that somewhere is the call stack, which is a fixed size.
#include <cstdio>
#include <vector>

namespace {
long long g_visited = 0;
}  // namespace

std::vector<std::vector<int>> path_graph(int n) {
    std::vector<std::vector<int>> adj(static_cast<std::size_t>(n));
    for (int i = 0; i + 1 < n; ++i) {
        adj[static_cast<std::size_t>(i)].push_back(i + 1);
        adj[static_cast<std::size_t>(i) + 1].push_back(i);
    }
    return adj;
}

void dfs(const std::vector<std::vector<int>>& adj, int u, std::vector<char>& seen) {
    seen[static_cast<std::size_t>(u)] = 1;
    ++g_visited;
    for (int v : adj[static_cast<std::size_t>(u)])
        if (!seen[static_cast<std::size_t>(v)]) dfs(adj, v, seen);
}

int main() {
    const int n = 1000000;
    const std::vector<std::vector<int>> adj = path_graph(n);
    std::vector<char> seen(static_cast<std::size_t>(n), 0);

    std::printf("recursive depth-first search over %d vertices\n", n);
    std::fflush(stdout);
    dfs(adj, 0, seen);
    std::printf("visited %lld\n", g_visited);
}
