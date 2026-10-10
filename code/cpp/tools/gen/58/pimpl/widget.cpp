#include "widget.hpp"

#include <string>
#include <vector>

// Everything the caller must not depend on lives here, in a translation unit the
// caller does not compile. This is the "pimpl" idiom: pointer to implementation.
struct Widget::Impl {
    int width = 0;
    int height = 0;

    // Three members the header knows nothing about. Adding a fourth is a change
    // to this file only -- the caller's object file is unaffected, because the
    // caller only ever saw a pointer.
    std::vector<int> cells;
    std::string label;
    bool dirty = false;
};

Widget::Widget() : impl_(std::make_unique<Impl>()) {}

Widget::~Widget() = default;

Widget::Widget(Widget &&) noexcept = default;
Widget &Widget::operator=(Widget &&) noexcept = default;

int Widget::width() const { return impl_->width; }

int Widget::height() const { return impl_->height; }

void Widget::resize(int width, int height) {
    impl_->width = width;
    impl_->height = height;
    impl_->cells.assign(static_cast<std::size_t>(width * height), 0);
    impl_->dirty = true;
}
