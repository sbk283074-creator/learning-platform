#include <cstdio>

#include "util.hpp"

int other();

int main() {
    std::printf("helper(1) = %d\n", helper(1));
    std::printf("other() = %d\n", other());
    return 0;
}
