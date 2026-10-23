#include <cstdio>
#include <memory>
#include <string>
#include <utility>
#include <vector>

struct Shape {
    virtual ~Shape() = default;
    virtual int area() const = 0;
    virtual std::string name() const = 0;
};

struct Square : Shape {
    int side = 0;
    int area() const override { return side * side; }
    std::string name() const override { return "square"; }
};

struct Rectangle : Shape {
    int width = 0;
    int height = 0;
    int area() const override { return width * height; }
    std::string name() const override { return "rectangle"; }
};

// The factory. The caller names a shape and receives a pointer to the base; the
// concrete type is decided in this function and nowhere else, which is what lets
// the set of shapes grow without a single caller changing.
std::unique_ptr<Shape> make_shape(const std::string &kind, int a, int b) {
    if (kind == "square") {
        auto shape = std::make_unique<Square>();
        shape->side = a;
        return shape;
    }
    if (kind == "rectangle") {
        auto shape = std::make_unique<Rectangle>();
        shape->width = a;
        shape->height = b;
        return shape;
    }
    return nullptr;
}

int main() {
    const std::vector<std::pair<std::string, std::pair<int, int>>> requests{
        {"square", {4, 0}},
        {"rectangle", {3, 5}},
        {"circle", {2, 0}},
    };

    for (const auto &request : requests) {
        auto shape = make_shape(request.first, request.second.first,
                                request.second.second);
        if (shape == nullptr) {
            std::printf("%-10s -> not a shape this factory knows\n", request.first.c_str());
            continue;
        }
        std::printf("%-10s -> %-10s area %d\n", request.first.c_str(),
                    shape->name().c_str(), shape->area());
    }
    return 0;
}
