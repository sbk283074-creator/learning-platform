#include "pimpl.hpp"
#include "plain.hpp"

int use_two() {
    Plain plain;
    plain.add("c");
    plain.add("d");

    Pimpl pimpl;
    pimpl.add("e");

    return plain.size() + pimpl.size();
}
