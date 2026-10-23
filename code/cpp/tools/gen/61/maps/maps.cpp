#include <cstdio>
#include <map>
#include <unordered_map>
#include <vector>

// The same n keys in a tree and in a hash table. The tree compares keys with
// `<` at every step down a path; the table compares them with `==` only when two
// hashes collide. Both counts are kept, because "the map is O(log n)" and "the
// table is O(1)" are statements about different operations.
struct Key {
    int value = 0;
    static long long less_calls;
    static long long equal_calls;
};

long long Key::less_calls = 0;
long long Key::equal_calls = 0;

bool operator<(const Key &a, const Key &b) {
    ++Key::less_calls;
    return a.value < b.value;
}

bool operator==(const Key &a, const Key &b) {
    ++Key::equal_calls;
    return a.value == b.value;
}

struct KeyHash {
    std::size_t operator()(const Key &k) const {
        return static_cast<std::size_t>(k.value) * 2654435761u >> 8;
    }
};

struct Xorshift {
    unsigned long long state;
    unsigned next() {
        state ^= state << 13;
        state ^= state >> 7;
        state ^= state << 17;
        return static_cast<unsigned>(state >> 32);
    }
};

int main() {
    const std::size_t n = 10000;
    std::vector<int> values(n);
    Xorshift rng{0x9E3779B97F4A7C15ull};
    for (int &v : values) {
        v = static_cast<int>(rng.next() % 100000000u);
    }

    Key::less_calls = 0;
    std::map<Key, int> tree;
    for (const int v : values) {
        tree[Key{v}] = v;
    }
    for (const int v : values) {
        (void)tree.find(Key{v});
    }
    const long long tree_calls = Key::less_calls;

    Key::equal_calls = 0;
    std::unordered_map<Key, int, KeyHash> table;
    for (const int v : values) {
        table[Key{v}] = v;
    }
    for (const int v : values) {
        (void)table.find(Key{v});
    }
    const long long table_calls = Key::equal_calls;

    std::printf("%-34s %12lld\n", "map: `operator<` calls", tree_calls);
    std::printf("%-34s %12lld\n", "unordered_map: `operator==` calls", table_calls);
    return 0;
}
