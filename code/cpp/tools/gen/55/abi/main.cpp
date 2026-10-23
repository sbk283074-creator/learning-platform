#include <cstdio>

#include "config.hpp"

int main() {
    const int here = static_cast<int>(sizeof(Config));
    const int there = writer_config_size();

    std::printf("sizeof(Config) in main.o   = %d\n", here);
    std::printf("sizeof(Config) in writer.o = %d\n", there);
    std::printf("reader.o reports           = %d\n", reader_config_size());
    std::printf("the translation units agree: %s\n", here == there ? "yes" : "no");
    return 0;
}
