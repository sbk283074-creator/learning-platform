#include <cstdio>
#include <type_traits>
#include <utility>

// The C++11 way of saying "this overload exists only for integral types": the
// requirement is buried in the return type, where it is checked but not read.
template <typename T>
typename std::enable_if<std::is_integral<T>::value, T>::type
halve(T value) {
    return value / 2;
}

// The C++20 way: the same requirement, in the same place a reader looks.
template <typename T>
    requires std::is_integral_v<T>
T halve_v2(T value) {
    return value / 2;
}

// Detection, written once. `void_t` turns "this expression is well formed" into
// a substitution that either succeeds or fails.
template <typename T, typename = void>
struct has_halve : std::false_type {};

template <typename T>
struct has_halve<T, std::void_t<decltype(halve(std::declval<T>()))>> : std::true_type {};

static_assert(has_halve<int>::value, "the enable_if overload exists for int");
static_assert(!has_halve<double>::value, "and does not exist for double");
static_assert(has_halve<long>::value, "or for long");

int main() {
    std::printf("halve(10)    = %d\n", halve(10));
    std::printf("halve_v2(10) = %d\n", halve_v2(10));
    std::printf("halve(10L)   = %ld\n", halve(10L));
    return 0;
}
