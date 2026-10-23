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

// The same function as in the body of the chapter, unchanged by one character.
std::string render(const storage::ReadingStore &store) {
    const core::Summary summary = core::summarise(store.all());
    char buffer[128];
    std::snprintf(buffer, sizeof(buffer), "%d readings, total %d, peak %d",
                  summary.count, summary.total, summary.peak);
    return std::string(buffer);
}

}  // namespace app

// A second stand-in, written after render and unknown to it. It returns two
// readings, one of them negative, which is a shape the real store's sample data
// never produces -- and render cannot tell.
struct OneStore : storage::ReadingStore {
    std::vector<core::Reading> all() const override {
        return {{"bench", 5}, {"bench", -3}};
    }
};

int main() {
    OneStore one;
    std::printf("%s\n", app::render(one).c_str());
    return 0;
}
