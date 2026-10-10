#include <cstdio>

// The compiler substitutes the operands and evaluates the comparison itself, so
// the note under the error is the arithmetic it performed -- not a restatement
// of the message you typed. That note is usually the faster of the two to read.
constexpr int slots = 10;
static_assert(slots * 4 == 64, "the table is not the size I expected");

int main() {
    std::printf("this line is never compiled\n");
    return 0;
}
