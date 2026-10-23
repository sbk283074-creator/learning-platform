// Chapter 68 -- solo/quota.cpp
//
// The smallest input an attacker can send is one byte. The amount of work the
// server does in response is the server's choice -- unless the input gets to
// declare it. This block measures the exchange rate for one such field and
// shows what a cap does to it.
#include <cstddef>
#include <cstdio>
#include <string>
#include <vector>

namespace {

constexpr std::size_t CAP = 1u << 20;  // 1 MiB of output per field

// A run-length field: digits, an `x`, then the byte to repeat. "1024xZ".
struct Decl {
    std::size_t count = 0;
    char byte = 0;
};

bool parse_decl(const std::string& s, Decl& d) {
    std::size_t i = 0;
    std::size_t count = 0;
    while (i < s.size() && s[i] >= '0' && s[i] <= '9') {
        count = count * 10 + static_cast<std::size_t>(s[i] - '0');
        ++i;
    }
    if (i == 0 || i + 1 >= s.size() || s[i] != 'x') return false;
    d.count = count;
    d.byte = s[i + 1];
    return true;
}

}  // namespace

int main() {
    const std::vector<std::string> fields = {
        "64xA",
        "1024xZ",
        "1048576xZ",
        "1048577xZ",
        "10000000xZ",
        "999999999xZ",
    };

    std::size_t accepted = 0;
    std::size_t refused = 0;
    std::size_t produced = 0;

    std::printf("cap: %zu bytes per field\n\n", CAP);
    std::printf("%-16s %8s %14s %14s   %s\n", "field", "bytes in", "declared out",
                "amplification", "at the cap");
    for (const std::string& field : fields) {
        Decl d;
        if (!parse_decl(field, d)) {
            std::printf("%-16s %8zu %14s %14s   %s\n", field.c_str(), field.size(),
                        "-", "-", "malformed");
            continue;
        }
        const std::size_t amplification = d.count / (field.size() ? field.size() : 1);
        const bool fits = d.count <= CAP;
        if (fits) {
            // Materialise it, so the count below is bytes actually written.
            std::string out;
            out.reserve(d.count);
            out.append(d.count, d.byte);
            produced += out.size();
            ++accepted;
        } else {
            ++refused;
        }
        std::printf("%-16s %8zu %14zu %14zu   %s\n", field.c_str(), field.size(),
                    d.count, amplification, fits ? "accepted" : "refused");
    }

    std::printf("\n");
    std::printf("fields tried                                     %zu\n", fields.size());
    std::printf("accepted                                         %zu\n", accepted);
    std::printf("refused by the cap                               %zu\n", refused);
    std::printf("bytes actually produced                          %zu\n", produced);
    std::printf("bytes sent, all fields together                  ");
    std::size_t sent = 0;
    for (const std::string& f : fields) sent += f.size();
    std::printf("%zu\n", sent);
    return 0;
}
