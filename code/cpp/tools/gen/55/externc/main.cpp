#include <cstdio>

// `extern "C"` changes one thing and one thing only: the name the compiler
// writes into the object file. It does not change the calling convention of a
// function the compiler can already see, and it does not make C++ code
// C-compatible -- it just stops the mangling, so the reference here matches the
// definition the C compiler emitted.
extern "C" int c_square(int x);

// The same body, without C linkage, for comparison. Only the symbol differs.
int cpp_square(int x) {
    return x * x;
}

int main() {
    std::printf("c_square(7)   = %d\n", c_square(7));
    std::printf("cpp_square(7) = %d\n", cpp_square(7));
    return 0;
}
