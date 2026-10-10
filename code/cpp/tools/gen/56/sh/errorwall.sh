cat > wall.cpp <<'EOF'
#include <vector>

// Three layers of template, each calling the next. Only the innermost one is
// actually wrong, and the reader has to find that out from the output.
template <typename T>
T inner(const T &value) {
    return value + value;
}

template <typename T>
T middle(const T &value) {
    return inner(value);
}

template <typename T>
T outer(const T &value) {
    return middle(value);
}

int main() {
    std::vector<int> values{1, 2, 3};
    outer(values);
    return 0;
}
EOF

# The whole output, counted rather than read. A "wall of errors" is almost always
# one error and a long chain of notes explaining where it came from.
out=$(clang++ -std=c++20 -Wall -Wextra -c wall.cpp -o wall.o 2>&1 || true)

echo "lines of output: $(printf '%s\n' "$out" | wc -l | tr -d ' ')"
echo "errors:          $(printf '%s\n' "$out" | grep -c 'error:')"
echo "notes:           $(printf '%s\n' "$out" | grep -c 'note:')"

echo "the first error, with file and column stripped:"
printf '%s\n' "$out" | grep -m1 'error:' | sed 's/.*error: //'
