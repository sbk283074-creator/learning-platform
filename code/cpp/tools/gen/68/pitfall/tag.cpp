// Chapter 68 -- pitfall/tag.cpp
//
// The same table, on the heap, sized to the handlers that exist. The tag is the
// one the network delivered, and nothing checks it.
#include <cstddef>
#include <cstdio>

int main() {
    constexpr std::size_t DEFINED = 4;
    const char** table = new const char*[DEFINED];
    table[0] = "PING";
    table[1] = "PONG";
    table[2] = "DATA";
    table[3] = "BYE";

    // A byte off the wire. Nothing in this program chose it.
    volatile unsigned int raw = 255;
    const std::size_t tag = raw;

    const char* handler = table[tag];
    std::printf("tag %zu dispatches to %s\n", tag, handler);

    delete[] table;
    return 0;
}
