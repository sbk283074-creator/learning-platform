#ifndef BROKEN_HPP
#define BROKEN_HPP

#include <memory>

class Widget {
public:
    Widget();
    // No destructor is declared here. The compiler will generate one, and it
    // has to destroy a unique_ptr<Impl> -- which requires Impl to be complete,
    // which it is not in this file.
private:
    struct Impl;
    std::unique_ptr<Impl> impl_;
};

#endif
