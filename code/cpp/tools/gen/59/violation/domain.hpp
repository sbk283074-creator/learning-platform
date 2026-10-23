#ifndef VIOLATION_DOMAIN_HPP
#define VIOLATION_DOMAIN_HPP

// The wrong arrow. core/ is supposed to be the layer that depends on nothing,
// and this line points it at the layer above it.
#include "store.hpp"

#include <string>

namespace core {

struct Reading {
    std::string sensor;
    int value = 0;
};

}  // namespace core

#endif
