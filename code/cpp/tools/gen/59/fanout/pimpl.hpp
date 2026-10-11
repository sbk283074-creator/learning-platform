#ifndef PIMPL_HPP
#define PIMPL_HPP

#include <memory>

// The same interface with the implementation behind one pointer. This header
// includes <memory> and nothing else, so the members -- which live in
// pimpl.cpp -- cannot reach any file below.
class Pimpl {
public:
    Pimpl();
    ~Pimpl();

    Pimpl(const Pimpl &) = delete;
    Pimpl &operator=(const Pimpl &) = delete;

    int size() const;
    void add(const char *item);

private:
    struct Impl;
    std::unique_ptr<Impl> impl_;
};

#endif
