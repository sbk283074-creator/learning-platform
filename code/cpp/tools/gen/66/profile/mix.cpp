// What a profile sees, and why the same program has a different hot spot at
// every concurrency level.
//
// Each request here does two things: work of its own, and one pass through a
// critical section guarded by a lock. With one request at a time there is no
// contention at all, so a profile taken that way reports the own work and
// nothing else. Under load the lock is the program.
//
// This is a model, and the model is arithmetic: the ticks are a unit this
// program chooses. It is honest about that, and it is why the numbers are the
// same on every machine.
//
// The second half of the table is the fix that is actually used: instead of one
// lock, shard it, and give each request to a shard by its index.
#include <cstddef>
#include <cstdio>
#include <vector>

namespace {
constexpr long long OWN_TICKS = 100;     // per request, done without the lock
constexpr long long CRIT_TICKS = 10;     // per request, inside the lock
constexpr long long CONCURRENCY = 256;   // requests in flight

struct Result {
    long long own = 0;
    long long held = 0;
    long long waited = 0;
    long long worst_shard_wait = 0;
};

// Every request does its own work first, then queues for its shard's lock. The
// shard serves its queue in order, so the k-th request in a shard waits for the
// k requests before it.
Result simulate(long long shards) {
    Result r;
    r.own = OWN_TICKS * CONCURRENCY;
    r.held = CRIT_TICKS * CONCURRENCY;

    std::vector<long long> queue_length(shards, 0);
    for (long long i = 0; i < CONCURRENCY; ++i) {
        const long long shard = i % shards;
        // The request waits for everything already queued on its shard.
        r.waited += CRIT_TICKS * queue_length[shard];
        ++queue_length[shard];
    }

    for (long long q : queue_length) {
        const long long wait = CRIT_TICKS * (q - 1);
        if (wait > r.worst_shard_wait) r.worst_shard_wait = wait;
    }
    return r;
}
}  // namespace

int main() {
    const long long shard_counts[] = {1, 2, 4, 16, 256};

    std::printf("%lld requests in flight, each %lld ticks of own work and %lld "
                "ticks in a lock\n\n", CONCURRENCY, OWN_TICKS, CRIT_TICKS);
    std::printf("%7s %10s %10s %10s %10s %12s\n", "shards", "own", "held",
                "waiting", "own share", "worst wait");

    Result one;
    for (long long shards : shard_counts) {
        const Result r = simulate(shards);
        if (shards == 1) one = r;
        const long long total = r.own + r.held + r.waited;
        std::printf("%7lld %10lld %10lld %10lld %9.1f%% %12lld\n", shards, r.own,
                    r.held, r.waited,
                    100.0 * static_cast<double>(r.own) /
                        static_cast<double>(total),
                    r.worst_shard_wait);
    }

    const Result many = simulate(256);

    std::printf("\nticks are the model's own unit; the shares are what a profiler "
                "would report\n");
    std::printf("with one lock, waiting is %.1f times the own work\n",
                static_cast<double>(one.waited) /
                    static_cast<double>(one.own));
    std::printf("with one lock the own work is under a tenth of the total: %s\n",
                one.own * 10 < one.own + one.held + one.waited ? "yes" : "no");
    std::printf("sharding 256 ways removes the waiting entirely: %s\n",
                many.waited == 0 ? "yes" : "no");
    std::printf("the own work is the same at every shard count: %s\n",
                simulate(1).own == many.own ? "yes" : "no");
    std::printf("the worst wait falls by a factor of %lld from one shard to 16\n",
                simulate(1).worst_shard_wait / simulate(16).worst_shard_wait);
    std::printf("so the hot spot a profile reports is a property of the load: %s\n",
                one.waited > one.own && many.waited == 0 ? "yes" : "no");
}
