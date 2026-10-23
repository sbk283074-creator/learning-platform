// A consteval function may only be called during compilation, so passing it a
// value the compiler cannot know is not a warning: the program has no meaning.
consteval int square(int n) { return n * n; }

int main() {
    int n = 9;
    return square(n);
}
