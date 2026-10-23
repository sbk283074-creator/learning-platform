// Chapter 68 -- pitfall/canary.cpp
//
// One function, one buffer, one copy that is four bytes too long. The copy
// itself succeeds -- there is no check during it. The check happens on the way
// out of the function, and by then the damage is already written.
#include <cstddef>
#include <cstdio>
#include <cstring>

__attribute__((noinline)) void touch(const char* src, std::size_t n) {
    char buf[8];
    std::memcpy(buf, src, n);
    std::fprintf(stderr, "copied %zu bytes into an 8-byte buffer\n", n);
    std::fflush(stderr);
}

int main() {
    const char src[] = "AAAAAAAAAAAAAAAA";
    touch(src, 12);
    std::printf("returned normally\n");
    return 0;
}
