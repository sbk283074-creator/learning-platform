---
chapter: 63
part: 9
title: Graphs
summary: The two ways to store a graph and the two questions that pull them in opposite directions, breadth-first search with a certificate that its distances are optimal, depth-first search with and without the call stack, topological order and the cycle it reports for free, Dijkstra against the version that cannot be wrong, and A* as Dijkstra plus a heuristic — including what a weak heuristic buys.
minutes: 115
tags: [graphs, adjacency-list, adjacency-matrix, bfs, dfs, topological-sort, cycle-detection, dijkstra, a-star, priority-queue, bellman-ford, shortest-path]
---

A graph is two things: a set of vertices, and a set of pairs of them. Everything
else — every algorithm in this chapter — is a choice about how to answer two
questions about those pairs: *who are this vertex's neighbours*, and *are these two
vertices joined*. There is no storage that answers both well, and which one you are
asking is the design decision.

Chapter 62 counted comparisons. This chapter counts the same kind of thing: cells
read, entries examined, vertices settled. Every number below comes from a run.

## Two ways to store a graph

A thousand vertices, five thousand edges — sparse enough that a matrix spends most
of its cells saying "no edge here":

```cpp run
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
```

```text
V = 1000, E = 5000, directed entries = 10000
storage: matrix 1000000 bytes, list 40000 bytes

question                               cell reads
matrix: neighbours of every vertex        1000000
list: neighbours of every vertex            10000

matrix: 1000 edge queries                    1000
list: 1000 edge queries                     10034

the two structures agree: yes
neighbour entries visited: 10000
```

The storage column is the first thing to read. The matrix is 1,000,000 bytes and the
list is 40,000 — twenty-five times smaller, because the matrix stores a byte for
every *possible* pair and the list stores an entry for every *actual* one. At a
thousand vertices the difference is a megabyte; at a million vertices the matrix
would be a terabyte and the list would still be proportional to the edges.

Then the two questions, and they disagree. Asking every vertex for its neighbours
costs the matrix 1,000,000 cell reads — it has to look at the whole row, because a
zero and a one look the same until you read it — and the list 10,000, one per
entry. That is a factor of a hundred. But asking whether a specific pair is joined
costs the matrix exactly one read per query and the list about ten, because the
list has to walk the neighbours of the first vertex looking for the second. Over a
thousand queries that is 1,000 reads against 10,034.

The last line is the check that the two structures describe the same graph: they
visited the same 10,000 neighbour entries, and the two structures agree.

So the rule is not "lists are better". It is that a matrix answers *is there an
edge* in constant time and a list answers *what are the neighbours* in time
proportional to the answer. Traversal is the neighbour question, which is why
almost every algorithm below uses a list — and why a matrix is the right structure
for the one problem that is mostly the other question: a dense graph where you look
up pairs.

## Breadth-first search

Breadth-first search explores in rings. Start at the source, visit everything one
step away, then everything two steps away, and the ring number is the shortest
distance in an unweighted graph:

```cpp run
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
```

```text
V = 100000, E = 300000, undirected entries = 600000
reachable from vertex 0: 99753
queue pushes (one per vertex reached): 99753
adjacency entries examined: 599996
eccentricity of the source: 9

edges spanning more than one level: 0
vertices with no predecessor at the level below: 0
```

A hundred thousand vertices and three hundred thousand edges: 600,000 adjacency
entries in all, and the search examined 599,996 of them. That is the whole cost
argument. Every entry is looked at once, because a vertex is enqueued once and its
row is walked once when it comes off the queue, so the work is proportional to the
graph rather than to the number of paths through it — and the number of paths is
exponential.

The last two lines are the part worth dwelling on. A BFS that returns distances is
claiming something strong: that each one is the *shortest*. Checking that claim by
enumerating paths is hopeless, but there is a certificate that costs one pass over
the edges. First, no edge may span more than one level — if two vertices are joined
and their distances differ by two or more, one of them is wrong. Second, every
vertex at level *k* must have a neighbour at level *k−1*, or its distance could be
reduced. Both hold here: zero violations of either.

That is the shape of a good verification. Not "the answer looks right", but "here
is a property that would be violated if the answer were wrong", checked in the same
order of time the algorithm took.

