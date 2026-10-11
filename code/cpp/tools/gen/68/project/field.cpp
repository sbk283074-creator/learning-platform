// Chapter 68 -- the listing the hardening shell block builds.
//
// A fixed-size field and a length that arrives from outside. The length is the
// only thing that decides how much is written, and nothing checks it.
#include <cstddef>
#include <cstdio>
#include <cstdlib>
#include <cstring>

__attribute__((noinline)) int copy_field(const char* src, std::size_t n) {
    char field[8];
    std::memcpy(field, src, n);
    return static_cast<unsigned char>(field[0]);
}

int main(int argc, char** argv) {
    const std::size_t n =
        argc > 1 ? static_cast<std::size_t>(std::atoi(argv[1])) : std::size_t{8};
    const char src[] = "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA";
    std::fprintf(stderr, "copying %zu bytes into an 8-byte field\n", n);
    std::fflush(stderr);
    return copy_field(src, n) == 0 ? 1 : 0;
}
