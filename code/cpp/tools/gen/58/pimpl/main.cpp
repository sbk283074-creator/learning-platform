#include <cstdio>
#include <utility>

#include "widget.hpp"

int main() {
    Widget widget;
    widget.resize(4, 3);

    std::printf("width x height = %d x %d\n", widget.width(), widget.height());

    // The interface is one pointer wide, whatever the implementation costs.
    // `sizeof` here is a fact about widget.hpp alone.
    std::printf("sizeof(Widget) = %zu bytes\n", sizeof(Widget));
    std::printf("sizeof(void *) = %zu bytes\n", sizeof(void *));

    // Moving is cheap for the same reason: it moves the pointer.
    Widget moved = std::move(widget);
    std::printf("after the move, width x height = %d x %d\n",
                moved.width(), moved.height());
    return 0;
}
