#include "app/report.hpp"

#include <cstdio>

#include "core/domain.hpp"

namespace app {

std::string render(const storage::ReadingStore &store) {
    const core::Summary summary = core::summarise(store.all());

    char buffer[128];
    std::snprintf(buffer, sizeof(buffer), "%d readings, total %d, peak %d",
                  summary.count, summary.total, summary.peak);
    return std::string(buffer);
}

}  // namespace app
