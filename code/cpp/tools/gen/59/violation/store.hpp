#ifndef VIOLATION_STORE_HPP
#define VIOLATION_STORE_HPP

// The arrow that was already there, pointing the other way. Two arrows between
// the same pair of layers, in opposite directions, is the shape this error
// always has.
#include "domain.hpp"

#include <vector>

namespace storage {

struct ReadingStore {
    virtual ~ReadingStore() = default;
    virtual std::vector<core::Reading> all() const = 0;
};

}  // namespace storage

#endif
