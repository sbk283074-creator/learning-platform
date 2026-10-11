// 0/1 knapsack: the same instance solved by enumerating subsets and by filling a
// table. The table is cheaper for the same reason as before, and it is also the
// only one of the two that can be squeezed into a single row -- which is where
// the ascending-order bug lives.
#include <cstddef>
#include <cstdio>
#include <vector>

namespace {
struct Item {
    int weight;
    int value;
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

std::vector<Item> make_items(int n, unsigned long long seed) {
    Xorshift rng(seed);
    std::vector<Item> items;
    items.reserve(static_cast<std::size_t>(n));
    for (int i = 0; i < n; ++i)
        items.push_back(Item{20 + static_cast<int>(rng.next() % 101),
                             10 + static_cast<int>(rng.next() % 191)});
    return items;
}

long long g_subsets = 0;

int brute(const std::vector<Item>& items, int capacity) {
    const int n = static_cast<int>(items.size());
    int best = 0;
    for (unsigned long long mask = 0; mask < (1ULL << n); ++mask) {
        ++g_subsets;
        int weight = 0, value = 0;
        for (int i = 0; i < n; ++i)
            if (mask >> i & 1ULL) {
                weight += items[static_cast<std::size_t>(i)].weight;
                value += items[static_cast<std::size_t>(i)].value;
            }
        if (weight <= capacity && value > best) best = value;
    }
    return best;
}

long long g_cells = 0;

int by_table(const std::vector<Item>& items, int capacity,
             std::vector<std::vector<int>>& d) {
    const int n = static_cast<int>(items.size());
    d.assign(static_cast<std::size_t>(n) + 1,
             std::vector<int>(static_cast<std::size_t>(capacity) + 1, 0));
    for (int i = 1; i <= n; ++i) {
        const Item& item = items[static_cast<std::size_t>(i - 1)];
        for (int w = 0; w <= capacity; ++w) {
            ++g_cells;
            d[static_cast<std::size_t>(i)][static_cast<std::size_t>(w)] =
                d[static_cast<std::size_t>(i - 1)][static_cast<std::size_t>(w)];
            if (w >= item.weight) {
                const int take = d[static_cast<std::size_t>(i - 1)]
                                  [static_cast<std::size_t>(w - item.weight)] +
                                 item.value;
                if (take > d[static_cast<std::size_t>(i)][static_cast<std::size_t>(w)])
                    d[static_cast<std::size_t>(i)][static_cast<std::size_t>(w)] = take;
            }
        }
    }
    return d[static_cast<std::size_t>(n)][static_cast<std::size_t>(capacity)];
}

// One row instead of n rows. Descending capacity is what keeps it 0/1.
int one_row(const std::vector<Item>& items, int capacity, bool descending) {
    std::vector<int> d(static_cast<std::size_t>(capacity) + 1, 0);
    for (const Item& item : items) {
        if (descending) {
            for (int w = capacity; w >= item.weight; --w) {
                const int take = d[static_cast<std::size_t>(w - item.weight)] + item.value;
                if (take > d[static_cast<std::size_t>(w)])
                    d[static_cast<std::size_t>(w)] = take;
            }
        } else {
            for (int w = item.weight; w <= capacity; ++w) {
                const int take = d[static_cast<std::size_t>(w - item.weight)] + item.value;
                if (take > d[static_cast<std::size_t>(w)])
                    d[static_cast<std::size_t>(w)] = take;
            }
        }
    }
    return d[static_cast<std::size_t>(capacity)];
}
}  // namespace

int main() {
    const int n = 20;
    const int capacity = 1000;
    const std::vector<Item> items = make_items(n, 20261011ULL);

    g_subsets = 0;
    const int brute_value = brute(items, capacity);
    g_cells = 0;
    std::vector<std::vector<int>> d;
    const int table_value = by_table(items, capacity, d);
    const int desc_value = one_row(items, capacity, true);
    const int asc_value = one_row(items, capacity, false);

    std::printf("n = %d, capacity = %d\n", n, capacity);
    std::printf("%26s %12lld\n", "subsets examined", g_subsets);
    std::printf("%26s %12lld\n", "table cells filled", g_cells);
    std::printf("%26s %12d\n", "brute force value", brute_value);
    std::printf("%26s %12d\n", "table value", table_value);
    std::printf("%26s %12d\n", "one row, descending", desc_value);
    std::printf("%26s %12d\n", "one row, ascending", asc_value);

    // Rebuild which items the table chose, then weigh and score that set from
    // scratch rather than trusting the table's own number.
    std::vector<int> chosen;
    int w = capacity;
    for (int i = n; i >= 1; --i) {
        if (d[static_cast<std::size_t>(i)][static_cast<std::size_t>(w)] !=
            d[static_cast<std::size_t>(i - 1)][static_cast<std::size_t>(w)]) {
            chosen.push_back(i);
            w -= items[static_cast<std::size_t>(i - 1)].weight;
        }
    }
    int chosen_weight = 0, chosen_value = 0;
    for (int index : chosen) {
        chosen_weight += items[static_cast<std::size_t>(index - 1)].weight;
        chosen_value += items[static_cast<std::size_t>(index - 1)].value;
    }
    std::printf("\nthe table's own choice: %zu items\n", chosen.size());
    std::printf("%26s %12d\n", "their total weight", chosen_weight);
    std::printf("%26s %12d\n", "their total value", chosen_value);
    std::printf("%26s %12s\n", "the weight fits",
                chosen_weight <= capacity ? "yes" : "no");
    std::printf("%26s %12s\n", "the value is the optimum",
                chosen_value == table_value ? "yes" : "no");

    std::printf("\nhow the two costs scale, measured on each instance\n");
    std::printf("%6s %8s %16s %14s %10s %10s\n", "items", "capacity", "subsets",
                "table cells", "brute", "table");
    const int sizes[][2] = {
        {18, 1000}, {19, 1000}, {20, 1000}, {20, 2000}, {20, 4000},
    };
    for (const auto& row : sizes) {
        const int items_n = row[0];
        const int cap = row[1];
        const std::vector<Item> scaled = make_items(items_n, 20261011ULL);
        g_subsets = 0;
        const int brute_scaled = brute(scaled, cap);
        g_cells = 0;
        std::vector<std::vector<int>> scaled_table;
        const int table_scaled = by_table(scaled, cap, scaled_table);
        if (brute_scaled != table_scaled) {
            std::printf("the two disagree, which cannot happen\n");
            return 1;
        }
        std::printf("%6d %8d %16lld %14lld %10d %10d\n", items_n, cap, g_subsets,
                    g_cells, brute_scaled, table_scaled);
    }
    std::printf("\ndoubling the items squares the subsets; doubling the capacity "
                "only doubles the cells\n");
}
