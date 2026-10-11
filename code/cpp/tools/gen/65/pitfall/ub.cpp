// A benchmark whose inner loop has signed overflow in it. The compiler is
// entitled to assume that never happens, so the loop it optimises is not the
// loop that was written -- and a measurement of it is a measurement of nothing.
#include <cstddef>
#include <cstdio>
#include <vector>

namespace {
int checksum(const std::vector<int>& v) {
    int total = 0;
    for (int value : v) total = total * 31 + value;
    return total;
}
}  // namespace

int main() {
    std::vector<int> v(1000);
    for (std::size_t i = 0; i < v.size(); ++i) v[i] = static_cast<int>(i) + 1;

    std::printf("checksumming %zu values with a 32-bit accumulator\n", v.size());
    std::printf("the accumulator overflows after a few dozen values\n");
    std::fflush(stdout);
    std::printf("checksum: %d\n", checksum(v));
}
