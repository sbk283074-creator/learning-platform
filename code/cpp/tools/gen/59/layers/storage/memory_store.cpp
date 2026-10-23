#include "storage/memory_store.hpp"

#include <utility>

namespace storage {

void MemoryStore::add(core::Reading reading) {
    readings_.push_back(std::move(reading));
}

std::vector<core::Reading> MemoryStore::all() const { return readings_; }

}  // namespace storage
