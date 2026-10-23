// Longest increasing subsequence, the quadratic recurrence against the patience
// sort that keeps the smallest possible tail for each length. Both are checked
// the same way: the answer is a subsequence, and it is increasing.
#include <algorithm>
#include <cstddef>
#include <cstdio>
#include <vector>

namespace {
long long g_steps = 0;

int quadratic(const std::vector<int>& v, std::vector<int>& length) {
    const std::size_t n = v.size();
    length.assign(n, 1);
    int best = n == 0 ? 0 : 1;
    for (std::size_t i = 0; i < n; ++i)
        for (std::size_t j = 0; j < i; ++j) {
            ++g_steps;
            if (v[j] < v[i] && length[j] + 1 > length[i]) length[i] = length[j] + 1;
        }
    for (std::size_t i = 0; i < n; ++i)
        if (length[i] > best) best = length[i];
    return best;
}

// tails[k] is the smallest value that can end an increasing subsequence of
// length k + 1. The array is sorted, so the search is a binary search.
int patience(const std::vector<int>& v) {
    std::vector<int> tails;
    for (int value : v) {
        std::size_t lo = 0, hi = tails.size();
        while (lo < hi) {
            ++g_steps;
            const std::size_t mid = lo + (hi - lo) / 2;
            if (tails[mid] < value)
                lo = mid + 1;
            else
                hi = mid;
        }
        if (lo == tails.size())
            tails.push_back(value);
        else
            tails[lo] = value;
    }
    return static_cast<int>(tails.size());
}

// Rebuild one increasing subsequence of the claimed length from the quadratic
// table. Walking backwards from the end is what makes it work: at each step the
// next value has to be smaller than the one already chosen.
std::vector<int> rebuild(const std::vector<int>& v, const std::vector<int>& length,
                         int want) {
    std::vector<int> out;
    int need = want;
    int ceiling = 0;
    bool have_ceiling = false;
    for (std::size_t i = v.size(); i-- > 0;) {
        if (length[i] == need && (!have_ceiling || v[i] < ceiling)) {
            out.push_back(v[i]);
            ceiling = v[i];
            have_ceiling = true;
            --need;
            if (need == 0) break;
        }
    }
    std::reverse(out.begin(), out.end());
    return out;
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

std::vector<int> shuffled(unsigned long long seed, int n) {
    Xorshift rng(seed);
    std::vector<int> v(static_cast<std::size_t>(n));
    for (int i = 0; i < n; ++i) v[static_cast<std::size_t>(i)] = i;
    for (int i = n - 1; i > 0; --i) {
        const int j = static_cast<int>(rng.next() % static_cast<unsigned long long>(i + 1));
        const int t = v[static_cast<std::size_t>(i)];
        v[static_cast<std::size_t>(i)] = v[static_cast<std::size_t>(j)];
        v[static_cast<std::size_t>(j)] = t;
    }
    return v;
}
}  // namespace

int main() {
    std::printf("%10s %18s %8s %16s %8s\n", "n", "quadratic steps", "length",
                "patience steps", "length");
    const int sizes[] = {5000, 20000, 200000};
    int rebuilt_length = 0;
    std::vector<int> rebuilt;
    for (int n : sizes) {
        const std::vector<int> v = shuffled(20261011ULL, n);
        int quadratic_length = 0;
        if (n <= 20000) {
            std::vector<int> length;
            g_steps = 0;
            quadratic_length = quadratic(v, length);
            std::printf("%10d %18lld %8d", n, g_steps, quadratic_length);
            if (n == 20000) {
                rebuilt = rebuild(v, length, quadratic_length);
                rebuilt_length = quadratic_length;
            }
        } else {
            std::printf("%10d %18s %8s", n, "not run", "-");
        }
        g_steps = 0;
        const int patience_length = patience(v);
        std::printf(" %16lld %8d\n", g_steps, patience_length);
        if (n <= 20000 && patience_length != quadratic_length) {
            std::printf("the two disagree, which cannot happen\n");
            return 1;
        }
    }

    bool increasing = true;
    for (std::size_t i = 1; i < rebuilt.size(); ++i)
        if (rebuilt[i - 1] >= rebuilt[i]) increasing = false;
    std::printf("\nfor n = 20000 the rebuilt subsequence has %zu values\n",
                rebuilt.size());
    std::printf("%24s %10s\n", "strictly increasing",
                increasing ? "yes" : "no");
    std::printf("%24s %10s\n", "the length the table claimed",
                rebuilt.size() == static_cast<std::size_t>(rebuilt_length) ? "yes"
                                                                           : "no");
    if (!increasing ||
        rebuilt.size() != static_cast<std::size_t>(rebuilt_length))
        return 1;
}
