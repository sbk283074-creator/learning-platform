#ifndef UTIL_HPP
#define UTIL_HPP

// NOT inline. Every translation unit that includes this header gets its own
// definition of helper, and the linker has no way to choose between them.
int helper(int x) {
    return x + 1;
}

#endif
