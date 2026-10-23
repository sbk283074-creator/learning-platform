#include "pimpl.hpp"
#include "plain.hpp"

int use_one() {
    Plain plain;
    plain.add("a");

    Pimpl pimpl;
    pimpl.add("b");

    return plain.size() + pimpl.size();
}
