// A load generator that is the bottleneck, counted.
//
// Every load test has two programs in it: the server, and the thing sending the
// requests. The generator is easy to forget because it is the one you wrote, and
// it does more per request than people expect -- build the request, write it,
// read the response, parse it, record a sample. If that costs more than the
// server's own work costs, then adding connections stops making the server
// busier, and the "capacity" you measure is the capacity of your laptop.
//
// The model: one generator core shared by all the virtual users, and one
// single-threaded server. Both are tick counters. The interesting number is the
// generator's utilisation, because when it reaches the whole tick budget no
// further connection can help.
#include <cstddef>
#include <cstdio>
#include <vector>

namespace {
constexpr long long TICKS = 2000;
constexpr long long GEN_TICKS = 8;    // per request, on the generator's core
constexpr long long SRV_TICKS = 4;    // per request, on the server's core

struct Result {
    long long completed = 0;
    long long generator_busy = 0;
    long long server_busy = 0;
};

Result simulate(long long users) {
    Result r;
    std::vector<long long> gen_left(users, 0);
    std::vector<bool> wants_gen(users, true);
    std::vector<bool> at_server(users, false);

    long long server_left = 0;

    for (long long tick = 0; tick < TICKS; ++tick) {
        // The generator core serves at most one user at a time.
        bool generating = false;
        for (std::size_t u = 0; u < static_cast<std::size_t>(users); ++u) {
            if (gen_left[u] > 0) {
                generating = true;
                break;
            }
        }
        if (!generating) {
            for (std::size_t u = 0; u < static_cast<std::size_t>(users); ++u) {
                if (wants_gen[u]) {
                    gen_left[u] = GEN_TICKS;
                    wants_gen[u] = false;
                    generating = true;
                    break;
                }
            }
        }

        for (std::size_t u = 0; u < static_cast<std::size_t>(users); ++u) {
            if (gen_left[u] > 0) {
                ++r.generator_busy;
                --gen_left[u];
                if (gen_left[u] == 0) at_server[u] = true;   // queued at the server
            }
        }

        if (server_left == 0) {
            for (std::size_t u = 0; u < static_cast<std::size_t>(users); ++u) {
                if (at_server[u]) {
                    at_server[u] = false;
                    server_left = SRV_TICKS;
                    break;
                }
            }
        }
        if (server_left > 0) {
            ++r.server_busy;
            --server_left;
            if (server_left == 0) {
                // Find the user that just finished and let it generate again.
                for (std::size_t u = 0; u < static_cast<std::size_t>(users); ++u) {
                    if (!wants_gen[u] && !at_server[u] && gen_left[u] == 0) {
                        wants_gen[u] = true;
                        ++r.completed;
                        break;
                    }
                }
            }
        }
    }
    return r;
}
}  // namespace

int main() {
    const long long users[] = {1, 2, 4, 8, 16};

    std::printf("%lld ticks, %lld generator ticks per request, %lld server "
                "ticks per request\n\n", TICKS, GEN_TICKS, SRV_TICKS);
    std::printf("%6s %11s %11s %11s %9s %9s\n", "users", "completed",
                "gen busy", "srv busy", "gen util", "srv util");

    bool saturation_found = false;
    long long saturation_users = 0;
    for (std::size_t i = 0; i < 5; ++i) {
        const Result r = simulate(users[i]);
        std::printf("%6lld %11lld %11lld %11lld %8.0f%% %8.0f%%\n", users[i],
                    r.completed, r.generator_busy, r.server_busy,
                    100.0 * static_cast<double>(r.generator_busy) /
                        static_cast<double>(TICKS),
                    100.0 * static_cast<double>(r.server_busy) /
                        static_cast<double>(TICKS));
        if (!saturation_found && r.generator_busy >= TICKS - 8) {
            saturation_found = true;
            saturation_users = users[i];
        }
    }

    const Result one = simulate(1);
    const Result two = simulate(2);
    const Result sixteen = simulate(16);

    std::printf("\nthe generator saturates at %lld users, and the ratio of the "
                "two costs is %lld\n", saturation_users, GEN_TICKS / SRV_TICKS);
    std::printf("one user completes %lld requests and two complete %lld\n",
                one.completed, two.completed);
    std::printf("with 16 users the server is still under three quarters busy: %s\n",
                sixteen.server_busy * 4 < 3 * TICKS ? "yes" : "no");
    std::printf("the server's utilisation stops rising once the generator is "
                "saturated: %s\n",
                two.server_busy == sixteen.server_busy ? "yes" : "no");
    std::printf("the measured throughput is the generator's, not the server's: %s\n",
                sixteen.completed * SRV_TICKS < TICKS ? "yes" : "no");
}
