#include <cstdio>

// The new implementation, in one place.
int scale(int value, int factor) { return value * factor; }

// The old signature, kept as a forwarding function. Source that still writes
// `scale(21)` keeps working, and there is no second copy of the behaviour to
// drift away from the first -- which is the failure mode of a "compatibility
// path" that copies the old code instead of calling the new one.
int scale(int value) { return scale(value, 2); }

int main() {
    std::printf("old signature, still works: %d\n", scale(21));
    std::printf("new signature:               %d\n", scale(21, 3));
    return 0;
}
