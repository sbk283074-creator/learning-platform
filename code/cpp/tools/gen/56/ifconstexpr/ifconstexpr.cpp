#include <cstddef>
#include <cstdio>
#include <vector>

// `if constexpr` discards the branch it does not take, so the discarded branch
// is never instantiated. That matters when the branch could not compile for
// this type: here, only a type with a `size()` member can use the first branch,
// and the second branch is the only one that would make sense for an `int`.
template <typename T>
std::size_t size_of(const T &value) {
    if constexpr (requires { value.size(); }) {
        return value.size();
    } else {
        return sizeof(value);
    }
}

int main() {
    const int number = 42;
    const double real = 2.5;
    const std::vector<int> values{1, 2, 3};

    std::printf("int     -> %zu\n", size_of(number));
    std::printf("double  -> %zu\n", size_of(real));
    std::printf("vector  -> %zu\n", size_of(values));
    return 0;
}
