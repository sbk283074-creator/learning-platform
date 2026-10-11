#include "pimpl.hpp"

#include <string>
#include <vector>

// Where the implementation actually is. Editing this file -- adding a member,
// changing a container, renaming a field -- rebuilds this translation unit and
// nothing else, because no other file has ever seen this struct.
struct Pimpl::Impl {
    std::vector<std::string> items;
    std::string label = "pimpl";
};

Pimpl::Pimpl() : impl_(std::make_unique<Impl>()) {}

Pimpl::~Pimpl() = default;

int Pimpl::size() const { return static_cast<int>(impl_->items.size()); }

void Pimpl::add(const char *item) { impl_->items.emplace_back(item); }
