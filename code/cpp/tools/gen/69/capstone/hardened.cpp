// Chapter 69 -- capstone/hardened.cpp
//
// The last measurement in the book is the whole of Part XI in one program.
//
// A framed stream arrives: a type byte, a two-byte length, then that many bytes
// of payload. Two parsers read it. One believes every header; the other applies
// the four checks the security part argued for, and stops the stream at the
// first one that fails -- which is what a real service does when a client
// exceeds its allowance.
//
// Five streams, each built to trip a different check. Neither parser is timed,
// and the streams are fixed, so the counts are the same on every machine.
#include <cstddef>
#include <cstdint>
#include <cstdio>
#include <vector>

namespace {

constexpr unsigned DEFINED = 4;          // the types that have a handler
constexpr std::size_t FRAME_CAP = 32;    // how many frames one stream may carry
constexpr std::size_t BYTE_CAP = 4096;   // how many payload bytes in total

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

struct Report {
    std::size_t accepted = 0;
    std::size_t type_bad = 0;
    std::size_t length_past = 0;
    std::size_t frame_budget = 0;
    std::size_t byte_budget = 0;
    std::size_t past_the_end = 0;
};

const char* stopped_by(const Report& r) {
    if (r.type_bad) return "type not in the table";
    if (r.length_past) return "length past the end";
    if (r.frame_budget) return "frame budget";
    if (r.byte_budget) return "byte budget";
    return "the end of the stream";
}

// Every header is believed. The parser advances by three plus the declared
// length, and the declared length is a number the sender chose.
Report parse_unguarded(const std::vector<unsigned char>& s) {
    Report r;
    std::size_t i = 0;
    while (i + 3 <= s.size()) {
        const std::size_t len = (static_cast<std::size_t>(s[i + 1]) << 8) | s[i + 2];
        ++r.accepted;
        const std::size_t next = i + 3 + len;
        if (next > s.size()) r.past_the_end += next - s.size();
        i = next;
    }
    return r;
}

// The same walk with four checks. The first one that fails stops the stream.
Report parse_checked(const std::vector<unsigned char>& s) {
    Report r;
    std::size_t i = 0;
    std::size_t payload = 0;
    std::size_t frames = 0;

    while (i + 3 <= s.size()) {
        const unsigned type = s[i];
        const std::size_t len = (static_cast<std::size_t>(s[i + 1]) << 8) | s[i + 2];
        const std::size_t remaining = s.size() - i - 3;

        if (type >= DEFINED) {          // (1) the type names a handler
            ++r.type_bad;
            return r;
        }
        if (len > remaining) {          // (2) the payload arrived
            ++r.length_past;
            return r;
        }
        if (frames >= FRAME_CAP) {      // (3) the frame allowance
            ++r.frame_budget;
            return r;
        }
        if (payload + len > BYTE_CAP) { // (4) the payload allowance
            ++r.byte_budget;
            return r;
        }

        ++r.accepted;
        ++frames;
        payload += len;
        i += 3 + len;
    }
    return r;
}

void push_frame(std::vector<unsigned char>& s, unsigned type, std::size_t len,
                bool payload, Rng& rng) {
    s.push_back(static_cast<unsigned char>(type));
    s.push_back(static_cast<unsigned char>((len >> 8) & 0xFF));
    s.push_back(static_cast<unsigned char>(len & 0xFF));
    if (payload) {
        for (std::size_t k = 0; k < len; ++k) {
            s.push_back(static_cast<unsigned char>(rng.next() & 0xFFu));
        }
    }
}

std::vector<unsigned char> stream_well_formed() {
    Rng rng(0x1111ULL);
    std::vector<unsigned char> s;
    for (unsigned f = 0; f < 24; ++f) push_frame(s, f % DEFINED, 8, true, rng);
    return s;
}

std::vector<unsigned char> stream_bad_type() {
    Rng rng(0x2222ULL);
    std::vector<unsigned char> s;
    for (unsigned f = 0; f < 6; ++f) push_frame(s, f % DEFINED, 8, true, rng);
    push_frame(s, 7, 8, true, rng);              // type 7 has no handler
    for (unsigned f = 0; f < 4; ++f) push_frame(s, f % DEFINED, 8, true, rng);
    return s;
}

std::vector<unsigned char> stream_short_payload() {
    Rng rng(0x3333ULL);
    std::vector<unsigned char> s;
    for (unsigned f = 0; f < 7; ++f) push_frame(s, f % DEFINED, 8, true, rng);
    push_frame(s, 0, 4000, false, rng);          // declares 4000, carries none
    return s;
}

std::vector<unsigned char> stream_too_many() {
    Rng rng(0x4444ULL);
    std::vector<unsigned char> s;
    for (unsigned f = 0; f < 40; ++f) push_frame(s, f % DEFINED, 4, true, rng);
    return s;
}

std::vector<unsigned char> stream_too_much() {
    Rng rng(0x5555ULL);
    std::vector<unsigned char> s;
    for (unsigned f = 0; f < 20; ++f) push_frame(s, f % DEFINED, 300, true, rng);
    return s;
}

struct Row {
    const char* name;
    std::vector<unsigned char> bytes;
};

}  // namespace

int main() {
    const std::vector<Row> rows = {
        {"well-formed", stream_well_formed()},
        {"a type with no handler", stream_bad_type()},
        {"a length longer than the payload", stream_short_payload()},
        {"more frames than the allowance", stream_too_many()},
        {"more payload than the allowance", stream_too_much()},
    };

    std::printf("guarded: the first check that fails stops the stream\n\n");
    std::printf("%-34s %8s   %s\n", "stream", "accepted", "stopped by");
    for (const Row& row : rows) {
        const Report r = parse_checked(row.bytes);
        std::printf("%-34s %8zu   %s\n", row.name, r.accepted, stopped_by(r));
    }

    std::printf("\nunguarded: every header is believed\n\n");
    std::printf("%-34s %8s   %s\n", "stream", "accepted", "bytes past the end");
    for (const Row& row : rows) {
        const Report r = parse_unguarded(row.bytes);
        std::printf("%-34s %8zu   %zu\n", row.name, r.accepted, r.past_the_end);
    }
    return 0;
}
