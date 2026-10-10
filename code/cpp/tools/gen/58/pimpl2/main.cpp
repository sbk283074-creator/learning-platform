#include <cstdio>

#include "counter.hpp"

int main() {
    Counter first;
    first.increment();
    first.increment();

    // A real copy: the copy owns its own Impl, so incrementing one cannot touch
    // the other. Had the copy been the defaulted one the compiler would have
    // refused to generate, this would not compile at all.
    Counter second = first;
    second.increment();

    std::printf("first  = %d\n", first.value());
    std::printf("second = %d\n", second.value());

    Counter third;
    third = first;
    third.increment();

    std::printf("third  = %d\n", third.value());
    std::printf("first  = %d, unchanged\n", first.value());
    return 0;
}
