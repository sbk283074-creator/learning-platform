# A vtable is only written out when a class is actually instantiated, so the
# listing needs something that uses the classes.
cat > shape.cpp <<'EOF'
struct Shape {
    virtual int area() const { return 0; }
    virtual ~Shape() = default;
};

struct Circle : Shape {
    int radius;
    int area() const override { return 3 * radius * radius; }
};

Circle make_circle(int radius) {
    Circle circle;
    circle.radius = radius;
    return circle;
}
EOF

clang++ -std=c++17 -Wall -Wextra -Werror -c -o shape.o shape.cpp

# S is a symbol in a data section: the table itself, not code.
echo "the tables the compiler emitted:"
nm -g shape.o | awk 'NF >= 2 { print $(NF-1), $NF }' \
    | grep -E '__ZTV|__ZTI|__ZTS' | c++filt | sort

# Demangling hides these three behind one name, so they are shown raw.
echo "Circle's destructors, before demangling:"
nm -g shape.o | awk 'NF >= 2 { print $(NF-1), $NF }' | grep '__ZN6CircleD' | sort