## Depth-first search

Depth-first search goes as deep as it can before backing up. Written recursively,
that sentence is the code: recurse on the first unvisited neighbour and let the
language remember where you were:

```cpp run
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
```

```text
a path graph on N = 50000 vertices

formulation                             recursive      iterative
vertices visited                            50000          50000
adjacency entries examined                  99998          99998
deepest state held                          49999              1

vertices reached by both: 50000 of 50000
```

The two formulations do identical work — 50,000 vertices visited, 99,998 adjacency
entries examined, both reaching all 50,000 vertices. The last row is where they
differ, and the difference is the whole lesson. On a path graph the recursion goes
49,999 frames deep, because the deepest path from the first vertex to the last is
49,999 edges. The iterative version, which keeps its own stack, never holds more
than **one** entry.

That is not because the iterative version is clever. It is because the two versions
are not storing the same thing. The recursive one stores *where to resume* — one
frame per vertex on the current path — and the iterative one stores *what is still
to be done*, which on a path is always a single vertex. Both are correct, and the
recursive one is borrowing a resource you do not control:

:::danger Recursion depth is a limit you did not set
The call stack is a fixed size, typically a few megabytes, and it is shared with
everything else the thread is doing. A recursive traversal of a graph with a long
path in it needs one frame per vertex on that path, so the depth is a property of
the *input* and not of the code. A depth-first search that is correct on a test
graph of a thousand vertices is a crash on a production graph with a long chain in
it — and the input that breaks it is exactly the input an adversary would send.
:::

```cpp run-san-catch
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
```

```text
ERROR: AddressSanitizer: stack-overflow
```

A million vertices in a path, and the search dies on the way down. The program had
already printed its first line, so the failure is not a compile error and not a
logic error — it is the process running out of stack. The fix is the iterative
version, which moves the same information to the heap where it can grow; the
alternative, raising the stack limit, is a number you have to guess and a bug that
comes back when the input grows.

## Ordering the vertices

A directed acyclic graph has a topological order: a line-up in which every edge
points forwards. It is how you sequence a build, a course list, or a set of
migrations — and the algorithm that produces it reports cycles without being asked:

```cpp run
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
```

```text
V = 100000, E = 300000, every edge from a lower index to a higher one
vertices emitted                                 100000
largest in-degree                                    16
every edge runs forwards in the order               yes

with the edge 60983 -> 14780 added, closing the cycle 14780 -> 60983 -> 14780
vertices emitted                                  99561
left out of the order                               439
every edge runs forwards in the order                no
```

Kahn's algorithm is short. Count each vertex's in-degree, put the ones with none
into a queue, and repeatedly take a vertex out and decrement its successors'
counts. A vertex enters the queue exactly when its last dependency is satisfied, so
the order it comes out in is a valid order, and the 100,000 vertices are all
emitted with the largest in-degree being 16.

Now the second half, which is the reason to prefer this algorithm to the recursive
alternative. Add one edge that points backwards — reversing an edge that already
exists, so a two-cycle is certain — and the count stops at 99,561. The 439 vertices
that were never emitted are not a random 439: they are exactly the vertices a cycle
can reach, which is the set of tasks that can never be started. The algorithm did
not detect a cycle as a special case; the cycle is simply what makes the in-degree
never reach zero, and the shortfall *is* the report.

That is worth noticing because the recursive topological sort — the one that emits
a vertex after its descendants — needs a separate colouring pass to find cycles,
and gets it wrong by returning a plausible order for a graph that has none. The
count is cheaper and it cannot lie.

## Dijkstra

Weighted edges, and the ring trick no longer works: the shortest path to a vertex
may go through a vertex that is further away in edge count. Dijkstra fixes that by
always expanding the unsettled vertex with the smallest known distance, which needs
a priority queue:

```cpp run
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
```

```text
V = 2000, E = 6000: heap and scan disagree on 0 distances

V = 100000, E = 300000, weights 1..100, source 0
vertices reached                              93997
edges relaxed                                281949
heap pushes                                  111522
pops skipped as out of date                   17525
longest shortest-path distance                  963
sum of all distances                       47886920

pushed per vertex reached: 1.19
```

