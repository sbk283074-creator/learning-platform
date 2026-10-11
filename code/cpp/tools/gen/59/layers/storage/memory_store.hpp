#ifndef STORAGE_MEMORY_STORE_HPP
#define STORAGE_MEMORY_STORE_HPP

#include <vector>

#include "storage/store.hpp"

// One implementation of the interface. A file-backed or network-backed store
// would live beside this one and change nothing above it.
namespace storage {

class MemoryStore : public ReadingStore {
public:
    void add(core::Reading reading);

    std::vector<core::Reading> all() const override;

private:
    std::vector<core::Reading> readings_;
};

}  // namespace storage

#endif
