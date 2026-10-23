cat > first.cpp <<'EOF'
#include <concepts>

template <typename T>
concept Addable = requires(T a, T b) {
    { a + b } -> std::convertible_to<T>;
};

template <Addable T>
T twice(T value) {
    return value + value;
}

struct Widget {};

int main() {
    Widget widget;
    return twice(widget);
}
EOF

out=$(clang++ -std=c++20 -Wall -Wextra -c first.cpp -o first.o 2>&1 || true)

echo "errors: $(printf '%s\n' "$out" | grep -c 'error:')"
echo "notes:  $(printf '%s\n' "$out" | grep -c 'note:')"

# The requirement the compiler names, which is the line to read first.
echo "the requirement named:"
printf '%s\n' "$out" | grep -m1 'does not satisfy' | sed 's/.*note: //'
