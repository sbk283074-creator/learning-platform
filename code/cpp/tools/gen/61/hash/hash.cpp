#include <cstdio>
#include <vector>

// Chaining and open addressing, probed the same way and counted. The hash is
// written here rather than taken from a library, so the probe counts do not
// change when the standard library changes.
static std::size_t hash_of(int key) {
    return (static_cast<std::size_t>(key) * 2654435761u) >> 8;
}

struct Chaining {
    std::size_t buckets;
    std::vector<std::vector<int>> table;
    long long probes = 0;

    explicit Chaining(std::size_t b) : buckets(b), table(b) {}

    void insert(int key) { table[hash_of(key) % buckets].push_back(key); }

    bool find(int key) {
        for (const int x : table[hash_of(key) % buckets]) {
            ++probes;
            if (x == key) {
                return true;
            }
        }
        return false;
    }
};

struct OpenAddressing {
    std::size_t size;
    std::vector<int> slots;
    long long probes = 0;

    explicit OpenAddressing(std::size_t s) : size(s), slots(s, -1) {}

    void insert(int key) {
        std::size_t i = hash_of(key) % size;
        while (slots[i] != -1) {
            i = (i + 1) % size;
        }
        slots[i] = key;
    }

    bool find(int key) {
        std::size_t i = hash_of(key) % size;
        while (slots[i] != -1) {
            ++probes;
            if (slots[i] == key) {
                return true;
            }
            i = (i + 1) % size;
        }
        return false;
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
    const std::size_t n = 1000;
    std::vector<int> keys(n);
    Xorshift rng{0x9E3779B97F4A7C15ull};
    for (int &k : keys) {
        k = static_cast<int>(rng.next() % 100000000u);
    }

    std::printf("%10s %8s %12s %12s\n", "slots", "load", "chaining", "open addr");
    for (const std::size_t slots : {4000u, 2000u, 1500u, 1111u}) {
        Chaining chained(slots);
        OpenAddressing open(slots);
        for (const int k : keys) {
            chained.insert(k);
            open.insert(k);
        }
        for (const int k : keys) {
            chained.find(k);
            open.find(k);
        }
        const double load = static_cast<double>(n) / static_cast<double>(slots);
        std::printf("%10zu %8.2f %12.3f %12.3f\n", slots, load,
                    static_cast<double>(chained.probes) / static_cast<double>(n),
                    static_cast<double>(open.probes) / static_cast<double>(n));
    }
    return 0;
}
