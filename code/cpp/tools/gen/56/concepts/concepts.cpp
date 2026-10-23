#include <concepts>
#include <cstdio>
#include <string>
#include <vector>

// A concept is a named requirement that the compiler can check. The trailing
// `-> std::convertible_to<T>` is not decoration: it says the result of `a + b`
// must be usable as a `T`, which is what the caller assumes.
template <typename T>
concept Addable = requires(T a, T b) {
    { a + b } -> std::convertible_to<T>;
};

// The concept in the template parameter list.
template <Addable T>
T twice(T value) {
    return value + value;
}

// The same requirement as a requires-clause, which is what you need when the
// constraint depends on more than one parameter.
template <typename T>
    requires std::integral<T>
T triple(T value) {
    return value + value + value;
}

static_assert(Addable<int>);
static_assert(Addable<double>);
static_assert(Addable<std::string>);
static_assert(!Addable<std::vector<int>>);

int main() {
    std::printf("twice(21)                 = %d\n", twice(21));
    std::printf("twice(1.5)                = %.1f\n", twice(1.5));
    std::printf("triple(5)                 = %d\n", triple(5));
    std::printf("twice(std::string(\"ab\"))   = %s\n", twice(std::string("ab")).c_str());
    std::printf("Addable<std::vector<int>> = %s\n",
                Addable<std::vector<int>> ? "yes" : "no");
    return 0;
}
