// A timing side channel, counted.
//
// The way to steal a secret one byte at a time is not to guess it. It is to
// guess a prefix, send the guess, and *time the answer*: a comparison that stops
// at the first difference takes longer the longer the prefix it got right. After
// 256 x 16 tries the secret is known.
//
// A duration cannot go in a fence, and it does not need to: the side channel is
// the number of bytes the comparison looked at, and that is a count. The table
// below reads like a clock, and it is arithmetic.
//
// The fix is the second column. A constant-time comparison looks at every byte
// whatever the input is, so the count carries no information -- which is a claim
// you can check, and this block does. The one thing it cannot hide is the
// length, and the block says so rather than pretending otherwise.
#include <cstddef>
#include <cstdio>
#include <string>

namespace {
// The comparison everybody writes. It is correct, and it leaks: it stops at the
// first byte that differs, so the number of bytes it looks at is a function of
// how much of the guess was right.
std::size_t compare_early(const std::string& a, const std::string& b) {
    const std::size_t n = a.size() < b.size() ? a.size() : b.size();
    for (std::size_t i = 0; i < n; ++i) {
        if (a[i] != b[i]) return i + 1;   // stops here; the caller learns where
    }
    return n;
}

// The comparison a secret needs. It looks at every byte whatever the input is,
// so the count carries no information. It still answers the question -- the
// answer is the accumulator, not an early return -- and it reports the count
// through an out-parameter so the table can show the two side by side.
bool compare_constant(const std::string& a, const std::string& b,
                      std::size_t* bytes_seen) {
    *bytes_seen = 0;
    // The length is not hidden by any of this, and a comparison cannot hide it
    // either: two strings of different lengths are simply not equal.
    if (a.size() != b.size()) return false;
    unsigned char difference = 0;
    for (std::size_t i = 0; i < a.size(); ++i) {
        difference = static_cast<unsigned char>(
            difference | static_cast<unsigned char>(a[i] ^ b[i]));
    }
    *bytes_seen = a.size();
    return difference == 0;
}
}  // namespace

int main() {
    const std::string secret = "s3cr3t-p4ssw0rd!";
    const std::size_t n = secret.size();

    std::printf("a %zu-byte secret, and guesses that share a prefix with it\n\n",
                n);
    std::printf("%14s %14s %16s\n", "shared prefix", "early-exit", "constant-time");

    long long leak = 0;
    long long flat = 0;
    bool constant_is_flat = true;
    std::size_t first_constant = 0;
    for (std::size_t shared = 0; shared <= n; ++shared) {
        // A guess that agrees with the secret for `shared` bytes and then does
        // not. This is what an attacker sends.
        std::string guess = secret;
        if (shared < n) guess[shared] = static_cast<char>(secret[shared] ^ 0x01);

        const std::size_t early = compare_early(secret, guess);
        std::size_t constant = 0;
        compare_constant(secret, guess, &constant);
        if (shared == 0) first_constant = constant;
        if (constant != first_constant) constant_is_flat = false;
        leak += static_cast<long long>(early);
        flat += static_cast<long long>(constant);
        std::printf("%14zu %14zu %16zu\n", shared, early, constant);
    }

    // The two comparisons must still agree on the answer itself, or the fix
    // would have traded a leak for a wrong answer.
    std::size_t seen = 0;
    const bool agrees =
        compare_constant(secret, secret, &seen) &&
        !compare_constant(secret, "s3cr3t-p4ssw0rd?", &seen);

    std::size_t mismatch_seen = 0;
    compare_constant(secret, std::string(1, secret[0]), &mismatch_seen);

    std::printf("\nthe early-exit count rises with the shared prefix: %s\n",
                compare_early(secret, secret) >
                        compare_early(secret, std::string(1, secret[0] ^ 1) +
                                                  secret.substr(1))
                    ? "yes" : "no");
    std::printf("the constant-time count is the same for every guess of the same "
                "length: %s\n", constant_is_flat ? "yes" : "no");
    std::printf("the constant-time comparison still returns the right answer: %s\n",
                agrees ? "yes" : "no");
    std::printf("a guess of the wrong length is refused after %zu bytes: %s\n",
                mismatch_seen, mismatch_seen == 0 ? "yes" : "no");
    std::printf("so the fix hides the prefix and leaves only the length: %s\n",
                constant_is_flat && mismatch_seen == 0 ? "yes" : "no");
    std::printf("total bytes seen: early %lld, constant %lld, over %zu guesses\n",
                leak, flat, n + 1);
}