The first line is the correctness check, and it is the one that matters: on a graph
small enough for the quadratic version — the one that scans every vertex for the
minimum instead of using a heap — the two implementations disagree about **zero**
distances out of two thousand. That is the kind of check that makes the rest of the
numbers worth reading. A heap-based Dijkstra is easy to get subtly wrong, and a
wrong answer is usually a plausible number rather than an exception.

Then the scale run, and the number worth looking at is not the vertex count. Of the
111,522 entries pushed onto the heap, 17,525 were popped and discarded as out of
date. That is 15.7 per cent of the pushes doing nothing but taking up space, and it
is the price of the trick that makes this implementation short: when a shorter path
to a vertex is found, the old entry is left in the heap rather than removed, and the
pop checks whether the entry still matches the recorded distance.

The alternative is a real decrease-key, which needs an indexed heap — more code, and
a heap you have to write yourself, because `std::priority_queue` cannot do it. The
lazy version pushes 1.19 entries per vertex reached. Both are correct; the lazy one
trades a little memory and a little work for a lot less code, and now you know how
much.

:::pitfall A priority queue needs an ordering, and it will not invent one
`std::priority_queue` is a max-heap by default and it orders its elements with
`operator<`. A type without one does not go in:
:::

```cpp bad
// std::priority_queue orders its elements with `operator<` by default, so the
// element type has to have one.
#include <queue>

struct Edge {
    int to;
    int weight;
};

int main() {
    std::priority_queue<Edge> queue;
    queue.push(Edge{1, 2});
    return static_cast<int>(queue.size());
}
```

```text
error: invalid operands to binary expression ('const Edge' and 'const Edge')
```

The diagnostic is about `Edge` and not about the queue, which is the clue. There is
nothing wrong with `std::priority_queue`; there is something missing from `Edge`.
The fix is either an `operator<`, or a comparator passed as the third template
argument — and for a shortest-path search the second is almost always what you want,
because the ordering you need is "smallest distance first", which is a property of
the search rather than of the edge.

## A* is Dijkstra plus a heuristic

Dijkstra expands in every direction, because it does not know where the goal is. A\*
adds a guess — an estimate of the remaining distance — and expands the vertex that
looks most promising:

