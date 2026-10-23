#ifndef COUNTER_HPP
#define COUNTER_HPP

#include <memory>

class Counter {
public:
    Counter();
    ~Counter();

    // The one real cost of pimpl: the compiler cannot generate these, because
    // copying an Impl needs the complete type and Impl is not complete here.
    // Writing them in the .cpp is the whole of the work.
    Counter(const Counter &other);
    Counter &operator=(const Counter &other);
    Counter(Counter &&) noexcept;
    Counter &operator=(Counter &&) noexcept;

    void increment();
    int value() const;

private:
    struct Impl;
    std::unique_ptr<Impl> impl_;
};

#endif
