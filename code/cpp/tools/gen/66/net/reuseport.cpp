// SO_REUSEPORT, counted.
//
// With this option several processes can bind the same port, and the kernel
// picks one for each incoming connection by hashing the connection's four-tuple:
// source address, source port, destination address, destination port. That is a
// hash, not a round robin, and the difference is a count.
//
// The hash below is a model of the kernel's, not the kernel's own: it is the
// shape that matters. The point of the block is the second and third tables,
// where the number of *distinct source ports* is what decides how evenly the
// connections spread -- because the same four-tuple always hashes the same way.
#include <cstddef>
#include <cstdio>
#include <vector>

namespace {
constexpr std::size_t LISTENERS = 4;
constexpr std::size_t CONNECTIONS = 20000;

// The murmur3 finaliser, used here only as a well-behaved avalanche.
unsigned int mix(unsigned int h) {
    h ^= h >> 16;
    h *= 0x85EBCA6Bu;
    h ^= h >> 13;
    h *= 0xC2B2AE35u;
    h ^= h >> 16;
    return h;
}

unsigned int four_tuple_hash(unsigned int sip, unsigned int sport,
                             unsigned int dip, unsigned int dport) {
    unsigned int h = 0x9E3779B9u;
    h = mix(h ^ sip);
    h = mix(h ^ sport);
    h = mix(h ^ dip);
    h = mix(h ^ dport);
    return h;
}

struct Spread {
    std::vector<long long> per_listener;
    long long worst = 0;
    long long best = 0;
};

Spread measure(std::size_t distinct_ports) {
    Spread s;
    s.per_listener.assign(LISTENERS, 0);
    for (std::size_t i = 0; i < CONNECTIONS; ++i) {
        // A client population of `distinct_ports` source ports, each reused for
        // every connection it makes.
        const unsigned int sport =
            40000u + static_cast<unsigned int>(i % distinct_ports);
        const unsigned int sip = 0x0A000001u;   // 10.0.0.1, one client address
        const unsigned int dip = 0x0A0000FEu;   // 10.0.0.254, the server
        const unsigned int dport = 8080u;
        const unsigned int h = four_tuple_hash(sip, sport, dip, dport);
        ++s.per_listener[h % LISTENERS];
    }
    s.worst = s.per_listener[0];
    s.best = s.per_listener[0];
    for (long long n : s.per_listener) {
        if (n > s.worst) s.worst = n;
        if (n < s.best) s.best = n;
    }
    return s;
}
}  // namespace

int main() {
    const std::size_t populations[] = {CONNECTIONS, 200, 16, 1};

    std::printf("%zu connections over %zu listening sockets, four-tuple hashed\n\n",
                CONNECTIONS, LISTENERS);
    std::printf("%12s %10s %10s %10s %10s %9s\n", "src ports", "min", "max",
                "mean", "max/mean", "port 0");

    std::vector<Spread> spreads;
    for (std::size_t ports : populations) {
        const Spread s = measure(ports);
        spreads.push_back(s);
        const double mean =
            static_cast<double>(CONNECTIONS) / static_cast<double>(LISTENERS);
        std::printf("%12zu %10lld %10lld %10.0f %10.2f %9lld\n", ports, s.best,
                    s.worst, mean, static_cast<double>(s.worst) / mean,
                    s.per_listener[0]);
    }

    // The property that makes the first table's imbalance harmless and the last
    // table's fatal: a port always hashes to the same listener.
    long long stable = 0;
    for (std::size_t port = 0; port < 1000; ++port) {
        const unsigned int sport = 40000u + static_cast<unsigned int>(port);
        const unsigned int h = four_tuple_hash(0x0A000001u, sport, 0x0A0000FEu,
                                               8080u);
        const std::size_t first = h % LISTENERS;
        bool same = true;
        for (int repeat = 0; repeat < 50; ++repeat) {
            const unsigned int again = four_tuple_hash(0x0A000001u, sport,
                                                       0x0A0000FEu, 8080u);
            if (again % LISTENERS != first) same = false;
        }
        if (same) ++stable;
    }

    std::printf("\nthe same source port hashed to the same listener every time: "
                "%lld of 1000\n", stable);
    std::printf("so a client that reuses one port cannot be spread: %s\n",
                spreads.back().worst == static_cast<long long>(CONNECTIONS)
                    ? "yes" : "no");
    std::printf("with %zu source ports the busiest listener took %.2f times the "
                "mean\n", populations[1],
                static_cast<double>(spreads[1].worst) /
                    (static_cast<double>(CONNECTIONS) /
                     static_cast<double>(LISTENERS)));
    std::printf("with %zu source ports it took %.2f times the mean\n",
                populations[2],
                static_cast<double>(spreads[2].worst) /
                    (static_cast<double>(CONNECTIONS) /
                     static_cast<double>(LISTENERS)));
    std::printf("more source ports is a flatter distribution: %s\n",
                spreads[0].worst < spreads[2].worst ? "yes" : "no");
}