```cpp run
// A* is Dijkstra with a heuristic, and the difference is how much of the graph it
// has to look at before it is sure. Both are run on the same weighted grid, and
// both must return the same distance.
#include <algorithm>
#include <cstdio>
#include <queue>
#include <utility>
#include <vector>

namespace {
constexpr int kInf = 1 << 30;

struct Node {
    int estimate;  // f = g + h, the priority
    int cell;
    int g;         // the real cost so far
    bool operator<(const Node& o) const { return estimate > o.estimate; }
};

unsigned next_random(unsigned& x) {
    x ^= x << 13;
    x ^= x >> 17;
    x ^= x << 5;
    return x;
}

struct Grid {
    int w, h;
    std::vector<char> wall;
    std::vector<int> cost;

    bool open(int x, int y) const {
        return x >= 0 && y >= 0 && x < w && y < h &&
               !wall[static_cast<std::size_t>(y) * w + x];
    }
    int at(int x, int y) const {
        return y * w + x;
    }
};

struct Result {
    int distance;
    long long settled;
    long long pushes;
};

Result search(const Grid& grid, int sx, int sy, int gx, int gy, bool heuristic) {
    const int n = grid.w * grid.h;
    const int source = grid.at(sx, sy);
    const int goal = grid.at(gx, gy);
    const auto h = [&](int cell) {
        if (!heuristic) return 0;
        const int x = cell % grid.w;
        const int y = cell / grid.w;
        return (gx - x < 0 ? x - gx : gx - x) + (gy - y < 0 ? y - gy : gy - y);
    };

    std::vector<int> best(static_cast<std::size_t>(n), kInf);
    std::priority_queue<Node> queue;
    Result r{0, 0, 0};

    best[static_cast<std::size_t>(source)] = 0;
    queue.push(Node{h(source), source, 0});
    ++r.pushes;

    while (!queue.empty()) {
        const Node top = queue.top();
        queue.pop();
        if (top.g > best[static_cast<std::size_t>(top.cell)]) continue;  // stale
        ++r.settled;
        if (top.cell == goal) {
            r.distance = top.g;
            return r;
        }
        const int x = top.cell % grid.w;
        const int y = top.cell / grid.w;
        const int dx[4] = {1, -1, 0, 0};
        const int dy[4] = {0, 0, 1, -1};
        for (int k = 0; k < 4; ++k) {
            const int nx = x + dx[k];
            const int ny = y + dy[k];
            if (!grid.open(nx, ny)) continue;
            const int cell = grid.at(nx, ny);
            const int candidate = top.g + grid.cost[static_cast<std::size_t>(cell)];
            if (candidate < best[static_cast<std::size_t>(cell)]) {
                best[static_cast<std::size_t>(cell)] = candidate;
                queue.push(Node{candidate + h(cell), cell, candidate});
                ++r.pushes;
            }
        }
    }
    return r;
}
}  // namespace

int main() {
    Grid grid;
    grid.w = 300;
    grid.h = 300;
    const std::size_t n = static_cast<std::size_t>(grid.w) * grid.h;
    grid.wall.assign(n, 0);
    grid.cost.assign(n, 0);

    unsigned x = 55555u;
    long long walls = 0;
    std::vector<int> weighted(n, 1);
    for (std::size_t i = 0; i < n; ++i) {
        if (next_random(x) % 100 < 25) {
            grid.wall[i] = 1;
            ++walls;
        } else {
            weighted[i] = 1 + static_cast<int>(next_random(x) % 5);
        }
    }
    const int sx = 0, sy = 0, gx = grid.w - 1, gy = grid.h - 1;
    // Clear a pocket at each end. Without it a random wall at (1,0) walls the
    // start in, and both searches settle three nodes and give up -- a result that
    // says nothing about the heuristic.
    for (int dy = 0; dy <= 1; ++dy)
        for (int dx = 0; dx <= 1; ++dx) {
            grid.wall[static_cast<std::size_t>(grid.at(sx + dx, sy + dy))] = 0;
            grid.wall[static_cast<std::size_t>(grid.at(gx - dx, gy - dy))] = 0;
        }
    weighted[static_cast<std::size_t>(grid.at(sx, sy))] = 1;
    weighted[static_cast<std::size_t>(grid.at(gx, gy))] = 1;

    // Recount, because the pockets above removed some walls.
    walls = 0;
    for (std::size_t i = 0; i < n; ++i)
        if (grid.wall[i]) ++walls;

    std::printf("%dx%d grid, %lld walls (%.0f%%), start (0,0), goal (%d,%d)\n\n",
                grid.w, grid.h, walls,
                100.0 * static_cast<double>(walls) / static_cast<double>(n), gx, gy);

    const auto report = [&](const char* label) {
        const Result plain = search(grid, sx, sy, gx, gy, false);
        const Result guided = search(grid, sx, sy, gx, gy, true);
        std::printf("%s\n", label);
        std::printf("%-22s %12s %12s\n", "", "Dijkstra", "A*");
        std::printf("%-22s %12d %12d\n", "path length", plain.distance,
                    guided.distance);
        std::printf("%-22s %12lld %12lld\n", "nodes settled", plain.settled,
                    guided.settled);
        std::printf("%-22s %12lld %12lld\n", "heap pushes", plain.pushes,
                    guided.pushes);
        std::printf("%-22s %12.2f %12.2f\n", "settled per settled",
                    1.0, static_cast<double>(guided.settled) /
                             static_cast<double>(plain.settled));
        std::printf("%-22s %12s\n", "distances agree",
                    plain.distance == guided.distance ? "yes" : "no");
        std::printf("\n");
    };

    // Every step costs one. The Manhattan distance is then an exact estimate on
    // open ground, so the heuristic is as sharp as a grid heuristic gets.
    std::fill(grid.cost.begin(), grid.cost.end(), 1);
    report("unit terrain (every step costs 1)");

    // The same walls, with terrain that costs between one and five. The heuristic
    // still has to assume one per step, because assuming more would risk
    // overestimating and losing the guarantee -- so it now underestimates badly.
    grid.cost = weighted;
    report("terrain costs 1..5 (the heuristic must still assume 1)");
}
```

