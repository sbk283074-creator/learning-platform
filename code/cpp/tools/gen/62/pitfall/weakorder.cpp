// A comparator that says "less or equal" is not a strict weak ordering.
// std::sort is allowed to assume it is one, and it acts on that assumption.
#include <algorithm>
#include <cstdio>
#include <vector>

int main() {
    // A thousand equal values. Every comparison the sort makes is between two
    // elements the comparator calls ordered -- it says 7 is less than 7.
    std::vector<int> v(1000, 7);

    std::printf("sorting 1000 equal values with `a <= b`\n");
    std::fflush(stdout);
    std::sort(v.begin(), v.end(), [](int a, int b) { return a <= b; });
    std::printf("finished\n");
}
