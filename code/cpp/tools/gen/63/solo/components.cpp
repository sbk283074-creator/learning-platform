// How many separate pieces is this graph in? One traversal answers it, and the
// answer is checked against the number of components that were planted.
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

// Returns the number of components and the size of the largest.
std::pair<long long, long long> count_components(
    const std::vector<std::vector<int>>& adj) {
    const int n = static_cast<int>(adj.size());
    std::vector<char> seen(static_cast<std::size_t>(n), 0);
    long long components = 0;
    long long largest = 0;
    std::queue<int> q;

    for (int start = 0; start < n; ++start) {
        if (seen[static_cast<std::size_t>(start)]) continue;
        ++components;
        long long size = 0;
        seen[static_cast<std::size_t>(start)] = 1;
        q.push(start);
        while (!q.empty()) {
            const int u = q.front();
            q.pop();
            ++size;
            for (int v : adj[static_cast<std::size_t>(u)])
                if (!seen[static_cast<std::size_t>(v)]) {
                    seen[static_cast<std::size_t>(v)] = 1;
                    q.push(v);
                }
        }
        if (size > largest) largest = size;
    }
    return {components, largest};
}
}  // namespace

int main() {
    // Plant 5 components of 1000 vertices each, joined up inside.
    const int groups = 5;
    const int per_group = 1000;
    const int n = groups * per_group;

    std::vector<std::vector<int>> adj(static_cast<std::size_t>(n));
    unsigned x = 8675309u;
    for (int g = 0; g < groups; ++g) {
        const int base = g * per_group;
        // A spanning path makes the group connected, whatever else happens.
        for (int i = 0; i + 1 < per_group; ++i) {
            const int u = base + i;
            const int v = base + i + 1;
            adj[static_cast<std::size_t>(u)].push_back(v);
            adj[static_cast<std::size_t>(v)].push_back(u);
        }
        // Plus some extra edges inside the same group.
        for (int i = 0; i < per_group; ++i) {
            const int u = base + static_cast<int>(next_random(x) % per_group);
            const int v = base + static_cast<int>(next_random(x) % per_group);
            if (u == v) continue;
            adj[static_cast<std::size_t>(u)].push_back(v);
            adj[static_cast<std::size_t>(v)].push_back(u);
        }
    }

    const auto [components, largest] = count_components(adj);

    std::printf("V = %d, planted components = %d of %d vertices each\n", n, groups,
                per_group);
    std::printf("%-34s %10lld\n", "components found", components);
    std::printf("%-34s %10lld\n", "largest component", largest);
    std::printf("\nthe count matches what was planted: %s\n",
                components == groups ? "yes" : "no");
}
