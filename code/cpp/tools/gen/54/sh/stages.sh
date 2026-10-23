cat > greet.cpp <<'EOF'
#include <cstdio>

#define GREETING "hello from the toolchain"

int square(int x) { return x * x; }

int main() {
    std::printf("%s: %d\n", GREETING, square(7));
    return 0;
}
EOF

echo "1. preprocess   clang++ -E    text in, text out"
if clang++ -std=c++17 -E -P greet.cpp | grep -qE 'GREETING|#include'; then
    echo "   the GREETING token or an #include line survived: something was not expanded"
else
    echo "   every #include line is gone and GREETING is replaced by its string"
fi

echo "2. compile      clang++ -S    C++ in, assembly out"
clang++ -std=c++17 -S -o greet.s greet.cpp
if grep -q 'square' greet.s; then
    echo "   greet.s still names square: the function became an instruction sequence"
fi

echo "3. assemble     clang++ -c    assembly in, object out"
clang++ -std=c++17 -c -o greet.o greet.cpp
if nm -gu greet.o | grep -q '_printf'; then
    echo "   greet.o still needs _printf, so it is not a program until something links it"
fi

echo "4. link         clang++ -o greet greet.o"
clang++ -std=c++17 -o greet greet.o
./greet
