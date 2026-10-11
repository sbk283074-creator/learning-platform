// The check that looks right because the variable is named `length`.
//
// A message is a sequence of length-prefixed fields packed into one buffer. Each
// field is `[4-byte length][body]`. The reader for field i has a number to
// compare the length against, and there are two of them in scope: the size of
// the whole buffer, and the number of bytes that remain after the fields already
// read. Both are sizes. Only one of them bounds the read.
//
// When the check is against the whole buffer, a field that declares more than
// remains passes, and the body read walks into the next field and then off the
// end. The block counts, for each field, how many bytes the correct check refuses
// and how many bytes the wrong check reads anyway -- so the defect is a number
// before it is a crash.
#include <cstddef>
#include <cstdio>

namespace {
constexpr std::size_t BUFFER = 32;
constexpr std::size_t PREFIX = 4;

// The wrong check: is the length too big for the buffer?
bool fits_buffer(std::size_t declared) {
    return declared <= BUFFER;
}

// The right check: is the length bigger than what is left?
bool fits_remaining(std::size_t declared, std::size_t remaining) {
    return declared <= remaining;
}

// How much of the buffer is left after `cursor` bytes have been consumed. Once
// the cursor is past the end there is nothing left, and saying so is the whole
// point -- a plain subtraction would wrap.
std::size_t remaining_of(std::size_t cursor) {
    return cursor < BUFFER ? BUFFER - cursor : 0;
}

std::size_t overrun(std::size_t declared, std::size_t remaining) {
    return declared > remaining ? declared - remaining : 0;
}
}  // namespace

int main() {
    // Five fields. The first three tile the buffer honestly; the last two
    // declare more than is left, which is what a malformed message looks like.
    const std::size_t declared[] = {4, 4, 4, 12, 20};
    const std::size_t n = sizeof(declared) / sizeof(declared[0]);

    std::printf("a %zu-byte buffer holding %zu length-prefixed fields\n\n",
                BUFFER, n);
    std::printf("%6s %9s %10s %11s %11s %9s\n", "field", "declared",
                "remaining", "by buffer", "by remain", "overrun");

    std::size_t cursor = 0;
    long long passed_buffer_only = 0;
    long long passed_both = 0;
    long long total_overrun = 0;
    for (std::size_t i = 0; i < n; ++i) {
        const std::size_t remaining = remaining_of(cursor);
        const bool by_buffer = fits_buffer(declared[i]);
        const bool by_remaining = fits_remaining(declared[i], remaining);
        const std::size_t over = overrun(declared[i], remaining);
        if (by_buffer) ++passed_buffer_only;
        if (by_buffer && by_remaining) ++passed_both;
        total_overrun += static_cast<long long>(over);
        std::printf("%6zu %9zu %10zu %11s %11s %9zu\n", i, declared[i], remaining,
                    by_buffer ? "accept" : "reject",
                    by_remaining ? "accept" : "reject", over);
        // Advance past this field, whether or not it was acceptable: the reader
        // that gets this wrong is the reader this block is about.
        cursor += PREFIX + declared[i];
    }

    std::printf("\nthe buffer-size check accepted %lld of the %zu fields\n",
                passed_buffer_only, n);
    std::printf("the remaining-bytes check accepted %lld\n", passed_both);
    std::printf("the buffer-size check alone would read %lld bytes past the end\n",
                total_overrun);
    std::printf("the two checks agree on every field: %s\n",
                passed_buffer_only == passed_both ? "yes" : "no");
    std::printf("the correct check is on the bytes that remain, not the buffer: %s\n",
                passed_buffer_only > passed_both && total_overrun > 0 ? "yes" : "no");
    std::printf("both variables are named `length` and only one is the bound: %s\n",
                passed_buffer_only != passed_both ? "yes" : "no");
}
