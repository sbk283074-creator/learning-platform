#include <cstdio>

// False on every target this book uses, and the compiler refuses the file
// rather than the program refusing at run time. That is the trade static_assert
// makes: a broken assumption stops the build instead of the user.
static_assert(sizeof(int) == 8, "int is not eight bytes on this target");

int main() {
    std::printf("this line is never compiled\n");
    return 0;
}
