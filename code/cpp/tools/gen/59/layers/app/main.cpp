#include <cstdio>

#include "app/report.hpp"
#include "storage/memory_store.hpp"

// main is the only place that names a concrete store. Every other file above it
// talks to the interface, which is why swapping the store is a change to this
// function and to nothing else.
int main() {
    storage::MemoryStore store;
    store.add({"roof", 12});
    store.add({"roof", 19});
    store.add({"cellar", 7});

    std::printf("%s\n", app::render(store).c_str());
    return 0;
}
