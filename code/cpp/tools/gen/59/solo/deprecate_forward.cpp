#include <cstdio>

// The new implementation, in one place.
int scale(int value, int factor) { return value * factor; }

// The old name: deprecated, and still forwarding. The attribute is what makes
// the compiler name every remaining call site; the forwarding is what keeps
// those call sites working while somebody gets to them.
[[deprecated("use scale(value, factor) instead")]] int scale(int value) {
    return scale(value, 2);
}

int main() {
    std::printf("%d\n", scale(21));
    return 0;
}
