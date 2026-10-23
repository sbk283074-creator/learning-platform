// Edit distance in three shapes: a recursion that re-solves subproblems, a table
// that solves each one once, and a pair of rows that keeps only what the next row
// needs. The last part rebuilds an alignment from the table and re-scores it, so
// the number the table reports is checked against something other than itself.
#include <cstddef>
#include <cstdio>
#include <string>
#include <vector>

namespace {
long long g_calls = 0;
long long g_cells = 0;

int naive(const std::string& a, const std::string& b, int i, int j) {
    ++g_calls;
    if (i == 0) return j;
    if (j == 0) return i;
    if (a[static_cast<std::size_t>(i - 1)] == b[static_cast<std::size_t>(j - 1)])
        return naive(a, b, i - 1, j - 1);
    const int del = naive(a, b, i - 1, j);
    const int ins = naive(a, b, i, j - 1);
    const int sub = naive(a, b, i - 1, j - 1);
    int best = del < ins ? del : ins;
    if (sub < best) best = sub;
    return 1 + best;
}

int table(const std::string& a, const std::string& b,
          std::vector<std::vector<int>>& d) {
    const int m = static_cast<int>(a.size());
    const int n = static_cast<int>(b.size());
    d.assign(static_cast<std::size_t>(m) + 1,
             std::vector<int>(static_cast<std::size_t>(n) + 1, 0));
    for (int i = 0; i <= m; ++i)
        for (int j = 0; j <= n; ++j) {
            ++g_cells;
            if (i == 0)
                d[static_cast<std::size_t>(i)][static_cast<std::size_t>(j)] = j;
            else if (j == 0)
                d[static_cast<std::size_t>(i)][static_cast<std::size_t>(j)] = i;
            else if (a[static_cast<std::size_t>(i - 1)] ==
                     b[static_cast<std::size_t>(j - 1)])
                d[static_cast<std::size_t>(i)][static_cast<std::size_t>(j)] =
                    d[static_cast<std::size_t>(i - 1)][static_cast<std::size_t>(j - 1)];
            else {
                const int del =
                    d[static_cast<std::size_t>(i - 1)][static_cast<std::size_t>(j)];
                const int ins =
                    d[static_cast<std::size_t>(i)][static_cast<std::size_t>(j - 1)];
                const int sub = d[static_cast<std::size_t>(i - 1)]
                                 [static_cast<std::size_t>(j - 1)];
                int best = del < ins ? del : ins;
                if (sub < best) best = sub;
                d[static_cast<std::size_t>(i)][static_cast<std::size_t>(j)] = 1 + best;
            }
        }
    return d[static_cast<std::size_t>(m)][static_cast<std::size_t>(n)];
}

int two_rows(const std::string& a, const std::string& b) {
    const std::string& rows = a.size() <= b.size() ? a : b;
    const std::string& cols = a.size() <= b.size() ? b : a;
    const std::size_t width = cols.size() + 1;
    std::vector<int> prev(width), cur(width);
    for (std::size_t j = 0; j < width; ++j) prev[j] = static_cast<int>(j);
    for (std::size_t i = 1; i <= rows.size(); ++i) {
        cur[0] = static_cast<int>(i);
        for (std::size_t j = 1; j < width; ++j) {
            if (rows[i - 1] == cols[j - 1])
                cur[j] = prev[j - 1];
            else {
                int best = prev[j] < cur[j - 1] ? prev[j] : cur[j - 1];
                if (prev[j - 1] < best) best = prev[j - 1];
                cur[j] = best + 1;
            }
        }
        prev.swap(cur);
    }
    return prev[cols.size()];
}

// Walk the table back to the origin, recording what each step did, then score
// that list from scratch. If the walk is right the two numbers agree.
std::string alignment(const std::vector<std::vector<int>>& d, const std::string& a,
                      const std::string& b) {
    std::string ops;
    int i = static_cast<int>(a.size());
    int j = static_cast<int>(b.size());
    while (i > 0 || j > 0) {
        if (i > 0 && j > 0 &&
            a[static_cast<std::size_t>(i - 1)] ==
                b[static_cast<std::size_t>(j - 1)] &&
            d[static_cast<std::size_t>(i)][static_cast<std::size_t>(j)] ==
                d[static_cast<std::size_t>(i - 1)][static_cast<std::size_t>(j - 1)]) {
            ops.push_back('M');
            --i;
            --j;
        } else if (i > 0 && j > 0 &&
                   d[static_cast<std::size_t>(i)][static_cast<std::size_t>(j)] ==
                       d[static_cast<std::size_t>(i - 1)]
                        [static_cast<std::size_t>(j - 1)] +
                           1) {
            ops.push_back('S');
            --i;
            --j;
        } else if (i > 0 &&
                   d[static_cast<std::size_t>(i)][static_cast<std::size_t>(j)] ==
                       d[static_cast<std::size_t>(i - 1)]
                        [static_cast<std::size_t>(j)] +
                           1) {
            ops.push_back('D');
            --i;
        } else {
            ops.push_back('I');
            --j;
        }
    }
    return std::string(ops.rbegin(), ops.rend());
}

int rescore(const std::string& ops) {
    int cost = 0;
    for (char op : ops)
        if (op != 'M') ++cost;
    return cost;
}

int count_matches(const std::string& ops) {
    int matches = 0;
    for (char op : ops)
        if (op == 'M') ++matches;
    return matches;
}

// A named generator, so the strings are the same on every run and on every
// machine. Nothing here depends on rand().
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

std::string random_string(std::size_t length, Xorshift& rng) {
    const char alphabet[] = "abcd";
    std::string out;
    out.reserve(length);
    for (std::size_t i = 0; i < length; ++i)
        out.push_back(alphabet[rng.next() % 4]);
    return out;
}
}  // namespace

