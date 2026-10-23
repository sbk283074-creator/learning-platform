// Chapter 68 -- pitfall/deep.cpp
//
// The same parser with the cap removed, driven by an input the sender chose.
// Nothing here is a memory bug in the usual sense: every index is in range,
// every read is legal. The resource that runs out is the stack.
#include <cstddef>
#include <cstdio>
#include <string>

namespace {

long depth_of(const std::string& in, std::size_t i) {
    if (i >= in.size() || in[i] != '[') return 0;
    return 1 + depth_of(in, i + 1);
}

}  // namespace

int main() {
    const std::size_t depth = 20000000;
    std::fprintf(stderr, "recursing once per byte of input, with no cap\n");
    std::fflush(stderr);
    const std::string in(depth, '[');
    std::printf("depth %ld\n", depth_of(in, 0));
    return 0;
}
