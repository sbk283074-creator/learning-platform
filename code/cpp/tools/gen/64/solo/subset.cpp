// A table indexed by a bitmask rather than by an integer. The state space is the
// cost: two to the n times n, so the same recurrence that answers instantly at
// sixteen points is hopeless at thirty.
#include <algorithm>
#include <cstddef>
#include <cstdio>
#include <numeric>
#include <vector>

namespace {
long long g_transitions = 0;
long long g_permutations = 0;

struct Point {
    int x;
    int y;
};

struct Xorshift {
    unsigned long long s;
    explicit Xorshift(unsigned long long seed) : s(seed) {}
    unsigned long long next() {
        s ^= s << 13;
        s ^= s >> 7;
        s ^= s << 17;
        return s;
    }
};

std::vector<Point> make_points(int n, unsigned long long seed) {
    Xorshift rng(seed);
    std::vector<Point> points;
    points.reserve(static_cast<std::size_t>(n));
    for (int i = 0; i < n; ++i)
        points.push_back(Point{static_cast<int>(rng.next() % 1000),
                               static_cast<int>(rng.next() % 1000)});
    return points;
}

std::vector<std::vector<int>> distances(const std::vector<Point>& points) {
    const std::size_t n = points.size();
    std::vector<std::vector<int>> d(n, std::vector<int>(n, 0));
    for (std::size_t i = 0; i < n; ++i)
        for (std::size_t j = 0; j < n; ++j) {
            const int dx = points[i].x - points[j].x;
            const int dy = points[i].y - points[j].y;
            d[i][j] = dx * dx + dy * dy;
        }
    return d;
}

int tour_cost(const std::vector<int>& tour, const std::vector<std::vector<int>>& d) {
    int cost = 0;
    for (std::size_t i = 0; i < tour.size(); ++i) {
        const std::size_t j = (i + 1) % tour.size();
        cost += d[static_cast<std::size_t>(tour[i])][static_cast<std::size_t>(tour[j])];
    }
    return cost;
}

// Held-Karp: dp[mask][last] is the cheapest way to start at 0, visit exactly the
// vertices in mask, and finish at last.
int held_karp(const std::vector<std::vector<int>>& d, int n,
              std::vector<int>& tour) {
    const int full = (1 << n) - 1;
    const int unreachable = 1000000000;
    std::vector<std::vector<int>> dp(static_cast<std::size_t>(full) + 1,
                                     std::vector<int>(static_cast<std::size_t>(n),
                                                      unreachable));
    std::vector<std::vector<int>> from(static_cast<std::size_t>(full) + 1,
                                       std::vector<int>(static_cast<std::size_t>(n),
                                                        -1));
    dp[1][0] = 0;
    for (int mask = 1; mask <= full; ++mask)
        for (int last = 0; last < n; ++last) {
            if (dp[static_cast<std::size_t>(mask)][static_cast<std::size_t>(last)] ==
                unreachable)
                continue;
            for (int next = 0; next < n; ++next) {
                if (mask >> next & 1) continue;
                ++g_transitions;
                const int next_mask = mask | (1 << next);
                const int candidate =
                    dp[static_cast<std::size_t>(mask)][static_cast<std::size_t>(last)] +
                    d[static_cast<std::size_t>(last)][static_cast<std::size_t>(next)];
                if (candidate <
                    dp[static_cast<std::size_t>(next_mask)][static_cast<std::size_t>(next)]) {
                    dp[static_cast<std::size_t>(next_mask)][static_cast<std::size_t>(next)] =
                        candidate;
                    from[static_cast<std::size_t>(next_mask)][static_cast<std::size_t>(next)] =
                        last;
                }
            }
        }

    int best = unreachable, best_last = -1;
    for (int last = 1; last < n; ++last) {
        const int value =
            dp[static_cast<std::size_t>(full)][static_cast<std::size_t>(last)] +
            d[static_cast<std::size_t>(last)][0];
        if (value < best) {
            best = value;
            best_last = last;
        }
    }

    tour.clear();
    int mask = full, last = best_last;
    while (last != -1) {
        tour.push_back(last);
        const int previous = from[static_cast<std::size_t>(mask)][static_cast<std::size_t>(last)];
        mask ^= 1 << last;
        last = previous;
    }
    std::reverse(tour.begin(), tour.end());
    return best;
}

// Every permutation, for the sizes where that is possible at all.
int brute(const std::vector<std::vector<int>>& d, int n) {
    std::vector<int> tour(static_cast<std::size_t>(n));
    std::iota(tour.begin(), tour.end(), 0);
    int best = 1000000000;
    do {
        ++g_permutations;
        const int cost = tour_cost(tour, d);
        if (cost < best) best = cost;
    } while (std::next_permutation(tour.begin() + 1, tour.end()));
    return best;
}
}  // namespace

int main() {
    std::printf("%6s %14s %14s %12s %12s\n", "points", "transitions", "states",
                "tour cost", "states x n");
    for (int n : {10, 12, 14, 16}) {
        const std::vector<Point> points = make_points(n, 20261011ULL);
        const std::vector<std::vector<int>> d = distances(points);
        g_transitions = 0;
        std::vector<int> tour;
        const int cost = held_karp(d, n, tour);
        const long long states = (1LL << n) * n;
        std::printf("%6d %14lld %14lld %12d %12lld\n", n, g_transitions,
                    static_cast<long long>(tour.size()), cost, states);
        if (tour.size() != static_cast<std::size_t>(n)) return 1;
    }

    const int n = 10;
    const std::vector<Point> points = make_points(n, 20261011ULL);
    const std::vector<std::vector<int>> d = distances(points);
    g_transitions = 0;
    std::vector<int> tour;
    const int cost = held_karp(d, n, tour);
    g_permutations = 0;
    const int brute_cost = brute(d, n);

    std::printf("\nthe same %d points, by two methods\n", n);
    std::printf("%28s %12d\n", "held-karp cost", cost);
    std::printf("%28s %12d\n", "permutation cost", brute_cost);
    std::printf("%28s %12lld\n", "permutations examined", g_permutations);
    std::printf("%28s %12d\n", "cost of the returned tour", tour_cost(tour, d));
    std::printf("%28s %12s\n", "every point appears once",
                static_cast<int>(tour.size()) == n ? "yes" : "no");
    std::printf("%28s %12s\n", "it starts at zero", tour.front() == 0 ? "yes" : "no");
    if (cost != brute_cost || tour_cost(tour, d) != cost || tour.front() != 0)
        return 1;

    std::printf("\nthe tour: ");
    for (int v : tour) std::printf("%d ", v);
    std::printf("0\n");
}