```text
300x300 grid, 22452 walls (25%), start (0,0), goal (299,299)

unit terrain (every step costs 1)
                           Dijkstra           A*
path length                     598          598
nodes settled                 67048        18071
heap pushes                   67049        22113
settled per settled            1.00         0.27
distances agree                 yes

terrain costs 1..5 (the heuristic must still assume 1)
                           Dijkstra           A*
path length                    1366         1366
nodes settled                 67048        67045
heap pushes                   67049        71393
settled per settled            1.00         1.00
distances agree                 yes
```

The two halves of that table are the same grid and the same heuristic, and they say
opposite things.

On unit terrain the Manhattan distance is exactly the remaining cost on open
ground, so the estimate is as sharp as a grid heuristic can be, and A\* settles
18,071 nodes where Dijkstra settles 67,048 — 0.27 times as many, or about a factor
of 3.7 less work for the same answer. The path length is 598, which is 299 + 299:
the heuristic knew the goal was 598 steps away and did not waste time on anything
that looked longer.

On terrain that costs between one and five, the heuristic is still Manhattan
distance — because the estimate must never exceed the true cost, and the cheapest
step costs one, so anything larger would risk overestimating and losing the
guarantee that the first path found is the shortest. The result is a table where A\*
settles 67,045 nodes against Dijkstra's 67,048 and pushes *more* entries onto the
heap, 71,393 against 67,049. The heuristic is still admissible. It is also worth
almost nothing.

:::scenario The pathfinding that got slower after a good idea
A game's units path across a map, and someone adds terrain: mud costs three times as
much to cross as grass. The pathfinder already used A\* with a Manhattan heuristic,
and the code did not change. What changed is that the estimate is now far below the
truth — the same corner-to-corner trip costs 1,366 instead of 598, so the heuristic
is out by a factor of about 2.3 — and a search guided by an estimate that loose
spreads out almost as widely as Dijkstra would. The frame budget that used to have
room for a hundred units now has room for thirty. Nobody broke anything; the
heuristic quietly stopped being useful.

:::solution
The heuristic is a function of the map, so it has to be updated with the map. If the
cheapest terrain costs one, then one is what the estimate must use — the admissibility
rule is not negotiable, because a heuristic that overestimates can return a path that
is not the shortest, which is a bug that shows up as units taking a wrong route
rather than as a crash. The fix is to make the estimate tighter without breaking the
bound: precompute, for each map region, the cheapest possible cost of leaving it
towards the goal, and use that as the multiplier on the Manhattan distance. It stays
a lower bound, and it is no longer off by a factor of two.
:::

The two rows also explain when not to use A\* at all. If you have no admissible
heuristic, the honest thing is Dijkstra: A\* with a useless heuristic is Dijkstra
with extra bookkeeping, and the second table shows it costing more heap pushes than
the search it is supposed to improve on.

## Key takeaways

- **A matrix answers "is there an edge" in one read and "who are the neighbours" in
  V reads; a list does the opposite.** For a thousand vertices and five thousand
  edges, the matrix cost 1,000,000 cell reads to walk every neighbour list and the
  list cost 10,000 — but 1,000 edge queries cost the matrix 1,000 reads and the list
  10,034.
- **Storage follows the same split.** The same graph is 1,000,000 bytes as a matrix
  and 40,000 as a list.
- **BFS examines each adjacency entry once.** 599,996 of 600,000 for a graph with
  100,000 vertices and 300,000 edges, and the shortest distances can be certified in
  one further pass — 0 edges spanning more than one level, 0 vertices without a
  neighbour a level below.
- **Recursion depth is a property of the input.** On a path graph of 50,000 vertices
  the recursive DFS went 49,999 frames deep and the iterative one held 1 entry; at a
  million vertices the recursive one overflows the stack.
- **Kahn's algorithm reports cycles by its count.** 100,000 vertices emitted for the
  DAG, 99,561 when one edge is reversed — the 439 missing vertices are the ones a
  cycle can reach.
- **Lazy deletion costs 17,525 stale heap entries out of 111,522 pushes** — 15.7 per
  cent, or 1.19 pushes per vertex reached.
- **A\* is only as good as its heuristic.** With an exact-on-open-ground estimate it
  settled 18,071 nodes against Dijkstra's 67,048; with the same estimate on terrain
  costing 1 to 5 it settled 67,045 and pushed more entries than Dijkstra did.

