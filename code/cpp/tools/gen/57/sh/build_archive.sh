cat > tiny.c <<'EOF'
int tiny_add(int a, int b) {
    return a + b;
}
EOF

clang -std=c17 -Wall -Wextra -Werror -c -o tiny.o tiny.c

# `ar rcs`: r replaces or appends, c creates the archive if it is absent, and s
# writes the index that lets the linker find a symbol without reading every
# member. This one command is what "building a library" means.
ar rcs libtiny.a tiny.o

echo "the archive's table of contents:"
ar t libtiny.a

echo "the symbol the archive exports:"
nm -g libtiny.a | awk 'NF >= 2 { print $(NF-1), $NF }' | grep tiny
