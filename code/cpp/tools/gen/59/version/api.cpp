#include "api.hpp"

namespace api {

// `inline` again, because a namespace reopened without it is a different
// namespace as far as the compiler is concerned -- and the header said inline.
inline namespace v1 {

int scale(int value) { return value * 2; }

}  // namespace v1

namespace v2 {

int scale(int value) { return value * 3; }

}  // namespace v2

}  // namespace api