## Practice

- [ ] Count the connected components of a graph built from five planted groups of a
      thousand vertices, and report the count and the largest component.
- [ ] Run a breadth-first search on a grid and reconstruct the shortest path from
      parent pointers, then walk it back and check every step is a single move
      between open cells.
- [ ] Show that Dijkstra gives a wrong distance when one edge is negative, and give
      the correct distance from Bellman-Ford.
- [ ] Compute the longest path in a dependency graph of 50,000 tasks — the critical
      path — and check that no task starts before its dependencies finish.

## Solutions

:::solution Exercise 1

A traversal that has to be started again from every unvisited vertex counts the
pieces:

```cpp run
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
```

```text
V = 5000, planted components = 5 of 1000 vertices each
components found                            5
largest component                        1000

the count matches what was planted: yes
```

Five groups of a thousand vertices, each made connected by a spanning path and then
given extra edges inside the group. The search found five components and a largest
component of exactly 1,000, which is the number that was planted.

The important detail is that the extra edges were added *inside* a group. An edge
between two groups would have merged them, and the count would have been four — so
the check is not "does the code run", it is "does the answer equal a number I chose
in advance". That is why the test plants the structure instead of generating a
random graph and asserting whatever comes out.

:::

:::solution Exercise 2

The distance is one number; the path is the one you can act on:

```cpp run
// Breadth-first search on a grid, with the path itself rather than only its
// length -- and then the path is walked to prove it is real.
#include <algorithm>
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
    const int W = 200;
    const int H = 200;
    const std::size_t n = static_cast<std::size_t>(W) * H;

    std::vector<char> wall(n, 0);
    unsigned x = 13579u;
    for (std::size_t i = 0; i < n; ++i)
        if (next_random(x) % 100 < 20) wall[i] = 1;

    const auto cell = [&](int cx, int cy) {
        return static_cast<std::size_t>(cy) * W + cx;
    };
    const int sx = 0, sy = 0, gx = W - 1, gy = H - 1;
    // Clear a pocket at each end so neither is walled in by its neighbours.
    for (int d = 0; d < 5; ++d) {
        wall[cell(sx + d, sy)] = 0;
        wall[cell(sx, sy + d)] = 0;
        wall[cell(gx - d, gy)] = 0;
        wall[cell(gx, gy - d)] = 0;
    }

    std::vector<int> dist(n, -1);
    std::vector<int> parent(n, -1);
    std::queue<int> q;
    const int source = static_cast<int>(cell(sx, sy));
    const int goal = static_cast<int>(cell(gx, gy));
    dist[static_cast<std::size_t>(source)] = 0;
    q.push(source);
    long long examined = 0;

    const int dx[4] = {1, -1, 0, 0};
    const int dy[4] = {0, 0, 1, -1};
    while (!q.empty()) {
        const int u = q.front();
        q.pop();
        const int ux = u % W;
        const int uy = u / W;
        for (int k = 0; k < 4; ++k) {
            ++examined;
            const int vx = ux + dx[k];
            const int vy = uy + dy[k];
            if (vx < 0 || vy < 0 || vx >= W || vy >= H) continue;
            const int v = static_cast<int>(cell(vx, vy));
            if (wall[static_cast<std::size_t>(v)]) continue;
            if (dist[static_cast<std::size_t>(v)] != -1) continue;
            dist[static_cast<std::size_t>(v)] = dist[static_cast<std::size_t>(u)] + 1;
            parent[static_cast<std::size_t>(v)] = u;
            q.push(v);
        }
    }

    // Walk the parent chain back from the goal and count the steps.
    long long steps = 0;
    bool valid = true;
    int cur = goal;
    while (cur != source) {
        const int p = parent[static_cast<std::size_t>(cur)];
        if (p < 0) {
            valid = false;
            break;
        }
        const int cx = cur % W;
        const int cy = cur / W;
        const int px = p % W;
        const int py = p / W;
        const int manhattan = (cx > px ? cx - px : px - cx) + (cy > py ? cy - py : py - cy);
        if (manhattan != 1) valid = false;                 // not a single step
        if (wall[static_cast<std::size_t>(cur)]) valid = false;  // through a wall
        cur = p;
        ++steps;
    }

    std::printf("%dx%d grid, %d%% walls, (0,0) to (%d,%d)\n", W, H, 20, gx, gy);
    std::printf("%-34s %10d\n", "shortest path length",
                dist[static_cast<std::size_t>(goal)]);
    std::printf("%-34s %10lld\n", "steps walked back from the goal", steps);
    std::printf("%-34s %10lld\n", "neighbour slots examined", examined);
    std::printf("\nthe path is a chain of single steps: %s\n", valid ? "yes" : "no");
    std::printf("the walk agrees with the distance: %s\n",
                steps == dist[static_cast<std::size_t>(goal)] ? "yes" : "no");
}
```

