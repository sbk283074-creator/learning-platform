#include <cstdio>

// The old name, still working, now marked. This is the cheapest way to tell
// every caller at once: they keep compiling, and the ones that still use it say
// so in the build log until somebody fixes them.
[[deprecated("use scale_v2 instead")]] int scale_v1(int value) {
    return value * 2;
}

int scale_v2(int value) { return value * 3; }

int main() {
    std::printf("%d\n", scale_v1(21));
    return 0;
}
