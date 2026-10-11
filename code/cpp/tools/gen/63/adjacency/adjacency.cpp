// Two ways to store the same graph, and the two questions that separate them.
//
// Every cell the program looks at is counted, so the comparison is exact: an
// adjacency matrix answers "is there an edge" by reading one cell, and answers
// "who are your neighbours" by reading the whole row. A list does the opposite.
#include <cstdio>
#include <vector>

namespace {
long long g_reads = 0;

unsigned next_random(unsigned& x) {
    x ^= x << 13;
    x ^= x >> 17;
    x ^= x << 5;
    return x;
}
}  // namespace

constexpr int kV = 1000;   // vertices
constexpr int kE = 5000;   // edges, so the graph is sparse

struct Edge {
    int u;
    int v;
};

// An adjacency matrix: one byte per ordered pair.
struct Matrix {
    std::vector<char> cell;
    explicit Matrix(int v) : cell(static_cast<std::size_t>(v) * v, 0) {}
    void add(int u, int v) {
        cell[static_cast<std::size_t>(u) * kV + v] = 1;
        cell[static_cast<std::size_t>(v) * kV + u] = 1;
    }
    bool has(int u, int v) const {
        ++g_reads;
        return cell[static_cast<std::size_t>(u) * kV + v] != 0;
    }
    int neighbours_of(int u) const {
        int n = 0;
        for (int v = 0; v < kV; ++v) {
            ++g_reads;
            if (cell[static_cast<std::size_t>(u) * kV + v]) ++n;
        }
        return n;
    }
    std::size_t bytes() const { return cell.size(); }
};

// An adjacency list: one entry per directed edge.
struct List {
    std::vector<std::vector<int>> adj;
    explicit List(int v) : adj(static_cast<std::size_t>(v)) {}
    void add(int u, int v) {
        adj[static_cast<std::size_t>(u)].push_back(v);
        adj[static_cast<std::size_t>(v)].push_back(u);
    }
    bool has(int u, int v) const {
        for (int w : adj[static_cast<std::size_t>(u)]) {
            ++g_reads;
            if (w == v) return true;
        }
        return false;
    }
    int neighbours_of(int u) const {
        for (std::size_t i = 0; i < adj[static_cast<std::size_t>(u)].size(); ++i)
            ++g_reads;
        return static_cast<int>(adj[static_cast<std::size_t>(u)].size());
    }
    std::size_t bytes() const {
        std::size_t total = 0;
        for (const auto& row : adj) total += row.size() * sizeof(int);
        return total;
    }
};

int main() {
    // Distinct edges only. Without this the two structures would not hold the
    // same graph: a matrix stores a set of pairs, and a list that is handed a
    // repeated edge stores it twice.
    std::vector<char> used(static_cast<std::size_t>(kV) * kV, 0);
    std::vector<Edge> edges;
    unsigned x = 20241011u;
    while (static_cast<int>(edges.size()) < kE) {
        const int u = static_cast<int>(next_random(x) % kV);
        const int v = static_cast<int>(next_random(x) % kV);
        if (u == v) continue;
        const std::size_t key = static_cast<std::size_t>(u) * kV + v;
        const std::size_t mirror = static_cast<std::size_t>(v) * kV + u;
        if (used[key]) continue;
        used[key] = used[mirror] = 1;
        edges.push_back(Edge{u, v});
    }

    Matrix m(kV);
    List l(kV);
    for (const Edge& e : edges) {
        m.add(e.u, e.v);
        l.add(e.u, e.v);
    }

    std::printf("V = %d, E = %d, directed entries = %d\n", kV, kE, 2 * kE);
    std::printf("storage: matrix %zu bytes, list %zu bytes\n", m.bytes(), l.bytes());

    // Question 1: list every neighbour of every vertex.
    g_reads = 0;
    long long total_degree = 0;
    for (int u = 0; u < kV; ++u) total_degree += m.neighbours_of(u);
    const long long matrix_walk = g_reads;

    g_reads = 0;
    long long total_degree2 = 0;
    for (int u = 0; u < kV; ++u) total_degree2 += l.neighbours_of(u);
    const long long list_walk = g_reads;

    std::printf("\n%-34s %14s\n", "question", "cell reads");
    std::printf("%-34s %14lld\n", "matrix: neighbours of every vertex",
                matrix_walk);
    std::printf("%-34s %14lld\n", "list: neighbours of every vertex", list_walk);

    // Question 2: ask whether a thousand random pairs are joined.
    g_reads = 0;
    int hits_m = 0;
    unsigned y = 777u;
    for (int i = 0; i < 1000; ++i) {
        const int u = static_cast<int>(next_random(y) % kV);
        const int v = static_cast<int>(next_random(y) % kV);
        if (m.has(u, v)) ++hits_m;
    }
    const long long matrix_query = g_reads;

    g_reads = 0;
    int hits_l = 0;
    y = 777u;
    for (int i = 0; i < 1000; ++i) {
        const int u = static_cast<int>(next_random(y) % kV);
        const int v = static_cast<int>(next_random(y) % kV);
        if (l.has(u, v)) ++hits_l;
    }
    const long long list_query = g_reads;

    std::printf("\n%-34s %14lld\n", "matrix: 1000 edge queries", matrix_query);
    std::printf("%-34s %14lld\n", "list: 1000 edge queries", list_query);

    std::printf("\nthe two structures agree: %s\n",
                (total_degree == total_degree2 && hits_m == hits_l) ? "yes" : "no");
    std::printf("neighbour entries visited: %lld\n", total_degree);
}
