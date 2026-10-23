#include <cstdio>

#include "shapes.hpp"

int main() {
    const geo::Point corner{-3, 4};

    std::printf("area(5)      = %d\n", geo::area(5));
    std::printf("area(3, 4)   = %d\n", geo::area(3, 4));
    std::printf("area(2.0)    = %.2f\n", geo::area(2.0));
    std::printf("manhattan    = %d\n", geo::manhattan(corner));
    return 0;
}
