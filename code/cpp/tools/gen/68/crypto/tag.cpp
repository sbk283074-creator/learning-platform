// Chapter 68 -- crypto/tag.cpp
//
// An integrity tag has one job: if the message changed, the tag must change.
// The question a tag has to answer is not "is the arithmetic right" but "how
// many changes does it fail to notice", and that number is the security of the
// tag.
//
// Two edit classes. The first changes one byte, which any tag notices. The
// second changes two bytes by equal and opposite amounts, which leaves the
// total alone -- and that is the whole of the attack.
//
// Nothing here is random, so the counts are fixed.
#include <cstddef>
#include <cstdint>
#include <cstdio>
#include <vector>

namespace {

constexpr std::size_t MESSAGE = 64;

// A 16-bit additive checksum: the classic thing people write first.
std::uint16_t sum16(const std::vector<unsigned char>& m) {
    std::uint16_t s = 0;
    for (unsigned char c : m) s = static_cast<std::uint16_t>(s + c);
    return s;
}

// A 64-bit mixing function, so the output is as wide as the state.
std::uint64_t mix64(const std::vector<unsigned char>& m) {
    std::uint64_t h = 1469598103934665603ULL;
    for (unsigned char c : m) {
        h ^= c;
        h *= 1099511628211ULL;
    }
    return h;
}

}  // namespace

int main() {
    std::vector<unsigned char> message(MESSAGE);
    for (std::size_t i = 0; i < MESSAGE; ++i) {
        message[i] = static_cast<unsigned char>(7 * i + 13);
    }
    const std::uint16_t base16 = sum16(message);
    const std::uint64_t base64 = mix64(message);

    // One byte up by one.
    std::size_t singles = 0, single16 = 0, single64 = 0;
    for (std::size_t i = 0; i < MESSAGE; ++i) {
        std::vector<unsigned char> m = message;
        m[i] = static_cast<unsigned char>(m[i] + 1);
        ++singles;
        if (sum16(m) == base16) ++single16;
        if (mix64(m) == base64) ++single64;
    }

    // One byte up by one, another down by one: the total is unchanged.
    std::size_t pairs = 0, pair16 = 0, pair64 = 0;
    for (std::size_t i = 0; i < MESSAGE; ++i) {
        for (std::size_t j = 0; j < MESSAGE; ++j) {
            if (i == j) continue;
            std::vector<unsigned char> m = message;
            m[i] = static_cast<unsigned char>(m[i] + 1);
            m[j] = static_cast<unsigned char>(m[j] - 1);
            ++pairs;
            if (sum16(m) == base16) ++pair16;
            if (mix64(m) == base64) ++pair64;
        }
    }

    std::printf("message bytes   %zu\n\n", MESSAGE);
    std::printf("%-30s %7s %9s %9s\n", "edit", "edits", "16-bit", "64-bit");
    std::printf("%-30s %7zu %9zu %9zu\n", "one byte up by one", singles, single16, single64);
    std::printf("%-30s %7zu %9zu %9zu\n", "one up by one, one down by one", pairs, pair16, pair64);
    std::printf("\n");
    std::printf("tag width   values\n");
    std::printf("16-bit       65536\n");
    std::printf("64-bit        2^64\n");
    std::printf("\n");
    std::printf("the 16-bit tag cannot tell %zu of the %zu two-byte\n", pair16, pairs);
    std::printf("edits apart from the original\n");
    return 0;
}
