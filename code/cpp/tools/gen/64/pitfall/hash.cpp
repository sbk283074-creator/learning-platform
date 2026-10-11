// A memo keyed on a pair of indices is the natural thing to write, and it does
// not compile: the standard library has no hash for std::pair, and the error
// names the type rather than the fix.
#include <cstddef>
#include <unordered_map>
#include <utility>

int main() {
    std::unordered_map<std::pair<int, int>, int> memo;
    memo[std::make_pair(1, 2)] = 3;
    return memo.size() == 1 ? 0 : 1;
}
