#include "square.hpp"

// This is the only definition of square in the program. Delete it and every
// file still compiles -- the failure arrives at the link, and it names the
// function, square(int), rather than this file. Exercise 3 prints the message.
int square(int x) {
    return x * x;
}
