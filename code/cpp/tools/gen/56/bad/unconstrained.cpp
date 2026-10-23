#include <cstdio>

// No constraint. The signature accepts anything, so the mistake is found inside
// the body -- and here it is not even an error, because a variadic function
// takes whatever it is given and printf does not check the format string
// against the template's parameter pack.
template <typename... Values>
void print_ints(const Values &...values) {
    ((std::printf("%d ", values)), ...);
    std::printf("\n");
}

int main() {
    print_ints("hello");
    return 0;
}
