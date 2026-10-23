// Memoisation removes repeated work. It does not remove depth. A recurrence whose
// dependency chain is a million long still needs a million frames on the way
// down, however many answers the table already holds -- and a table of a million
// answers is exactly the situation where you have stopped worrying about cost.
#include <cstddef>
#include <cstdio>
#include <vector>

namespace {
std::vector<int> g_next;
std::vector<int> g_memo;

int longest(int v) {
    if (v == -1) return 0;
    if (g_memo[static_cast<std::size_t>(v)] >= 0)
        return g_memo[static_cast<std::size_t>(v)];
    const int best = 1 + longest(g_next[static_cast<std::size_t>(v)]);
    g_memo[static_cast<std::size_t>(v)] = best;
    return best;
}
}  // namespace

int main() {
    const int n = 1000000;
    g_next.resize(static_cast<std::size_t>(n));
    for (int i = 0; i < n; ++i)
        g_next[static_cast<std::size_t>(i)] = i + 1 < n ? i + 1 : -1;
    g_memo.assign(static_cast<std::size_t>(n), -1);

    std::printf("a chain of %d vertices, each pointing at the next\n", n);
    std::printf("the answer is %d, and it is one frame per vertex\n", n);
    std::fflush(stdout);

    // Every subproblem here is distinct, so the table never pays for itself; what
    // it does do is let you write a recurrence you cannot afford to recurse into.
    std::printf("longest path from vertex 0: %d\n", longest(0));
}
