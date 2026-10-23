#ifndef SHAPES_HPP
#define SHAPES_HPP

namespace geo {

// Three functions, one name. The parameter list is what tells them apart, and
// the compiler has to encode that difference somewhere the linker can see,
// because a linker knows nothing about types.
int area(int side);
int area(int width, int height);
double area(double radius);

struct Point {
    int x;
    int y;
};

int manhattan(const Point &point);

}  // namespace geo

#endif
