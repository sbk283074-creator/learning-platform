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
