#include "broken.hpp"

struct Widget::Impl {
    int value = 0;
};

Widget::Widget() : impl_(std::make_unique<Impl>()) {}

// The destructor is not defined here either, so the compiler writes one in every
// translation unit that destroys a Widget -- and those do not know what an Impl
// is.
