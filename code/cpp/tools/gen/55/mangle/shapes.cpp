#include "shapes.hpp"

namespace geo {

int area(int side) { return side * side; }

int area(int width, int height) { return width * height; }

double area(double radius) { return 3.141592653589793 * radius * radius; }

int manhattan(const Point &point) {
    return (point.x < 0 ? -point.x : point.x) + (point.y < 0 ? -point.y : point.y);
}

}  // namespace geo
