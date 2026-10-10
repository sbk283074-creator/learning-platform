#include <concepts>
#include <vector>

template <typename T>
concept Addable = requires(T a, T b) {
    { a + b } -> std::convertible_to<T>;
};

template <Addable T>
T twice(T value) {
    return value + value;
}

int main() {
    std::vector<int> values{1, 2, 3};
    return twice(values);
}
