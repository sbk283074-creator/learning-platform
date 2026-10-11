#include "core/domain.hpp"

namespace core {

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
