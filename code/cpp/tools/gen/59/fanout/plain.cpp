#include "plain.hpp"

int Plain::size() const { return static_cast<int>(items_.size()); }

void Plain::add(const std::string &item) { items_.push_back(item); }
