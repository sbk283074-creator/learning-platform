// Chapter 68 -- parse/nesting.cpp
//
// The input is a run of `[` followed by the same number of `]`. A recursive
// descent parser uses one stack frame per open bracket, so the *depth* of the
// input -- which the sender chooses -- sets how much stack the parser uses.
//
// The block measures the exchange rate: bytes sent in, frames used up.
#include <cstddef>
#include <cstdio>
#include <string>

namespace {

constexpr std::size_t CAP = 256;

// Index just past the group starting at `i`, or npos if malformed.
// `frames` counts every call that got past the first check.
std::size_t parse(const std::string& in, std::size_t i, std::size_t& frames) {
    if (i >= in.size() || in[i] != '[') return std::string::npos;
    if (frames >= CAP) return std::string::npos;  // the cap, and nothing else
    ++frames;
    std::size_t j = i + 1;
    while (j < in.size() && in[j] == '[') {
        j = parse(in, j, frames);
        if (j == std::string::npos) return std::string::npos;
    }
    if (j >= in.size() || in[j] != ']') return std::string::npos;
    return j + 1;
}

std::string nested(std::size_t depth) {
    std::string s;
    s.append(depth, '[');
    s.append(depth, ']');
    return s;
}

}  // namespace

int main() {
    const std::size_t depths[] = {1, 10, 100, 256, 257, 1024, 65536};

    std::printf("cap: %zu frames\n\n", CAP);
    std::printf("%12s %12s %10s   %s\n", "depth asked", "bytes sent", "frames used", "verdict");
    for (std::size_t d : depths) {
        const std::string in = nested(d);
        std::size_t frames = 0;
        const std::size_t end = parse(in, 0, frames);
        const bool whole = (end == in.size());
        std::printf("%12zu %12zu %10zu   %s\n", d, in.size(), frames,
                    whole ? "accepted" : "refused");
    }

    std::printf("\nframes used equals the number of '[' in the input\n");
    return 0;
}
