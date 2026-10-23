#include <cstdio>

// And this file claims it too. Both compile; only the linker can see the clash.
int main() {
    std::printf("started in two.cpp\n");
    return 0;
}
