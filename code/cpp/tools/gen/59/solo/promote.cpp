#include <cstdio>

namespace api {

// v1 keeps its symbol and its behaviour. It is no longer what an unqualified
// name resolves to, but a caller that pinned it -- by writing api::v1::scale --
// still calls exactly what it called before. Nothing about this function
// changed; only its position moved.
namespace v1 {
int scale(int value) { return value * 2; }
}  // namespace v1

// v2 is promoted: `inline` is the whole of the promotion. Callers who wrote
// api::scale now get this one, and no symbol was renamed or removed.
inline namespace v2 {
int scale(int value) { return value * 3; }
}  // namespace v2

}  // namespace api

int main() {
    std::printf("api::scale(21)     = %d\n", api::scale(21));
    std::printf("api::v1::scale(21) = %d\n", api::v1::scale(21));
    std::printf("api::v2::scale(21) = %d\n", api::v2::scale(21));
    return 0;
}
