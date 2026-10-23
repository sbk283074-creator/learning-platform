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
