#ifndef WIDGET_HPP
#define WIDGET_HPP

#include <cstddef>
#include <memory>

// The header includes nothing about the implementation -- no <vector>, no
// <string>, no renderer. A caller that includes this file recompiles when the
// *interface* changes and not when the implementation does.
class Widget {
public:
    Widget();
    ~Widget();

    // Declared and defined in widget.cpp, because the compiler cannot generate
    // them here: destroying a unique_ptr needs the complete type, and Impl is
    // deliberately incomplete in this file.
    Widget(Widget &&) noexcept;
    Widget &operator=(Widget &&) noexcept;

    // Moving is allowed and copying is not. A copy would need to know how to
    // duplicate the implementation, which is the implementation's business.
    Widget(const Widget &) = delete;
    Widget &operator=(const Widget &) = delete;

    int width() const;
    int height() const;
    void resize(int width, int height);

private:
    struct Impl;
    std::unique_ptr<Impl> impl_;
};

#endif
