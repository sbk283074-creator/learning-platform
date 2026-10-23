// Longest common subsequence: fill the table, then walk it back and check the
// thing you walked back is really a subsequence of both strings and really has
// the length the table claimed.
#include <cstddef>
#include <cstdio>
#include <string>
#include <vector>

namespace {
long long g_cells = 0;

int lcs_length(const std::string& a, const std::string& b,
               std::vector<std::vector<int>>& d) {
    const std::size_t m = a.size();
    const std::size_t n = b.size();
    d.assign(m + 1, std::vector<int>(n + 1, 0));
    for (std::size_t i = 1; i <= m; ++i)
        for (std::size_t j = 1; j <= n; ++j) {
            ++g_cells;
            if (a[i - 1] == b[j - 1])
                d[i][j] = d[i - 1][j - 1] + 1;
            else
                d[i][j] = d[i - 1][j] > d[i][j - 1] ? d[i - 1][j] : d[i][j - 1];
        }
    return d[m][n];
}

std::string lcs_string(const std::vector<std::vector<int>>& d, const std::string& a,
                       const std::string& b) {
    std::string out;
    std::size_t i = a.size();
    std::size_t j = b.size();
    while (i > 0 && j > 0) {
        if (a[i - 1] == b[j - 1]) {
            out.push_back(a[i - 1]);
            --i;
            --j;
        } else if (d[i - 1][j] >= d[i][j - 1]) {
            --i;
        } else {
            --j;
        }
    }
    return std::string(out.rbegin(), out.rend());
}

bool is_subsequence(const std::string& needle, const std::string& haystack) {
    std::size_t k = 0;
    for (char c : haystack)
        if (k < needle.size() && needle[k] == c) ++k;
    return k == needle.size();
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
    Xorshift rng(20261011ULL);
    const std::string a = random_string(400, rng);
    const std::string b = random_string(500, rng);

    std::vector<std::vector<int>> d;
    g_cells = 0;
    const int length = lcs_length(a, b, d);
    const std::string common = lcs_string(d, a, b);

    std::printf("400 characters against 500, alphabet of four\n");
    std::printf("%24s %10lld\n", "table cells", g_cells);
    std::printf("%24s %10d\n", "table length", length);
    std::printf("%24s %10zu\n", "walked-back length", common.size());
    std::printf("%24s %10s\n", "subsequence of a",
                is_subsequence(common, a) ? "yes" : "no");
    std::printf("%24s %10s\n", "subsequence of b",
                is_subsequence(common, b) ? "yes" : "no");
    if (common.size() != static_cast<std::size_t>(length) ||
        !is_subsequence(common, a) || !is_subsequence(common, b))
        return 1;

    std::printf("\nthe first thirty characters of it: %s\n", common.substr(0, 30).c_str());
}
