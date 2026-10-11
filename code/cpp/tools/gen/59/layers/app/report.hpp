#ifndef APP_REPORT_HPP
#define APP_REPORT_HPP

#include <string>

#include "storage/store.hpp"

// The outer layer. It includes storage/ and core/, and nothing includes it.
namespace app {

std::string render(const storage::ReadingStore &store);

}  // namespace app

#endif
