#include <cstdio>
#include <string>
#include <vector>

// A trie stores prefixes, not words. Insert every 8-bit pattern and the node
// count is the number of distinct prefixes -- which is far smaller than the
// number of characters stored, and that difference is the whole point.
struct Trie {
    struct Node {
        int child[2] = {-1, -1};
        bool terminal = false;
    };

    std::vector<Node> nodes{1};  // the root

    void insert(const std::string &word) {
        int current = 0;
        for (const char ch : word) {
            const int bit = ch - '0';
            if (nodes[current].child[bit] == -1) {
                nodes[current].child[bit] = static_cast<int>(nodes.size());
                nodes.emplace_back();
            }
            current = nodes[current].child[bit];
        }
        nodes[current].terminal = true;
    }

    std::size_t size() const { return nodes.size(); }
};

std::string bits(unsigned value, int width) {
    std::string s;
    for (int i = width - 1; i >= 0; --i) {
        s.push_back(static_cast<char>('0' + ((value >> i) & 1u)));
    }
    return s;
}

int main() {
    const int width = 8;
    const unsigned words = 1u << width;

    Trie trie;
    std::size_t characters = 0;
    for (unsigned value = 0; value < words; ++value) {
        const std::string word = bits(value, width);
        trie.insert(word);
        characters += word.size();
    }

    std::printf("%-24s %8u\n", "words", words);
    std::printf("%-24s %8zu\n", "characters stored", characters);
    std::printf("%-24s %8zu\n", "trie nodes", trie.size());
    std::printf("%-24s %8.2f\n", "nodes per word",
                static_cast<double>(trie.size()) / static_cast<double>(words));
    return 0;
}
