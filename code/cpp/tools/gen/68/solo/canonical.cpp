// Chapter 68 -- solo/canonical.cpp
//
// A denylist answers "does this string look dangerous". A canonicalisation
// answers "where does this string actually point". The two disagree exactly
// when the string is encoded -- and the encoder is the attacker's choice.
//
// The block decodes each name to a fixed point, walks the segments, and counts
// how often the denylist said yes to something that climbs out.
#include <cstddef>
#include <cstdio>
#include <string>
#include <vector>

namespace {

int hex_value(char c) {
    if (c >= '0' && c <= '9') return c - '0';
    if (c >= 'a' && c <= 'f') return c - 'a' + 10;
    if (c >= 'A' && c <= 'F') return c - 'A' + 10;
    return -1;
}

std::string decode_once(const std::string& s) {
    std::string out;
    for (std::size_t i = 0; i < s.size(); ++i) {
        if (s[i] == '%' && i + 2 < s.size()) {
            const int hi = hex_value(s[i + 1]);
            const int lo = hex_value(s[i + 2]);
            if (hi >= 0 && lo >= 0) {
                out += static_cast<char>(hi * 16 + lo);
                i += 2;
                continue;
            }
        }
        out += s[i];
    }
    return out;
}

// Decode until the string stops changing: the fixed point is what the last
// consumer of the name will see.
std::string decode_fully(const std::string& s) {
    std::string cur = s;
    for (int round = 0; round < 8; ++round) {
        const std::string next = decode_once(cur);
        if (next == cur) break;
        cur = next;
    }
    return cur;
}

// The denylist, applied to what the first decoder produced.
bool denylist_rejects(const std::string& s) {
    return s.find("..") != std::string::npos;
}

// The truth: walk the segments and see whether the path ever climbs above root.
bool escapes(const std::string& s) {
    const std::string cur = decode_fully(s);
    int depth = 0;
    std::size_t i = 0;
    while (i <= cur.size()) {
        std::size_t j = cur.find('/', i);
        if (j == std::string::npos) j = cur.size();
        const std::string seg = cur.substr(i, j - i);
        if (seg == "..") {
            if (--depth < 0) return true;
        } else if (!seg.empty() && seg != ".") {
            ++depth;
        }
        i = j + 1;
    }
    return false;
}

}  // namespace

int main() {
    const std::vector<std::string> names = {
        "safe/file.txt",
        "../etc/passwd",
        "%2e%2e/etc/passwd",
        "%2e%2e%2fetc/passwd",
        "%2E%2E/etc/passwd",
        "..%2fetc/passwd",
        "a/%2e%2e/%2e%2e/etc/passwd",
        "%252e%252e%252fetc/passwd",
        "%252e%252e/%252e%252e/etc/passwd",
        "sub/file.txt",
    };

    std::size_t rejected = 0;
    std::size_t accepted = 0;
    std::size_t missed = 0;

    std::printf("%-34s %9s %8s\n", "name", "denylist", "escapes");
    for (const std::string& name : names) {
        const bool reject = denylist_rejects(decode_once(name));
        const bool out = escapes(name);
        if (reject) ++rejected;
        else {
            ++accepted;
            if (out) ++missed;
        }
        std::printf("%-34s %9s %8s\n", name.c_str(), reject ? "reject" : "accept",
                    out ? "yes" : "no");
    }

    std::printf("\n");
    std::printf("names tried                                      %zu\n", names.size());
    std::printf("the denylist rejected                            %zu\n", rejected);
    std::printf("the denylist accepted                            %zu\n", accepted);
    std::printf("accepted, and the path still escapes              %zu\n", missed);
    return 0;
}
