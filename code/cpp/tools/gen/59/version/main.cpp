#include <cstdio>

#include "api.hpp"

int main() {
    // The unqualified name and the explicit v1 name are the same function.
    std::printf("api::scale(21)     = %d\n", api::scale(21));
    std::printf("api::v1::scale(21) = %d\n", api::v1::scale(21));

    // v2 is a different function that happens to share a name.
    std::printf("api::v2::scale(21) = %d\n", api::v2::scale(21));
    return 0;
}
