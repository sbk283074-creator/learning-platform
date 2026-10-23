#ifndef CORE_DOMAIN_HPP
#define CORE_DOMAIN_HPP

#include <string>
#include <vector>

// The innermost layer. It knows what a reading is and how to summarise one.
// It includes nothing from storage/ or app/, and that is not a style choice --
// the two blocks after this listing compile a check that fails if it ever does.
namespace core {

struct Reading {
    std::string sensor;
    int value = 0;
};

struct Summary {
    int count = 0;
    int total = 0;
    int peak = 0;
};

Summary summarise(const std::vector<Reading> &readings);

}  // namespace core

#endif
