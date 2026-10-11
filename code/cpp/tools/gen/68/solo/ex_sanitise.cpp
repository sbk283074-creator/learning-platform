// Chapter 68 -- Exercise 4, worked.
//
// A log file named from a header value. The fix is two checks that answer
// different questions: an alphabet that makes a separator unrepresentable, and a
// containment test that catches the case where the alphabet was too generous.
#include <cstddef>
#include <cstdio>
#include <filesystem>
#include <string>
#include <system_error>
#include <vector>

namespace fs = std::filesystem;

namespace {

// Reduce to an alphabet that cannot contain a separator, a dot, or a percent.
bool sanitise(const std::string& in, std::string& out) {
    out.clear();
    for (char c : in) {
        const bool ok = (c >= 'a' && c <= 'z') || (c >= 'A' && c <= 'Z') ||
                        (c >= '0' && c <= '9') || c == '-';
        if (!ok) return false;
        out += c;
    }
    return !out.empty();
}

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
    const fs::path log_dir = "logs";
    fs::create_directories(log_dir);
    std::error_code ec;
    const fs::path base_abs = fs::weakly_canonical(log_dir, ec);

    const std::vector<std::string> headers = {
        "service-a", "SERVICE-A", "svc42", "a",
        "../../etc/passwd", "a/b", "..", "", "svc.log", "%2e%2e%2fetc",
    };

    std::size_t written = 0;
    std::size_t refused = 0;

    std::printf("%-20s %10s %11s\n", "header", "alphabet", "contained");
    for (const std::string& header : headers) {
        std::string name;
        const bool clean = sanitise(header, name);
        bool contained = false;
        if (clean) {
            const fs::path p = fs::weakly_canonical(log_dir / (name + ".log"), ec);
            contained = !ec && inside(base_abs, p);
        }
        if (clean && contained) ++written;
        else ++refused;
        std::printf("%-20s %10s %11s\n", header.c_str(), clean ? "yes" : "no",
                    (clean && contained) ? "yes" : "no");
    }

    std::printf("\n");
    std::printf("headers tried                    %zu\n", headers.size());
    std::printf("written to a log file            %zu\n", written);
    std::printf("refused                          %zu\n", refused);
    return 0;
}
