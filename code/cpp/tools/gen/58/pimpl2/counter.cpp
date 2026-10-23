#include "counter.hpp"

#include <vector>

// The implementation, complete in this file and nowhere else.
struct Counter::Impl {
    int count = 0;
    std::vector<int> history;
};

Counter::Counter() : impl_(std::make_unique<Impl>()) {}

Counter::~Counter() = default;

// The deep copy. `*other.impl_` copies the Impl itself, which is only possible
// here, where the compiler knows what an Impl is.
Counter::Counter(const Counter &other)
    : impl_(std::make_unique<Impl>(*other.impl_)) {}

Counter &Counter::operator=(const Counter &other) {
    if (this != &other) {
        *impl_ = *other.impl_;
    }
    return *this;
}

Counter::Counter(Counter &&) noexcept = default;
Counter &Counter::operator=(Counter &&) noexcept = default;

void Counter::increment() {
    impl_->count += 1;
    impl_->history.push_back(impl_->count);
}

int Counter::value() const { return impl_->count; }
