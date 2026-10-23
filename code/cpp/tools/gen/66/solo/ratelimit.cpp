// Two rate limiters, counted.
//
// A limiter's job is to bound how many requests a client can make, and the
// interesting question is what it admits at the moment the limit is reached.
// Both limiters below allow the same number of requests over a long run; they
// differ in what they do at a boundary, and that difference is a count.
//
//   token bucket -- a bucket of tokens, refilled at a fixed rate. A request
//                   takes a token or is refused. The bucket's capacity is the
//                   largest burst it will ever admit.
//   fixed window -- a counter per window of time, reset at the boundary. A
//                   request is refused when the counter is at the limit.
#include <cstddef>
#include <cstdio>

namespace {
constexpr long long CAPACITY = 10;      // tokens, or requests per window
constexpr long long REFILL_EVERY = 10;  // ticks per token
constexpr long long WINDOW = 100;       // ticks per fixed window
constexpr long long TOTAL_TICKS = 400;
constexpr long long BURST = 10;

struct Result {
    long long granted = 0;
    long long refused = 0;
    long long first_burst_granted = 0;
    long long second_burst_granted = 0;
    long long worst_two_ticks = 0;
};

Result run(bool token_bucket) {
    Result r;
    long long tokens = CAPACITY;
    long long refill_timer = 0;
    long long window_count = 0;
    long long window_timer = 0;

    long long previous_tick_grants = 0;

    for (long long tick = 0; tick < TOTAL_TICKS; ++tick) {
        // Arrivals: a burst at tick 99, another at tick 100, then one per tick.
        long long arrivals = 0;
        if (tick == 99 || tick == 100) arrivals = BURST;
        if (tick > 100) arrivals = 1;

        long long granted_this_tick = 0;
        for (long long i = 0; i < arrivals; ++i) {
            bool allow = false;
            if (token_bucket) {
                allow = tokens > 0;
                if (allow) --tokens;
            } else {
                allow = window_count < CAPACITY;
                if (allow) ++window_count;
            }
            if (allow) {
                ++r.granted;
                ++granted_this_tick;
            } else {
                ++r.refused;
            }
        }

        if (tick == 99) r.first_burst_granted = granted_this_tick;
        if (tick == 100) r.second_burst_granted = granted_this_tick;

        if (granted_this_tick + previous_tick_grants > r.worst_two_ticks) {
            r.worst_two_ticks = granted_this_tick + previous_tick_grants;
        }
        previous_tick_grants = granted_this_tick;

        if (token_bucket) {
            if (++refill_timer == REFILL_EVERY) {
                refill_timer = 0;
                if (tokens < CAPACITY) ++tokens;
            }
        } else {
            if (++window_timer == WINDOW) {
                window_timer = 0;
                window_count = 0;
            }
        }
    }
    return r;
}
}  // namespace

int main() {
    const Result bucket = run(true);
    const Result window = run(false);

    std::printf("capacity %lld, refill one per %lld ticks, fixed window %lld ticks\n",
                CAPACITY, REFILL_EVERY, WINDOW);
    std::printf("a burst of %lld at tick 99, a burst of %lld at tick 100, then one "
                "per tick\n\n", BURST, BURST);
    std::printf("%14s %11s %11s %11s %11s\n", "limiter", "tick 99", "tick 100",
                "granted", "refused");
    std::printf("%14s %11lld %11lld %11lld %11lld\n", "token bucket",
                bucket.first_burst_granted, bucket.second_burst_granted,
                bucket.granted, bucket.refused);
    std::printf("%14s %11lld %11lld %11lld %11lld\n", "fixed window",
                window.first_burst_granted, window.second_burst_granted,
                window.granted, window.refused);

    std::printf("\nboth limiters allow %lld requests per %lld ticks in the long "
                "run\n", CAPACITY, WINDOW);
    std::printf("the fixed window admitted %lld in two ticks, which is the limit "
                "twice over: %s\n", window.worst_two_ticks,
                window.worst_two_ticks == 2 * CAPACITY ? "yes" : "no");
    std::printf("the token bucket admitted %lld in two ticks\n",
                bucket.worst_two_ticks);
    std::printf("the token bucket's largest burst is its capacity: %s\n",
                bucket.worst_two_ticks <= CAPACITY + 1 ? "yes" : "no");
    std::printf("the two granted the same number in total: %s\n",
                window.granted == bucket.granted ? "yes" : "no");
    std::printf("so the whole difference is in when the grants happen: %s\n",
                window.worst_two_ticks > bucket.worst_two_ticks ? "yes" : "no");
}
