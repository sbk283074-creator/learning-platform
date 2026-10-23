cat > shapes.cpp <<'EOF'
namespace geo {

struct Point {
    int x;
    int y;
};

int manhattan(const Point &point) {
    return point.x + point.y;
}

}  // namespace geo
EOF

clang++ -std=c++17 -Wall -Wextra -Werror -c -o shapes.o shapes.cpp

# The name derived by hand: _Z, the length of each name followed by the name,
# then R for a reference, K for const, N S_ for "the enclosing namespace".
expected='__ZN3geo9manhattanERKNS_5PointE'
actual=$(nm -g shapes.o | awk 'NF >= 2 { print $NF }' | grep manhattan)

echo "written by hand:    $expected"
echo "emitted by clang++: $actual"
if [ "$expected" = "$actual" ]; then
    echo "they match"
else
    echo "they do not match"
fi
