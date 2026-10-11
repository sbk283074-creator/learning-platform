#include <cstdio>
#include <string>
#include <vector>

// Two ways to answer "is this word in the set", counting characters examined.
// A linear scan compares from the first character of every word; a trie walks
// the shared prefix once and stops at the first character that cannot match.
struct Trie {
    struct Node {
        int child[2] = {-1, -1};
        bool terminal = false;
    };

    std::vector<Node> nodes{1};
    long long characters = 0;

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

    bool contains(const std::string &word) {
        int current = 0;
        for (const char ch : word) {
            ++characters;
            const int bit = ch - '0';
            if (nodes[current].child[bit] == -1) {
                return false;
            }
            current = nodes[current].child[bit];
        }
        return nodes[current].terminal;
    }
};

std::string bits(unsigned value, int width) {
    std::string s;
    for (int i = width - 1; i >= 0; --i) {
        s.push_back(static_cast<char>('0' + ((value >> i) & 1u)));
    }
    return s;
}

int main() {
    const int width = 12;
    const unsigned count = 1u << width;
    std::vector<std::string> words;
    words.reserve(count);
    Trie trie;
    for (unsigned value = 0; value < count; ++value) {
        words.push_back(bits(value, width));
        trie.insert(words.back());
    }

    // Look up a word that is absent, which is the worst case for both: the scan
    // examines every character of every word, and the trie walks one path.
    const std::string missing(width, '1');
    const std::string absent = missing.substr(0, width - 1) + "0";

    long long scan_characters = 0;
    for (const std::string &word : words) {
        for (std::size_t i = 0; i < word.size() && i < absent.size(); ++i) {
            ++scan_characters;
            if (word[i] != absent[i]) {
                break;
            }
        }
    }

    trie.characters = 0;
    trie.contains(absent);

    std::printf("%-30s %12s\n", "words", "4096");
    std::printf("%-30s %12lld\n", "linear scan: characters", scan_characters);
    std::printf("%-30s %12lld\n", "trie: characters", trie.characters);
    return 0;
}
