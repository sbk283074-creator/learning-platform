#include <cstdio>
#include <memory>
#include <vector>

struct Shape {
    virtual ~Shape() = default;
    virtual int area() const = 0;
    virtual const char *name() const = 0;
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

int main() {
    // A container of unique_ptr is the fix for the slicing in the listing above.
    // The vector holds pointers, so the derived part is not cut off, and the
    // ownership is still automatic -- the shapes are destroyed when the vector
    // is.
    std::vector<std::unique_ptr<Shape>> shapes;

    auto square = std::make_unique<Square>();
    square->side = 4;
    shapes.push_back(std::move(square));

    auto rectangle = std::make_unique<Rectangle>();
    rectangle->width = 3;
    rectangle->height = 5;
    shapes.push_back(std::move(rectangle));

    int total = 0;
    for (const auto &shape : shapes) {
        std::printf("%-10s area %d\n", shape->name(), shape->area());
        total += shape->area();
    }
    std::printf("total area %d\n", total);
    return 0;
}
