#ifndef STORAGE_STORE_HPP
#define STORAGE_STORE_HPP

#include <vector>

#include "core/domain.hpp"

// The middle layer. It depends on core and is depended on by app/. Read the
// direction of every include in this project: the arrows all point inwards,
// towards core, and core points at nothing.
//
// The interface is abstract on purpose. app/ is written against this type and
// never against memory_store.hpp, which is what makes the seam in the last
// section of this chapter possible: the application cannot tell a real store
// from a test double, because it never named either one.
namespace storage {

struct ReadingStore {
    virtual ~ReadingStore() = default;
    virtual std::vector<core::Reading> all() const = 0;
};

}  // namespace storage

#endif
