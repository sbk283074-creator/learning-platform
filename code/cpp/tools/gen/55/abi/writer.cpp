// Compiled with -Iv1: this translation unit believes Config is two ints.
#include "config.hpp"

int writer_config_size() {
    return static_cast<int>(sizeof(Config));
}

// Never called by this program. It exists so that the symbol is defined, and so
// that reader.o can hold a reference to it.
void consume(Config config) {
    (void)config;
}
