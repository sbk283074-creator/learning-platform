// Compiled with -Iv2: this translation unit believes Config is an int and a
// long long. It never calls consume -- taking the address is enough to make the
// linker resolve the name, and the name is identical in both object files.
#include "config.hpp"

int reader_config_size() {
    return static_cast<int>(sizeof(Config));
}

void (*consume_ref)(Config) = &consume;
