// A canary, and the one byte that makes it work.
//
// The previous block put a flag next to a buffer and let one byte of overflow
// reach it. The standard mitigation is to put a *known value* between the buffer
// and the return address, and check it before returning. This block builds that
// and then asks the two questions a mitigation has to answer: what does it
// catch, and what does it not.
//
// The answer to the second is the reason the canary's low byte is zero. A string
// overflow copies until it finds a NUL, so it must deposit a zero *somewhere* in
// the canary -- and the canary's own low byte is already zero, so either the copy
// stops at that byte and changes nothing beyond it, or it writes a non-zero byte
// there and the canary no longer matches. Either way the check fires.
//
// An attacker who is not copying a string has no such constraint, and one who
// knows the canary can simply write it back. The block counts both.
#include <cstddef>
#include <cstdio>

namespace {
constexpr std::size_t BUF = 8;
constexpr std::size_t CANARY_BYTES = 8;
constexpr std::size_t RET = 8;
constexpr std::size_t TOTAL = BUF + CANARY_BYTES + RET;

// The low byte is zero, and that is not an accident of this constant.
constexpr unsigned long long CANARY = 0x0123456789ABCD00ULL;

void lay_out(unsigned char* mem) {
    for (std::size_t i = 0; i < TOTAL; ++i) mem[i] = 0;
    // Little-endian, so byte 0 of the canary is the low byte.
    for (std::size_t i = 0; i < CANARY_BYTES; ++i)
        mem[BUF + i] = static_cast<unsigned char>((CANARY >> (8 * i)) & 0xFF);
}

unsigned long long read_canary(const unsigned char* mem) {
    unsigned long long value = 0;
    for (std::size_t i = 0; i < CANARY_BYTES; ++i)
        value |= static_cast<unsigned long long>(mem[BUF + i]) << (8 * i);
    return value;
}

// A string overflow: `k` attacker bytes, then the terminator the copy must
// supply. This is `strcpy` into `buf` from a `k`-byte source.
void overflow_string(unsigned char* mem, std::size_t k) {
    for (std::size_t i = 0; i < k && BUF + i < TOTAL; ++i) mem[BUF + i] = 0x41;
    if (BUF + k < TOTAL) mem[BUF + k] = 0x00;
}

// A byte copy: no terminator, and the attacker knows the canary, so the bytes
// that land on the canary are written back afterwards.
void overflow_memcpy(unsigned char* mem, std::size_t k) {
    for (std::size_t i = 0; i < k && BUF + i < TOTAL; ++i) mem[BUF + i] = 0x41;
    for (std::size_t i = 0; i < CANARY_BYTES; ++i)
        mem[BUF + i] = static_cast<unsigned char>((CANARY >> (8 * i)) & 0xFF);
}
}  // namespace

int main() {
    const std::size_t K = 16;
    std::printf("a buffer of %zu bytes, then a %zu-byte canary, then the return "
                "address\n", BUF, CANARY_BYTES);
    std::printf("the canary is 0x%016llx; its low byte is %02llx\n\n", CANARY,
                CANARY & 0xFFULL);
    std::printf("%10s %12s %12s\n", "overflow", "string", "byte copy");

    unsigned char mem[TOTAL];
    long long caught_string = 0;
    long long caught_copy = 0;
    for (std::size_t k = 1; k <= K; ++k) {
        lay_out(mem);
        overflow_string(mem, k);
        const bool string_detected = read_canary(mem) != CANARY;
        if (string_detected) ++caught_string;

        lay_out(mem);
        overflow_memcpy(mem, k);
        const bool copy_detected = read_canary(mem) != CANARY;
        if (copy_detected) ++caught_copy;

        std::printf("%10zu %12s %12s\n", k, string_detected ? "caught" : "missed",
                    copy_detected ? "caught" : "missed");
    }

    std::printf("\nthe canary caught %lld of the %zu string overflows\n",
                caught_string, K);
    std::printf("it caught %lld of the %zu byte copies by an attacker who knows "
                "it\n", caught_copy, K);
    std::printf("the canary's low byte is zero: %s\n",
                (CANARY & 0xFFULL) == 0 ? "yes" : "no");
    std::printf("a string overflow must leave a zero inside the canary: %s\n",
                caught_string == static_cast<long long>(K) ? "yes" : "no");
    std::printf("so a canary stops the accident and not the attacker: %s\n",
                caught_string == static_cast<long long>(K) && caught_copy == 0
                    ? "yes" : "no");
}
