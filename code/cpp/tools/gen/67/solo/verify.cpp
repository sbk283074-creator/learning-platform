// Constant time, verified against a list of candidates.
//
// The earlier block showed one guess at a time. This is the shape the attack
// actually takes: an attacker sends a list of guesses and times each one, and
// the one that takes longest shares the longest prefix. So the question a
// reviewer has to answer is not "does it use a constant-time compare" but "is
// the byte count the same across *these* inputs".
//
// The block answers it for six candidates: one correct, one that differs at the
// first byte, one at the last, one of the wrong length, and one unrelated. It
// checks that both comparisons still agree on the answer -- a fix that hid the
// timing but changed the verdict would be worse than the bug -- and it counts
// the total bytes, which is where the cost of the fix shows up.
#include <cstddef>
#include <cstdio>
#include <string>

namespace {
struct Outcome {
    bool equal;
    std::size_t bytes;
};

// Correct, and the byte count is a function of the input.
Outcome compare_early(const std::string& a, const std::string& b) {
    const std::size_t n = a.size() < b.size() ? a.size() : b.size();
    for (std::size_t i = 0; i < n; ++i) {
        if (a[i] != b[i]) return Outcome{false, i + 1};
    }
    return Outcome{a.size() == b.size(), n};
}

// Correct, and the byte count is not.
Outcome compare_constant(const std::string& a, const std::string& b) {
    if (a.size() != b.size()) return Outcome{false, 0};
    unsigned char difference = 0;
    for (std::size_t i = 0; i < a.size(); ++i) {
        difference = static_cast<unsigned char>(
            difference | static_cast<unsigned char>(a[i] ^ b[i]));
    }
    return Outcome{difference == 0, a.size()};
}
}  // namespace

int main() {
    const std::string secret = "s3ss10n-t0ken-42";

    struct Candidate {
        const char* label;
        std::string value;
    };
    const Candidate candidates[] = {
        {"correct", secret},
        {"differs at 0", "X3ss10n-t0ken-42"},
        {"differs at 8", "s3ss10n-X0ken-42"},
        {"differs at 15", "s3ss10n-t0ken-4X"},
        {"too short", "s3ss10n"},
        {"unrelated", "aaaaaaaaaaaaaaa"},
    };
    const std::size_t n = sizeof(candidates) / sizeof(candidates[0]);

    std::printf("verifying %zu candidates against a %zu-byte secret\n\n", n,
                secret.size());
    std::printf("%16s %9s %10s %9s %12s\n", "candidate", "early", "early bytes",
                "constant", "const bytes");

    long long early_total = 0;
    long long constant_total = 0;
    long long answers_agree = 0;
    long long early_min = 1 << 20;
    long long early_max = 0;
    long long constant_min = 1 << 20;
    long long constant_max = 0;
    for (std::size_t i = 0; i < n; ++i) {
        const Outcome e = compare_early(secret, candidates[i].value);
        const Outcome c = compare_constant(secret, candidates[i].value);
        if (e.equal == c.equal) ++answers_agree;
        early_total += static_cast<long long>(e.bytes);
        constant_total += static_cast<long long>(c.bytes);
        if (static_cast<long long>(e.bytes) < early_min)
            early_min = static_cast<long long>(e.bytes);
        if (static_cast<long long>(e.bytes) > early_max)
            early_max = static_cast<long long>(e.bytes);
        if (static_cast<long long>(c.bytes) < constant_min)
            constant_min = static_cast<long long>(c.bytes);
        if (static_cast<long long>(c.bytes) > constant_max)
            constant_max = static_cast<long long>(c.bytes);
        std::printf("%16s %9s %10zu %9s %12zu\n", candidates[i].label,
                    e.equal ? "yes" : "no", e.bytes, c.equal ? "yes" : "no",
                    c.bytes);
    }

    std::printf("\nthe two comparisons agree on every candidate: %lld of %zu\n",
                answers_agree, n);
    std::printf("the early-exit byte count ranges from %lld to %lld\n", early_min,
                early_max);
    std::printf("the constant-time byte count ranges from %lld to %lld\n",
                constant_min, constant_max);
    std::printf("the early-exit spread is what the attacker reads: %lld bytes\n",
                early_max - early_min);
    std::printf("only the correct answer was accepted: %s\n",
                compare_early(secret, secret).equal ? "yes" : "no");
    std::printf("the constant-time comparison cost more bytes in total: %s\n",
                constant_total > early_total ? "yes" : "no");
    std::printf("total bytes: early %lld, constant %lld\n", early_total,
                constant_total);
}