int main() {
    std::printf("%10s %10s %14s %12s %10s %10s\n", "len a", "len b", "naive calls",
                "table cells", "rows slots", "distance");
    const char* pairs[][2] = {
        {"cat", "cut"},
        {"kitten", "sitting"},
        {"abcdefgh", "azcedfgh"},
        {"aaaaaaaaaa", "bbbbbbbbbb"},
    };
    for (const auto& pair : pairs) {
        const std::string a = pair[0];
        const std::string b = pair[1];
        g_calls = 0;
        const int naive_distance =
            naive(a, b, static_cast<int>(a.size()), static_cast<int>(b.size()));
        g_cells = 0;
        std::vector<std::vector<int>> d;
        const int table_distance = table(a, b, d);
        const int rows_distance = two_rows(a, b);
        if (naive_distance != table_distance || table_distance != rows_distance) {
            std::printf("the three disagree, which cannot happen\n");
            return 1;
        }
        const std::size_t small = a.size() <= b.size() ? a.size() : b.size();
        std::printf("%10zu %10zu %14lld %12lld %10zu %10d\n", a.size(), b.size(),
                    g_calls, g_cells, 2 * (small + 1), table_distance);
    }

    Xorshift rng(20261011ULL);
    const std::string a = random_string(400, rng);
    const std::string b = random_string(500, rng);
    g_cells = 0;
    std::vector<std::vector<int>> d;
    const int distance = table(a, b, d);
    const int rows_distance = two_rows(a, b);
    const std::string ops = alignment(d, a, b);
    const int scored = rescore(ops);

    std::printf("\n400 characters against 500, alphabet of four\n");
    std::printf("table cells          %lld\n", g_cells);
    std::printf("two-row slots        %zu\n", 2 * (a.size() + 1));
    std::printf("distance             %d\n", distance);
    std::printf("two-row distance     %d\n", rows_distance);
    std::printf("alignment length     %zu\n", ops.size());
    std::printf("alignment matches    %d\n", count_matches(ops));
    std::printf("alignment edits      %d\n", rescore(ops));
    std::printf("alignment rescored   %d\n", scored);
    std::printf("the alignment costs what the table says: %s\n",
                scored == distance ? "yes" : "no");
    if (scored != distance || rows_distance != distance) return 1;

    std::printf("\nthe first twenty operations, read left to right: %s\n",
                ops.substr(0, 20).c_str());
}
