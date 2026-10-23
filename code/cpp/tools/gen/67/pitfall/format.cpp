// The bug the compiler refuses to write for you.
//
// `printf(argv[1])` reads like "print what the user typed". It is a format
// string vulnerability: the argument is not data, it is a *format*, so the user
// controls how many arguments are popped off the stack and -- with `%n` -- where
// a count gets written. This is not a bug you can find by running the program,
// because the program does exactly what you told it to.
//
// The compiler knows. `-Wformat-security` is part of `-Wall`, and it says so.
// This block is a `warn` block: the diagnostic is real, and it is not fatal
// unless you make it fatal, which is the reason `-Werror` is in this book's
// compile line and not merely in its prose.
#include <cstdio>

int main(int argc, char** argv) {
    if (argc > 1) std::printf(argv[1]);
    return 0;
}
