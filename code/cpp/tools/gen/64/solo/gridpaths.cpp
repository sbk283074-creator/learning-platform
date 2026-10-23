// Counting paths across a grid with obstacles, checked two ways: against the
// closed form on an empty grid, and against an enumeration on a small one.
#include <cstddef>
#include <cstdio>
#include <vector>

namespace {
long long g_cells = 0;
long long g_walks = 0;

using Grid = std::vector<std::vector<bool>>;

bool blocked(const Grid& grid, int r, int c) {
    return grid[static_cast<std::size_t>(r)][static_cast<std::size_t>(c)];
}

unsigned long long count_paths(const Grid& grid, int rows, int cols) {
    std::vector<std::vector<unsigned long long>> ways(
        static_cast<std::size_t>(rows),
        std::vector<unsigned long long>(static_cast<std::size_t>(cols), 0));
    for (int r = 0; r < rows; ++r)
        for (int c = 0; c < cols; ++c) {
            ++g_cells;
            if (blocked(grid, r, c)) continue;
            if (r == 0 && c == 0) {
                ways[0][0] = 1;
                continue;
            }
            unsigned long long from_above = 0, from_left = 0;
            if (r > 0) from_above = ways[static_cast<std::size_t>(r - 1)]
                                         [static_cast<std::size_t>(c)];
            if (c > 0) from_left = ways[static_cast<std::size_t>(r)]
                                        [static_cast<std::size_t>(c - 1)];
            ways[static_cast<std::size_t>(r)][static_cast<std::size_t>(c)] =
                from_above + from_left;
        }
    return ways[static_cast<std::size_t>(rows - 1)][static_cast<std::size_t>(cols - 1)];
}

// Every right-and-down walk, counted by walking them. Exponential in the grid
// size, which is why this only runs on the small one.
unsigned long long enumerate_paths(const Grid& grid, int rows, int cols, int r, int c) {
    if (r >= rows || c >= cols) return 0;
    ++g_walks;
    if (blocked(grid, r, c)) return 0;
    if (r == rows - 1 && c == cols - 1) return 1;
    return enumerate_paths(grid, rows, cols, r + 1, c) +
           enumerate_paths(grid, rows, cols, r, c + 1);
}

// C(n, k) by the multiplicative form, which keeps every intermediate exact.
unsigned long long binomial(int n, int k) {
    if (k > n - k) k = n - k;
    unsigned long long result = 1;
    for (int i = 1; i <= k; ++i) result = result * static_cast<unsigned long long>(n - k + i) /
                                          static_cast<unsigned long long>(i);
    return result;
}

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

Grid make_grid(int rows, int cols, int percent_blocked, unsigned long long seed) {
    Xorshift rng(seed);
    Grid grid(static_cast<std::size_t>(rows),
              std::vector<bool>(static_cast<std::size_t>(cols), false));
    for (int r = 0; r < rows; ++r)
        for (int c = 0; c < cols; ++c)
            grid[static_cast<std::size_t>(r)][static_cast<std::size_t>(c)] =
                static_cast<int>(rng.next() % 100) < percent_blocked;
    // The two corners are where every path starts and ends, so they are never
    // blocked; a walled-in corner would make the count zero for a reason that has
    // nothing to do with the density.
    grid[0][0] = false;
    grid[static_cast<std::size_t>(rows - 1)][static_cast<std::size_t>(cols - 1)] = false;
    return grid;
}
}  // namespace

int main() {
    const int rows = 30, cols = 30;
    const Grid open = make_grid(rows, cols, 0, 20261011ULL);

    g_cells = 0;
    const unsigned long long free_paths = count_paths(open, rows, cols);
    const long long open_cells = g_cells;
    const unsigned long long closed_form = binomial(rows + cols - 2, rows - 1);

    std::printf("a %d by %d grid\n", rows, cols);
    std::printf("%28s %22lld\n", "cells, empty grid", open_cells);
    std::printf("%28s %22llu\n", "paths, empty grid", free_paths);
    std::printf("%28s %22llu\n", "C(58, 29)", closed_form);
    std::printf("%28s %22s\n", "the closed form agrees",
                free_paths == closed_form ? "yes" : "no");
    if (free_paths != closed_form) return 1;

    std::printf("\nthe same grid as the blocked share rises, corners open\n");
    std::printf("%12s %12s %22s\n", "blocked", "cells", "paths");
    for (int percent : {0, 5, 10, 15, 20, 25, 30}) {
        const Grid grid = make_grid(rows, cols, percent, 20261011ULL);
        g_cells = 0;
        const unsigned long long paths = count_paths(grid, rows, cols);
        std::printf("%11d%% %12lld %22llu\n", percent, g_cells, paths);
    }

    const int small = 12;
    const Grid small_grid = make_grid(small, small, 15, 20261011ULL);
    g_cells = 0;
    const unsigned long long small_dp = count_paths(small_grid, small, small);
    const long long small_cells = g_cells;
    g_walks = 0;
    const unsigned long long small_walks =
        enumerate_paths(small_grid, small, small, 0, 0);

    std::printf("\nthe same check on a %d by %d grid\n", small, small);
    std::printf("%28s %22lld\n", "cells filled", small_cells);
    std::printf("%28s %22llu\n", "walks explored", g_walks);
    std::printf("%28s %22llu\n", "paths, from the table", small_dp);
    std::printf("%28s %22llu\n", "paths, by enumeration", small_walks);
    std::printf("%28s %22s\n", "the two agree",
                small_dp == small_walks ? "yes" : "no");
    if (small_dp != small_walks) return 1;
}
