#include <cstdio>
#include <vector>

// An inheritance hierarchy, which is what most people reach for first.
struct Shape {
    virtual ~Shape() = default;
    virtual int area() const { return 0; }
    virtual const char *name() const { return "shape"; }
};

struct Square : Shape {
    int side = 0;
    int area() const override { return side * side; }
    const char *name() const override { return "square"; }
};

struct Rectangle : Shape {
    int width = 0;
    int height = 0;
    int area() const override { return width * height; }
    const char *name() const override { return "rectangle"; }
};

void describe(const Shape &shape) {
    std::printf("by reference: %s has area %d\n", shape.name(), shape.area());
}

// The same function, taking the shape by value. The parameter has room for a
// Shape and nothing more, so a Square or a Rectangle passed here has its
// derived part cut off -- sliced -- and only the base survives.
void describe_by_value(Shape shape) {
    std::printf("by value:     %s has area %d\n", shape.name(), shape.area());
}

int main() {
    Square square;
    square.side = 4;

    describe(square);
    describe_by_value(square);

    // The same mistake in a container. A vector<Shape> holds Shapes, so every
    // push_back of a derived object copies only the base part.
    std::vector<Shape> shapes;
    shapes.push_back(square);
    std::printf("in the vector: %s has area %d\n",
                shapes[0].name(), shapes[0].area());

    // A container of pointers keeps the derived objects intact -- which is why
    // polymorphism and value containers do not mix.
    std::vector<Shape *> pointers;
    pointers.push_back(&square);
    std::printf("as a pointer:  %s has area %d\n",
                pointers[0]->name(), pointers[0]->area());
    return 0;
}
