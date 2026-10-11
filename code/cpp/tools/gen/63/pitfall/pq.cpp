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
