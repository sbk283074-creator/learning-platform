#include <cstdio>
#include <string>
#include <vector>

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

Summary summarise(const std::vector<Reading> &readings) {
    Summary summary;
    summary.count = static_cast<int>(readings.size());
    for (const Reading &reading : readings) {
        summary.total += reading.value;
        if (reading.value > summary.peak) {
            summary.peak = reading.value;
        }
    }
    return summary;
}

}  // namespace core

namespace storage {

struct ReadingStore {
    virtual ~ReadingStore() = default;
    virtual std::vector<core::Reading> all() const = 0;
};

}  // namespace storage

namespace app {

// Written against the interface and nothing else. It has never heard of
// MemoryStore, and it cannot tell it apart from the fake below.
std::string render(const storage::ReadingStore &store) {
    const core::Summary summary = core::summarise(store.all());
    char buffer[128];
    std::snprintf(buffer, sizeof(buffer), "%d readings, total %d, peak %d",
                  summary.count, summary.total, summary.peak);
    return std::string(buffer);
}

}  // namespace app

// The real implementation.
struct MemoryStore : storage::ReadingStore {
    std::vector<core::Reading> readings;
    std::vector<core::Reading> all() const override { return readings; }
};

// The stand-in. Three lines, no file system, no clock, no network -- and it
// produces a case the real store cannot easily be made to produce: an empty
// reading set.
struct EmptyStore : storage::ReadingStore {
    std::vector<core::Reading> all() const override { return {}; }
};

int main() {
    MemoryStore real;
    real.readings = {{"roof", 12}, {"roof", 19}, {"cellar", 7}};
    std::printf("real:  %s\n", app::render(real).c_str());

    EmptyStore empty;
    std::printf("fake:  %s\n", app::render(empty).c_str());
    return 0;
}
