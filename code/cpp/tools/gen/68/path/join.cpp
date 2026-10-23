// Chapter 68 -- path/join.cpp
//
// The base directory is one the server chose. Every name below is one the
// client chose. A containment check has to answer one question -- is the thing
// I am about to touch still inside the base? -- and there are two ways to
// answer it, only one of which survives a symbolic link.
#include <cstdio>
#include <filesystem>
#include <fstream>
#include <string>
#include <system_error>
#include <vector>

namespace fs = std::filesystem;

namespace {

// True when `p` is `base` itself or sits underneath it. Compared as text, so
// both callers must hand in paths that are already in the same form -- the two
// checks below are careful to compare like with like.
bool inside(const fs::path& base, const fs::path& p) {
    const std::string b = base.string();
    const std::string s = p.string();
    if (s.size() < b.size()) return false;
    if (s.compare(0, b.size(), b) != 0) return false;
    if (s.size() == b.size()) return true;
    return s[b.size()] == '/';
}

}  // namespace

int main() {
    const fs::path base = "sandbox/data";
    const fs::path outside = "sandbox/outside";
    fs::create_directories(base / "sub");
    fs::create_directories(outside);
    { std::ofstream(base / "safe.txt") << "ok\n"; }
    { std::ofstream(outside / "secret.txt") << "secret\n"; }

    // The one thing a lexical check cannot see: a link inside the base that
    // points out of it.
    std::error_code ec;
    fs::remove(base / "link", ec);
    fs::create_directory_symlink(fs::absolute(outside), base / "link", ec);

    // The canonical check compares absolute to absolute; the lexical check
    // compares relative to relative. Mixing the two forms would answer "no" to
    // every name and look like a very strict check.
    const fs::path base_abs = fs::weakly_canonical(base, ec);

    const std::vector<std::string> names = {
        "safe.txt",
        "sub/../safe.txt",
        "../../etc/passwd",
        "a/../../../etc/passwd",
        "..",
        "/etc/passwd",
        "sub/../../etc/passwd",
        "link/secret.txt",
        "sub/../link/secret.txt",
        "./link/secret.txt",
    };

    std::size_t lexical_accept = 0;
    std::size_t canonical_accept = 0;
    std::size_t only_lexical = 0;

    std::printf("%-26s %10s %11s\n", "name", "lexical", "canonical");
    for (const std::string& name : names) {
        const bool lex = inside(base, (base / name).lexically_normal());
        std::error_code e2;
        const fs::path canon = fs::weakly_canonical(base / name, e2);
        const bool can = !e2 && inside(base_abs, canon);
        if (lex) ++lexical_accept;
        if (can) ++canonical_accept;
        if (lex && !can) ++only_lexical;
        std::printf("%-26s %10s %11s\n", name.c_str(), lex ? "inside" : "outside",
                    can ? "inside" : "outside");
    }

    std::printf("\n");
    std::printf("names tried                                        %zu\n", names.size());
    std::printf("the lexical check accepted                         %zu\n", lexical_accept);
    std::printf("the canonical check accepted                       %zu\n", canonical_accept);
    std::printf("accepted by the lexical check, outside by the canonical %zu\n",
                only_lexical);
    return 0;
}
