// Chapter 68 -- Exercise 1, worked.
//
// A 16-bit message type with three defined values. The check is the only thing
// between the field and a table with three entries in it, and this counts what
// it is worth.
#include <cstddef>
#include <cstdio>

namespace {

constexpr std::size_t HANDLERS = 3;
constexpr std::size_t REACHABLE = 65536;  // every value a 16-bit field can carry

const char* const TABLE[HANDLERS] = {"PING", "DATA", "BYE"};

}  // namespace

int main() {
    std::size_t accepted = 0;
    std::size_t refused = 0;

    for (std::size_t type = 0; type < REACHABLE; ++type) {
        if (type >= HANDLERS) {
            ++refused;
            continue;
        }
        ++accepted;
        (void)TABLE[type];
    }

    const std::size_t entries_past = (REACHABLE - 1) - (HANDLERS - 1);
    const std::size_t bytes_past = entries_past * sizeof(const char*);

    std::printf("handlers defined            %zu\n", HANDLERS);
    std::printf("values a 16-bit field has   %zu\n", REACHABLE);
    std::printf("accepted by the check       %zu\n", accepted);
    std::printf("refused by the check        %zu\n", refused);
    std::printf("\n");
    std::printf("the highest type names entry %zu of a %zu-entry table:\n",
                REACHABLE - 1, HANDLERS);
    std::printf("%zu entries past the end, %zu bytes past the end\n",
                entries_past, bytes_past);
    return 0;
}
