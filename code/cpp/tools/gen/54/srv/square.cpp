#include "square.hpp"

// This is the only definition of square in the program. Delete this line and
// the build still compiles every file -- and then fails at the link step with
// "Undefined symbols: _square".
int square(int x) {
    return x * x;
}
