// Chapter 68 -- parse/tag.cpp
//
// A message type arrives as a single byte. Four values are defined. The bug is
// not that the parser can read the byte; it is that the byte is allowed to
// decide, on its own, which code runs.
//
// This block counts the decisions. The read that makes the wrong decision
// dangerous is `pitfall/tag.cpp`, which the sanitizer catches.
#include <cstddef>
#include <cstdio>

namespace {

constexpr std::size_t DEFINED = 4;      // PING, PONG, DATA, BYE
constexpr std::size_t REACHABLE = 256;  // every value one byte can carry

const char* const TABLE[DEFINED] = {"PING", "PONG", "DATA", "BYE"};

}  // namespace

int main() {
    std::size_t unchecked_accepted = 0;
    std::size_t checked_accepted = 0;
    std::size_t checked_refused = 0;

    for (std::size_t tag = 0; tag < REACHABLE; ++tag) {
        // (a) The tag is used exactly as it arrived.
        ++unchecked_accepted;

        // (b) The tag is checked against the table before it is used.
        if (tag < DEFINED) {
            ++checked_accepted;
            (void)TABLE[tag];
        } else {
            ++checked_refused;
        }
    }

    const std::size_t entry = sizeof(const char*);
    const std::size_t table_bytes = DEFINED * entry;
    const std::size_t entries_past = (REACHABLE - 1) - (DEFINED - 1);
    const std::size_t bytes_past = entries_past * entry;

    std::printf("the table holds %zu handlers and is %zu bytes\n", DEFINED, table_bytes);
    std::printf("one byte carries %zu distinct tags\n\n", REACHABLE);
    std::printf("%-20s %9s %9s\n", "", "accepted", "refused");
    std::printf("%-20s %9zu %9zu\n", "tag used unchecked", unchecked_accepted, std::size_t{0});
    std::printf("%-20s %9zu %9zu\n", "tag range-checked", checked_accepted, checked_refused);
    std::printf("\n");
    std::printf("the highest tag names entry %zu of a %zu-entry table:\n",
                REACHABLE - 1, DEFINED);
    std::printf("%zu entries past the end, %zu bytes past the end\n",
                entries_past, bytes_past);
    return 0;
}
