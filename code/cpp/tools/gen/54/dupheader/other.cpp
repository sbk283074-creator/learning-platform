#include "util.hpp"

// This file never mentions helper's name again, and it still defines it: the
// definition came in with the header.
int other() {
    return helper(2);
}
