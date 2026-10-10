# Two C libraries, each with an `init`. C has no namespaces and no overloading,
# so both names are `_init` and there is nothing for the linker to tell apart.
cat > first.c <<'EOF'
int init(void) {
    return 1;
}
EOF

cat > second.c <<'EOF'
int init(void) {
    return 2;
}
EOF

cat > main.c <<'EOF'
int init(void);

int main(void) {
    return init();
}
EOF

clang -std=c17 -Wall -Wextra -c first.c -o first.o
clang -std=c17 -Wall -Wextra -c second.c -o second.o
clang -std=c17 -Wall -Wextra -c main.c -o main.o

echo "what each library defines:"
nm -g first.o second.o | awk 'NF >= 2 { print $(NF-1), $NF }' | grep init

if clang -o prog main.o first.o second.o >/dev/null 2>&1; then
    echo "the link succeeded"
else
    echo "the link failed: one namespace, two libraries, one name"
fi
