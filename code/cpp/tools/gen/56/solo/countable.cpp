#include <concepts>
#include <cstddef>
#include <cstdio>
#include <string>
#include <vector>

// A concept is written in terms of what the code needs, not what the type is.
// This one asks for two things and says nothing about how they are provided.
template <typename T>
concept Countable = requires(const T &value) {
    value.size();
    typename T::value_type;
};

template <Countable T>
std::size_t how_many(const T &value) {
    return value.size();
}

static_assert(Countable<std::string>, "a string knows its size");
static_assert(Countable<std::vector<int>>, "and so does a vector");
static_assert(!Countable<int>, "an int does not");

int main() {
    const std::string greeting = "hello";
    const std::vector<int> numbers{1, 2, 3};

    std::printf("how_many(greeting) = %zu\n", how_many(greeting));
    std::printf("how_many(numbers)  = %zu\n", how_many(numbers));
    std::printf("Countable<int>     = %s\n", Countable<int> ? "yes" : "no");
    return 0;
}
