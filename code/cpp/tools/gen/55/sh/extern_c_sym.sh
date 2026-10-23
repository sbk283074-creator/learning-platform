cat > greet.cpp <<'EOF'
#include <cstdio>

// C linkage: the compiler writes the name exactly as spelled.
extern "C" void greet(const char *who) {
    std::printf("hello, %s\n", who);
}

// C++ linkage, same signature, different symbol.
void greet(const char *who, int times) {
    for (int i = 0; i < times; ++i) {
        std::printf("hello, %s\n", who);
    }
}
EOF

clang++ -std=c++17 -Wall -Wextra -Werror -c -o greet.o greet.cpp

nm -g greet.o | awk 'NF >= 2 { print $(NF-1), $NF }' | sort
