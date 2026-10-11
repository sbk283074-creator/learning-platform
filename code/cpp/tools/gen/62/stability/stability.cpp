// Is std::sort stable? Sort records that share a key and watch the tags.
#include <algorithm>
#include <cstdio>
#include <vector>

struct Item {
    int key;
    int tag;  // the order the item arrived in
};

bool by_key(const Item& a, const Item& b) {
    return a.key < b.key;
}

std::vector<Item> make_items() {
    std::vector<Item> v;
    // Eight keys, eight items each, arriving in tag order.
    for (int round = 0; round < 8; ++round)
        for (int k = 0; k < 8; ++k)
            v.push_back(Item{k, static_cast<int>(v.size())});
    return v;
}

void print_tags(const char* label, const std::vector<Item>& v) {
    std::printf("%-14s", label);
    for (const Item& it : v)
        std::printf(" %d", it.tag);
    std::printf("\n");
}

int main() {
    const std::vector<Item> base = make_items();

    std::vector<Item> sorted = base;
    std::sort(sorted.begin(), sorted.end(), by_key);

    std::vector<Item> stable = base;
    std::stable_sort(stable.begin(), stable.end(), by_key);

    std::printf("keys          ");
    for (const Item& it : base)
        std::printf(" %d", it.key);
    std::printf("\n");
    print_tags("arrival tags", base);
    print_tags("std::sort", sorted);
    print_tags("stable_sort", stable);

    // Key 0 arrived with tags 0, 8, 16, ... in that order. A stable sort must
    // keep them ascending; std::sort is free to interleave them.
    int sort_ascending = 1;
    int stable_ascending = 1;
    int previous_sort = -1;
    int previous_stable = -1;
    for (const Item& it : sorted)
        if (it.key == 0) {
            if (it.tag < previous_sort)
                sort_ascending = 0;
            previous_sort = it.tag;
        }
    for (const Item& it : stable)
        if (it.key == 0) {
            if (it.tag < previous_stable)
                stable_ascending = 0;
            previous_stable = it.tag;
        }

    bool same = true;
    for (std::size_t i = 0; i < sorted.size(); ++i)
        if (sorted[i].tag != stable[i].tag)
            same = false;

    std::printf("\nkey 0's tags stayed in arrival order:\n");
    std::printf("  std::sort    %s\n", sort_ascending ? "yes" : "no");
    std::printf("  stable_sort  %s\n", stable_ascending ? "yes" : "no");
    std::printf("the two orders agree: %s\n", same ? "yes" : "no");
}
