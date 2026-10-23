#include <chrono>
#include <cstdio>
#include <type_traits>

// What a benchmark needs before it can be trusted, asked of the clock rather
// than assumed. A clock that can be set backwards cannot measure a duration,
// and a clock whose period is coarser than the thing being measured cannot
// measure it either.
int main() {
    using std::chrono::high_resolution_clock;
    using std::chrono::steady_clock;
    using std::chrono::system_clock;

    std::printf("%-38s = %s\n", "steady_clock::is_steady",
                steady_clock::is_steady ? "true" : "false");
    std::printf("%-38s = %s\n", "system_clock::is_steady",
                system_clock::is_steady ? "true" : "false");
    std::printf("%-38s = %s\n", "high_resolution_clock is steady_clock",
                std::is_same_v<high_resolution_clock, steady_clock> ? "true" : "false");
    std::printf("%-38s = %lld/%lld s\n", "steady_clock period",
                static_cast<long long>(steady_clock::period::num),
                static_cast<long long>(steady_clock::period::den));
    std::printf("%-38s = %lld/%lld s\n", "system_clock period",
                static_cast<long long>(system_clock::period::num),
                static_cast<long long>(system_clock::period::den));
    return 0;
}