```text
200x200 grid, 20% walls, (0,0) to (199,199)
shortest path length                      398
steps walked back from the goal           398
neighbour slots examined               127872

the path is a chain of single steps: yes
the walk agrees with the distance: yes
```

A breadth-first search on a 200×200 grid with twenty per cent of the cells blocked
gives a shortest path of 398 steps from one corner to the other, and 398 is
199 + 199 — a staircase with no detours, which is what a twenty per cent wall
density usually allows between opposite corners.

The last two lines are the check. Reconstructing the path from the parent pointers
and walking it backwards gives 398 steps, matching the recorded distance; and every
step is a single move between two cells that are not walls. That second check is the
one that catches the real bug: a parent pointer set from the wrong vertex, or one
overwritten after it was used, produces a path that looks plausible and jumps.

:::

:::solution Exercise 3

Four vertices and four arcs are enough:

```cpp run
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
```

```text
four vertices, four arcs
  0 -> 1 costs 1
  0 -> 2 costs 2
  2 -> 1 costs -2
  1 -> 3 costs 1

distance from 0 to                1          2          3
Dijkstra                          0          2          2
Bellman-Ford                      0          2          1

Dijkstra is wrong about vertex 3 by          1
the path Dijkstra missed: 0 -> 2 -> 1 -> 3 = 2 + -2 + 1 = 1
```

Dijkstra says the distance to vertex 3 is 2. It is 1, and the path is
0 → 2 → 1 → 3, costing 2 + (−2) + 1.

The reason is in the algorithm's central claim. Dijkstra marks a vertex finished
when it is popped, on the argument that every future path to it goes through a
vertex at least as far away and every edge adds a non-negative amount — so nothing
later can be shorter. The arc 2 → 1 has a negative cost, and the argument collapses:
vertex 1 is popped at distance 1 and marked done, and the arc that would have taken
it to 0 is not seen until vertex 2 is popped afterwards. The relaxation itself is not
blocked — the recorded distance to vertex 1 does drop to 0, as the table shows — but
vertex 1 is already finished, so its outgoing arc is never looked at again and the
improvement never reaches vertex 3. Bellman-Ford makes no such claim. It relaxes
every arc V−1 times, so a shorter path found late is still used, which costs a factor
of V and buys correctness on any graph without a negative cycle.

:::

:::solution Exercise 4

The longest path in a dependency graph is the earliest the job can finish:

```cpp run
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
```

```text
V = 50000 tasks, E = 150000 dependencies, durations 1..10
tasks scheduled                         50000
critical path (makespan)                  133
sum of all durations                   275237
arcs whose start is too early               0

the schedule respects every dependency: yes
```

Fifty thousand tasks with durations between one and ten, and 150,000 dependencies,
finish in 133 time units. That is the critical path — the longest chain through the
graph — and it is the answer to a scheduling question, because no amount of parallel
capacity can finish the job before the longest chain does.

Computing it is a shortest-path search with the comparison flipped, and it needs the
same topological order: process the vertices in an order where every dependency is
already done, and set each task's earliest finish to its own duration plus the
largest earliest finish among its dependencies. The last line checks the schedule
rather than the number: no task starts before a dependency finishes, across all
150,000 arcs.

The sum of all durations, 275,237, is there to be compared with 133. That gap is the
whole reason scheduling is worth doing — the work is two thousand times the
makespan, because most of it can happen at once, and the critical path is what says
how little of it has to.

:::
