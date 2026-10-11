// Chapter 68 -- solo/fuzz.cpp
//
// A fuzzer is a loop that generates inputs and watches for a failure. The
// interesting number is not "did it find the bug" but "how many inputs did it
// take" -- because that number says whether the bug is in the first byte or
// behind a structure the generator has to guess.
//
// The target reports whether the parser WOULD accept a record it cannot have
// received: a declared length longer than the bytes that arrived. It does not
// perform the overrun, so the block is deterministic and does not depend on
// what happens to sit past the end of the buffer.
//
// The generator is a named PRNG, so the counts are the same on every machine.
#include <cstddef>
#include <cstdint>
#include <cstdio>
#include <vector>

namespace {

// xorshift64*. The sequence is specified, so "input number 70,123" is a fact
// about this program and not about the machine.
struct Rng {
    std::uint64_t s;
    explicit Rng(std::uint64_t seed) : s(seed) {}
    std::uint64_t next() {
        s ^= s >> 12;
        s ^= s << 25;
        s ^= s >> 27;
        return s * 2685821657736338717ULL;
    }
};

constexpr std::size_t INPUT = 8;
constexpr std::size_t BUDGET = 4000000;
constexpr std::uint64_t SEED = 0x1234567890ABCDEFULL;
constexpr std::size_t MAX_DECLARED = 64;  // the length the parser is willing to see

// `at` is where the length byte sits. The bytes that follow it are the payload.
bool would_accept_bad_record(const std::vector<unsigned char>& in, std::size_t at) {
    if (at >= in.size()) return false;
    const std::size_t declared = in[at];
    const std::size_t present = in.size() - at - 1;
    // The bug: `declared` is checked against the maximum the parser can handle
    // and never against the bytes that actually arrived.
    const bool accepted = declared <= MAX_DECLARED;
    return accepted && declared > present;
}

// The bug is in the first byte.
bool target_shallow(const std::vector<unsigned char>& in) {
    return would_accept_bad_record(in, 0);
}

// The same bug, behind a two-byte magic the generator has to guess.
bool target_magic(const std::vector<unsigned char>& in) {
    if (in.size() < 3) return false;
    if (in[0] != 'M' || in[1] != 'S') return false;
    return would_accept_bad_record(in, 2);
}

using Target = bool (*)(const std::vector<unsigned char>&);

std::size_t inputs_to_first_failure(Target target, bool& found) {
    Rng rng(SEED);
    std::vector<unsigned char> in(INPUT);
    for (std::size_t n = 1; n <= BUDGET; ++n) {
        for (std::size_t i = 0; i < INPUT; ++i) {
            in[i] = static_cast<unsigned char>(rng.next() & 0xFFu);
        }
        if (target(in)) {
            found = true;
            return n;
        }
    }
    found = false;
    return BUDGET;
}

void report(const char* label, Target target) {
    bool found = false;
    const std::size_t n = inputs_to_first_failure(target, found);
    std::printf("%-34s %9zu   %s\n", label, n, found ? "found" : "not found");
}

}  // namespace

int main() {
    std::printf("input %zu bytes, budget %zu inputs per target\n\n", INPUT, BUDGET);
    std::printf("%-34s %9s   %s\n", "target", "inputs", "verdict");
    report("bug in the first byte", target_shallow);
    report("\"MS\" then the same bug", target_magic);
    std::printf("\n");
    std::printf("blind generation reaches a shallow bug almost at once\n");
    std::printf("and a structured one only after the structure is guessed\n");
    return 0;
}
