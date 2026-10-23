# A C function, compiled by the C compiler.
cat > counter.c <<'EOF'
int counter_next(void) {
    return 7;
}
EOF
clang -std=c17 -Wall -Wextra -c -o counter.o counter.c

# The caller declares it WITHOUT extern "C" -- which is what a C header that
# forgot its __cplusplus guard looks like from the calling side.
cat > caller.cpp <<'EOF'
#include <cstdio>

int counter_next(void);

int main() {
    std::printf("%d\n", counter_next());
    return 0;
}
EOF
clang++ -std=c++17 -Wall -Wextra -c caller.cpp -o caller.o

echo "what the caller emitted:"
nm -g caller.o | awk 'NF >= 2 { print $(NF-1), $NF }' | grep counter

echo "what the library defines:"
nm -g counter.o | awk 'NF >= 2 { print $(NF-1), $NF }' | grep counter

if clang++ -o prog caller.o counter.o >/dev/null 2>&1; then
    echo "the link succeeded"
else
    echo "the link failed: the two names are not the same name"
fi
