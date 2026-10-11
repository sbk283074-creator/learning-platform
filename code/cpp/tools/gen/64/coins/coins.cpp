// Coin change, two ways of asking. The first is "fewest coins", where the greedy
// answer and the optimal answer come apart on a coin system that is not
// canonical. The second is "how many ways", where a table can be checked against
// an enumeration that shares no code with it.
#include <cstddef>
#include <cstdio>
#include <string>
#include <vector>

namespace {
long long g_transitions = 0;
long long g_brute = 0;

// Coins must arrive largest first. Greedy takes as many of each as it can.
std::string greedy(const std::vector<int>& coins, int target, int& used) {
    std::string picked;
    int remaining = target;
    for (int coin : coins)
        while (remaining >= coin) {
            remaining -= coin;
            ++used;
            picked += std::to_string(coin);
            picked += ' ';
        }
    return picked;
}

int fewest(const std::vector<int>& coins, int target) {
    const int unreachable = target + 1;
    std::vector<int> best(static_cast<std::size_t>(target) + 1, unreachable);
    best[0] = 0;
    for (int amount = 1; amount <= target; ++amount)
        for (int coin : coins) {
            ++g_transitions;
            if (coin <= amount &&
                best[static_cast<std::size_t>(amount - coin)] + 1 <
                    best[static_cast<std::size_t>(amount)])
                best[static_cast<std::size_t>(amount)] =
                    best[static_cast<std::size_t>(amount - coin)] + 1;
        }
    return best[static_cast<std::size_t>(target)];
}

// The order of these two loops is the whole of the difference between counting
// combinations and counting permutations: the coin loop outside means each
// multiset is built once, in one order.
long long ways(const std::vector<int>& coins, int target) {
    std::vector<long long> count(static_cast<std::size_t>(target) + 1, 0);
    count[0] = 1;
    for (int coin : coins)
        for (int amount = coin; amount <= target; ++amount) {
            ++g_transitions;
            count[static_cast<std::size_t>(amount)] +=
                count[static_cast<std::size_t>(amount - coin)];
        }
    return count[static_cast<std::size_t>(target)];
}

// The same table with the loops the other way round counts ordered sums, not
// multisets. Nothing about the recurrence changed; only the order did.
long long orderings(const std::vector<int>& coins, int target) {
    std::vector<long long> count(static_cast<std::size_t>(target) + 1, 0);
    count[0] = 1;
    for (int amount = 1; amount <= target; ++amount)
        for (int coin : coins) {
            ++g_transitions;
            if (coin <= amount)
                count[static_cast<std::size_t>(amount)] +=
                    count[static_cast<std::size_t>(amount - coin)];
        }
    return count[static_cast<std::size_t>(target)];
}

// Enumeration for the four-coin system, written out rather than generalised, so
// that nothing about it is shared with the table above.
long long enumerate_ways(int target) {
    long long total = 0;
    for (int a = 0; a <= target; ++a)
        for (int b = 0; 2 * b <= target - a; ++b)
            for (int c = 0; 5 * c <= target - a - 2 * b; ++c)
                for (int d = 0; 10 * d <= target - a - 2 * b - 5 * c; ++d) {
                    ++g_brute;
                    if (a + 2 * b + 5 * c + 10 * d == target) ++total;
                }
    return total;
}
}  // namespace

int main() {
    std::printf("%16s %7s %14s %9s   %s\n", "coins", "target", "greedy coins",
                "fewest", "what greedy took");
    struct Case {
        std::vector<int> coins;
        int target;
    };
    const Case cases[] = {
        {{25, 10, 5, 1}, 63},
        {{10, 6, 1}, 12},
        {{4, 3, 1}, 6},
        {{4, 3, 1}, 9},
    };
    for (const Case& item : cases) {
        int used = 0;
        const std::string picked = greedy(item.coins, item.target, used);
        g_transitions = 0;
        const int best = fewest(item.coins, item.target);
        std::string coins_text;
        for (std::size_t i = 0; i < item.coins.size(); ++i) {
            if (i > 0) coins_text += ',';
            coins_text += std::to_string(item.coins[i]);
        }
        std::printf("%16s %7d %14d %9d   %s\n", coins_text.c_str(), item.target,
                    used, best, picked.c_str());
    }

    const std::vector<int> four = {1, 2, 5, 10};
    std::printf("\ncounting ways with coins 1, 2, 5, 10\n");
    long long disagreements = 0;
    long long table_total = 0;
    for (int target = 1; target <= 50; ++target) {
        const long long from_table = ways(four, target);
        const long long from_enumeration = enumerate_ways(target);
        table_total += from_table;
        if (from_table != from_enumeration) ++disagreements;
    }
    std::printf("%26s %14lld\n", "table transitions", g_transitions);
    std::printf("%26s %14lld\n", "enumeration iterations", g_brute);
    std::printf("%26s %14lld\n", "ways summed over 1..50", table_total);
    std::printf("%26s %14lld\n", "disagreements over 1..50", disagreements);
    if (disagreements != 0) return 1;

    const std::vector<int> eight = {1, 2, 5, 10, 20, 50, 100, 200};
    g_transitions = 0;
    const long long many = ways(eight, 200);
    std::printf("\ncoins 1, 2, 5, 10, 20, 50, 100, 200 at target 200\n");
    std::printf("%26s %14lld\n", "ways", many);
    std::printf("%26s %14lld\n", "transitions", g_transitions);

    const int small = 20;
    const long long combinations = ways(four, small);
    const long long ordered = orderings(four, small);
    std::printf("\ncoins 1, 2, 5, 10 at target %d, both loop orders\n", small);
    std::printf("%26s %14lld\n", "coin loop outside", combinations);
    std::printf("%26s %14lld\n", "amount loop outside", ordered);
    std::printf("%26s %14.1f\n", "ratio",
                static_cast<double>(ordered) / static_cast<double>(combinations));
}
