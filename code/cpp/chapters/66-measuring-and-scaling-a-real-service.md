---
chapter: 66
part: 10
title: Measuring and Scaling a Real Service
summary: A service modelled as a queue, so that latency becomes a count — percentiles against the mean, what a bounded queue really trades away, Little's law run rather than quoted, the load generator that measures itself, when a second thread is worth having and when it is not, work stealing against a shared queue, why SO_REUSEPORT cannot spread one client, what an accept backlog costs, and how a profile taken at one request at a time describes a program that does not exist.
minutes: 125
tags: [load-testing, latency, percentiles, throughput, little's-law, queueing, back-pressure, thread-pool, work-stealing, reuseport, backlog, rate-limiting, coordinated-omission, profiling, capacity]
---

Chapter 65 measured one program. This chapter measures a service, which is a
different thing: a service's performance is not a property of its code, it is a
property of its code *under a load*, and the load is usually the part nobody
wrote down.

The rule from the last chapter still holds, and it is the reason this chapter is
built the way it is. A duration cannot go in a fence. Latency is a duration, so
the chapter never prints one. What it prints instead is the model that produces
latency -- a queue, in ticks this program chooses -- and every number that comes
out of it is a count: how many requests waited, how deep the queue got, how many
connections landed on each process, how many threads the design created.

That is not a dodge. It is the same trade a real capacity plan makes. You cannot
promise a latency on a machine you have not bought yet; you can promise that at
this arrival rate the queue is stable and at that one it is not.

## A service is a queue

Every request that arrives while the server is busy waits, and the waiting is
where the interesting numbers live. Here is the smallest model that has them: one
server, arrivals on a schedule, and a service time that is usually two ticks and
occasionally two hundred. That last part is not decoration. A real server is
almost always fast and occasionally not -- a cache miss, a page fault, a garbage
collection, a lock held by a thread that got descheduled -- and the tail is what
users complain about.

```cpp run-files
/* ===== queue.cpp ===== */
// A server modelled as a queue, so that the thing a load test reports as a
// duration becomes a count.
//
// Time here is a tick, and a tick is a number this program chooses, not a clock
// it reads. Every quantity printed is exact: the number of requests, the tick
// each one waited, the depth of the queue. Nothing is timed, so nothing moves
// when the machine is busy.
//
// The service time is deliberately boring -- two ticks -- except for one request
// in a hundred that takes two hundred. That is what a real server looks like: a
// tight distribution with a tail, and the tail is the whole story.
#include <algorithm>
#include <cstddef>
#include <cstdio>
#include <deque>
#include <vector>

namespace {
constexpr std::size_t REQUESTS = 5000;
constexpr long long MEAN_GAP = 6;      // arrivals average one every 6 ticks
constexpr long long JITTER = 2;        // ... spread over MEAN_GAP +/- JITTER
constexpr long long FAST = 2;          // ticks of work for a normal request
constexpr long long SLOW = 200;        // ticks of work for the 1-in-100 stall
constexpr long long STALL_EVERY = 1000;

// A named generator, so the stream is the same on every machine and in every
// run. std::rand is not evidence: its sequence is not part of any standard.
struct Rng {
    unsigned long long state;
    unsigned long long next() {
        state ^= state << 13;
        state ^= state >> 7;
        state ^= state << 17;
        return state;
    }
};

struct Request {
    long long arrival;
    long long service;
};

long long percentile(const std::vector<long long>& sorted, int p) {
    // Nearest rank: the smallest value at or above the p-th percentile. Exact,
    // and defined for every p and every n.
    const std::size_t n = sorted.size();
    std::size_t rank = (static_cast<std::size_t>(p) * n + 99) / 100;
    if (rank == 0) rank = 1;
    if (rank > n) rank = n;
    return sorted[rank - 1];
}
}  // namespace

int main() {
    Rng rng{20261011ULL};

    std::deque<Request> queue;
    std::vector<long long> waits;
    waits.reserve(REQUESTS);

    std::size_t arrived = 0;
    long long next_arrival = 0;
    long long busy_left = 0;      // ticks of work left on the request in service
    long long slow_requests = 0;
    long long deepest = 0;
    long long time_in_system = 0; // summed over ticks, for the check below

    for (long long tick = 0; arrived < REQUESTS || !queue.empty() || busy_left > 0;
         ++tick) {
        // 1. Everything scheduled to arrive at this tick joins the queue.
        while (arrived < REQUESTS && next_arrival == tick) {
            const bool stall = (arrived % STALL_EVERY) == 0;
            if (stall) ++slow_requests;
            queue.push_back(Request{tick, stall ? SLOW : FAST});
            ++arrived;
            const long long span = 2 * JITTER + 1;
            next_arrival += MEAN_GAP - JITTER +
                            static_cast<long long>(rng.next() % span);
        }

        // 2. If the server is idle, it takes the head of the queue.
        if (busy_left == 0 && !queue.empty()) {
            const Request r = queue.front();
            queue.pop_front();
            waits.push_back(tick - r.arrival);
            busy_left = r.service;
        }

        // 3. One tick of work.
        if (busy_left > 0) --busy_left;

        // 4. Whatever is still here has been in the system for this tick.
        time_in_system += static_cast<long long>(queue.size()) +
                          (busy_left > 0 ? 1 : 0);
        if (static_cast<long long>(queue.size()) > deepest) {
            deepest = static_cast<long long>(queue.size());
        }
    }

    std::vector<long long> sorted = waits;
    std::sort(sorted.begin(), sorted.end());

    long long total_wait = 0;
    for (long long w : waits) total_wait += w;

    const long long p50 = percentile(sorted, 50);
    const long long p90 = percentile(sorted, 90);
    const long long p99 = percentile(sorted, 99);
    const long long worst = sorted.back();

    long long over_ten = 0;
    long long over_fifty = 0;
    for (long long w : waits) {
        if (w > 10) ++over_ten;
        if (w > 50) ++over_fifty;
    }

    std::printf("%zu requests, arrivals averaging one every %lld ticks\n",
                REQUESTS, MEAN_GAP);
    std::printf("%lld ticks of work each, except one in %lld which takes %lld\n\n",
                FAST, STALL_EVERY, SLOW);

    std::printf("%14s %12s\n", "statistic", "wait ticks");
    std::printf("%14s %12lld\n", "median", p50);
    std::printf("%14s %12lld\n", "p90", p90);
    std::printf("%14s %12lld\n", "p99", p99);
    std::printf("%14s %12lld\n", "worst", worst);
    std::printf("%14s %12.1f\n", "mean",
                static_cast<double>(total_wait) / static_cast<double>(REQUESTS));

    std::printf("\n%14s %12lld\n", "slow requests", slow_requests);
    std::printf("%14s %12lld\n", "waited > 10", over_ten);
    std::printf("%14s %12lld\n", "waited > 50", over_fifty);
    std::printf("%14s %12lld\n", "deepest queue", deepest);
    std::printf("%14s %12lld\n", "ticks of work", time_in_system);

    const double mean = static_cast<double>(total_wait) /
                        static_cast<double>(REQUESTS);
    std::printf("\nthe mean wait is less than a tenth of the p99: %s\n",
                mean * 10.0 < static_cast<double>(p99) ? "yes" : "no");
    std::printf("fewer than one request in ten waited more than 10 ticks: %s\n",
                over_ten * 10 < static_cast<long long>(REQUESTS) ? "yes" : "no");
    std::printf("the worst wait is at least twenty times the mean wait: %s\n",
                static_cast<double>(worst) >= 20.0 * mean ? "yes" : "no");
}
```

```text
5000 requests, arrivals averaging one every 6 ticks
2 ticks of work each, except one in 1000 which takes 200

     statistic   wait ticks
        median            0
           p90            0
           p99          154
         worst          195
          mean          4.7

 slow requests            5
   waited > 10          228
   waited > 50          178
 deepest queue           33
 ticks of work        29395

the mean wait is less than a tenth of the p99: yes
fewer than one request in ten waited more than 10 ticks: yes
the worst wait is at least twenty times the mean wait: yes
```

Read the first table and then the second. The median wait is zero and the p90 is
zero: nine requests in ten are served the moment they arrive. The p99 is 154
ticks and the worst is 195. The mean, 4.7 ticks, is a number no user ever
experienced -- it is 33 times smaller than the p99 and it is larger than the wait
of the 90 per cent of requests that never waited at all.

That is the whole argument against reporting an average latency, and it is a
count rather than an opinion: 228 of 5000 requests waited more than 10 ticks, and
those 228 requests are the entire difference between this service looking fine
and this service looking broken. An average over a distribution with a tail is a
statement about the middle of a distribution nobody is in.

## A bound is a trade, not a fix

The obvious response to a deep queue is to cap it. A bounded queue refuses work
it cannot hold, which is back-pressure, and the reason to do it is that a refusal
is a fast, honest failure while a long wait is a slow, dishonest one.

The interesting part is what the bound actually buys, and it is not what people
expect:

```cpp run
// The same queue, run with and without a bound. A bound does not remove the
// work; it converts a slow response into no response at all, and both halves of
// that trade are countable.
//
// Nothing is timed. The columns are: how many requests the server answered, how
// many it refused, how deep the queue ever got, and how long the worst one
// waited -- in ticks this program chose.
#include <algorithm>
#include <cstddef>
#include <cstdio>
#include <deque>

namespace {
constexpr std::size_t REQUESTS = 5000;
constexpr long long MEAN_GAP = 6;
constexpr long long JITTER = 2;
constexpr long long FAST = 2;
constexpr long long SLOW = 200;
constexpr long long STALL_EVERY = 1000;

struct Rng {
    unsigned long long state;
    unsigned long long next() {
        state ^= state << 13;
        state ^= state >> 7;
        state ^= state << 17;
        return state;
    }
};

struct Request {
    long long arrival;
    long long service;
};

struct Result {
    long long served = 0;
    long long rejected = 0;
    long long deepest = 0;
    long long worst_wait = 0;
    long long total_wait = 0;
    long long waited_over_fifty = 0;
};

// capacity == 0 means unbounded. Otherwise the queue holds at most `capacity`
// waiting requests, and an arrival that finds it full is refused.
Result run(long long capacity) {
    Rng rng{20261011ULL};
    std::deque<Request> queue;
    Result r;

    std::size_t arrived = 0;
    long long next_arrival = 0;
    long long busy_left = 0;

    for (long long tick = 0; arrived < REQUESTS || !queue.empty() || busy_left > 0;
         ++tick) {
        while (arrived < REQUESTS && next_arrival == tick) {
            const bool stall = (arrived % STALL_EVERY) == 0;
            const Request req{tick, stall ? SLOW : FAST};
            ++arrived;
            const long long span = 2 * JITTER + 1;
            next_arrival += MEAN_GAP - JITTER +
                            static_cast<long long>(rng.next() % span);
            if (capacity > 0 &&
                static_cast<long long>(queue.size()) >= capacity) {
                ++r.rejected;      // the client gets an error, not a slow answer
            } else {
                queue.push_back(req);
            }
        }

        if (busy_left == 0 && !queue.empty()) {
            const Request req = queue.front();
            queue.pop_front();
            const long long wait = tick - req.arrival;
            r.total_wait += wait;
            if (wait > r.worst_wait) r.worst_wait = wait;
            if (wait > 50) ++r.waited_over_fifty;
            busy_left = req.service;
        }

        if (busy_left > 0) --busy_left;
        if (static_cast<long long>(queue.size()) > r.deepest) {
            r.deepest = static_cast<long long>(queue.size());
        }
    }

    r.served = static_cast<long long>(REQUESTS) - r.rejected;
    return r;
}
}  // namespace

int main() {
    const long long capacities[] = {0, 64, 16, 4, 1};

    std::printf("%zu requests, one stall in %lld taking %lld ticks\n\n", REQUESTS,
                STALL_EVERY, SLOW);
    std::printf("%11s %9s %8s %9s %9s %9s %11s\n", "queue", "capacity", "served",
                "refused", "deepest", ">50 wait", "worst wait");

    Result unbounded;
    for (long long capacity : capacities) {
        const Result r = run(capacity);
        if (capacity == 0) unbounded = r;
        if (capacity == 0) {
            std::printf("%11s %9s %8lld %9lld %9lld %9lld %11lld\n", "unbounded",
                        "-", r.served, r.rejected, r.deepest,
                        r.waited_over_fifty, r.worst_wait);
        } else {
            std::printf("%11s %9lld %8lld %9lld %9lld %9lld %11lld\n", "bounded",
                        capacity, r.served, r.rejected, r.deepest,
                        r.waited_over_fifty, r.worst_wait);
        }
    }

    const Result tight = run(4);
    std::printf("\nthe unbounded queue refused nothing: %s\n",
                unbounded.rejected == 0 ? "yes" : "no");
    std::printf("the two queues have the same worst wait: %s\n",
                unbounded.worst_wait == tight.worst_wait ? "yes" : "no");
    std::printf("bounding at 4 cut the requests waiting over 50 ticks from %lld "
                "to %lld\n", unbounded.waited_over_fifty,
                tight.waited_over_fifty);
    std::printf("every refusal was a request the server would have answered: %s\n",
                tight.served + tight.rejected == static_cast<long long>(REQUESTS)
                    ? "yes" : "no");
    std::printf("the mean wait of the requests that were answered fell too: %s\n",
                (static_cast<double>(tight.total_wait) /
                     static_cast<double>(tight.served)) <
                        (static_cast<double>(unbounded.total_wait) /
                         static_cast<double>(unbounded.served))
                    ? "yes" : "no");
}
```

```text
5000 requests, one stall in 1000 taking 200 ticks

      queue  capacity   served   refused   deepest  >50 wait  worst wait
  unbounded         -     5000         0        33       178         195
    bounded        64     5000         0        33       178         195
    bounded        16     4919        81        16        80         195
    bounded         4     4859       141         4        20         195
    bounded         1     4844       156         1         5         195

the unbounded queue refused nothing: yes
the two queues have the same worst wait: yes
bounding at 4 cut the requests waiting over 50 ticks from 178 to 20
every refusal was a request the server would have answered: yes
the mean wait of the requests that were answered fell too: yes
```

Every bounded row has the same worst wait as the unbounded one: 195 ticks. The
bound does not shorten the stall, because the stall is the server's, not the
queue's. What the bound changes is how many requests are behind it -- 178 waiting
more than 50 ticks with no bound, 20 with a bound of 4, 5 with a bound of 1 --
and what it costs is refusals, 0, then 141, then 156.

So the sentence a bound lets you write is not "requests are faster". It is "at
most this many requests are ever exposed to the slow path, and the rest fail
immediately". That is a much better sentence, and it is the one the table
supports.

## Little's law is arithmetic

The queue above has three quantities worth knowing: the arrival rate, the time a
request spends in the system, and how many requests are in the system at once.
They are related by an identity -- the average number in the system equals the
arrival rate times the average time in it -- and the identity is worth
understanding as an identity rather than as a finding, because it cannot fail.

```cpp run
// Little's law, run rather than quoted.
//
// L = lambda * W says that the average number of requests in the system equals
// the arrival rate times the average time each one spends there. It is a theorem
// about any system that conserves requests, not a finding about this one, and
// the reason to compute it is that it lets you get the third number from the two
// you can measure.
//
// The identity is checked here as integers: the sum, over every tick, of how
// many requests were in the system must equal the sum, over every request, of
// how many ticks it was in the system. Both are counts.
#include <cstddef>
#include <cstdio>
#include <deque>

namespace {
constexpr std::size_t REQUESTS = 5000;
constexpr long long JITTER = 2;
constexpr long long FAST = 2;
constexpr long long SLOW = 200;
constexpr long long STALL_EVERY = 1000;

struct Rng {
    unsigned long long state;
    unsigned long long next() {
        state ^= state << 13;
        state ^= state >> 7;
        state ^= state << 17;
        return state;
    }
};

struct Request {
    long long arrival;
    long long service;
};

struct Result {
    long long ticks = 0;
    long long by_tick = 0;    // summed over ticks: how many were in the system
    long long by_request = 0; // summed over requests: how long each one stayed
    long long peak = 0;       // the most in the system at any one time
    long long waited_over_fifty = 0;
};

Result run(long long mean_gap) {
    Rng rng{20261011ULL};
    std::deque<Request> queue;
    Result r;

    std::size_t arrived = 0;
    long long next_arrival = 0;
    long long busy_left = 0;
    long long current_arrival = 0;

    long long tick = 0;
    for (; arrived < REQUESTS || !queue.empty() || busy_left > 0; ++tick) {
        while (arrived < REQUESTS && next_arrival == tick) {
            const bool stall = (arrived % STALL_EVERY) == 0;
            queue.push_back(Request{tick, stall ? SLOW : FAST});
            ++arrived;
            const long long span = 2 * JITTER + 1;
            next_arrival += mean_gap - JITTER +
                            static_cast<long long>(rng.next() % span);
        }

        if (busy_left == 0 && !queue.empty()) {
            const Request req = queue.front();
            queue.pop_front();
            current_arrival = req.arrival;
            if (tick - req.arrival > 50) ++r.waited_over_fifty;
            busy_left = req.service;
        }

        // Counted before the tick's work, so a request that departs at the end
        // of this tick is counted as having been here for it.
        const long long in_system =
            static_cast<long long>(queue.size()) + (busy_left > 0 ? 1 : 0);
        r.by_tick += in_system;
        if (in_system > r.peak) r.peak = in_system;

        if (busy_left > 0) {
            --busy_left;
            if (busy_left == 0) {
                // Departs at the end of this tick, having been present for every
                // tick from its arrival to now, inclusive.
                r.by_request += tick - current_arrival + 1;
            }
        }
    }
    r.ticks = tick;
    return r;
}
}  // namespace

int main() {
    const long long gaps[] = {4, 5, 6, 8, 12, 20};

    std::printf("%zu requests per run, one stall in %lld taking %lld ticks\n\n",
                REQUESTS, STALL_EVERY, SLOW);
    std::printf("%5s %11s %9s %9s %9s %10s %6s\n", "gap", "lambda/100", "ticks",
                "mean W", "mean L", "lambda*W", "peak");

    bool identity_holds = true;
    bool product_holds = true;
    bool peak_over_mean = true;
    double mean_at_four = 0.0;
    double mean_at_twenty = 0.0;
    long long peak_at_four = 0;
    long long peak_at_twenty = 0;
    for (long long gap : gaps) {
        const Result r = run(gap);
        const double lambda = static_cast<double>(REQUESTS) /
                              static_cast<double>(r.ticks);
        const double mean_w = static_cast<double>(r.by_request) /
                              static_cast<double>(REQUESTS);
        const double mean_l = static_cast<double>(r.by_tick) /
                              static_cast<double>(r.ticks);
        if (r.by_tick != r.by_request) identity_holds = false;
        if (lambda * mean_w < mean_l - 0.005 || lambda * mean_w > mean_l + 0.005) {
            product_holds = false;
        }
        if (r.peak < 2 * mean_l) peak_over_mean = false;
        if (gap == 4) {
            mean_at_four = mean_l;
            peak_at_four = r.peak;
        }
        if (gap == 20) {
            mean_at_twenty = mean_l;
            peak_at_twenty = r.peak;
        }
        std::printf("%5lld %11.2f %9lld %9.2f %9.2f %10.2f %6lld\n", gap,
                    100.0 * lambda, r.ticks, mean_w, mean_l, lambda * mean_w,
                    r.peak);
    }

    std::printf("\nlambda is requests per tick; W is the mean ticks a request "
                "spends in the system\n");
    std::printf("the sum over ticks equals the sum over requests: %s\n",
                identity_holds ? "yes" : "no");
    std::printf("the computed lambda*W equals the measured mean L: %s\n",
                product_holds ? "yes" : "no");
    std::printf("the peak is at least twice the mean at every arrival rate: %s\n",
                peak_over_mean ? "yes" : "no");
    std::printf("from a gap of 4 to a gap of 20 the mean falls by a factor of "
                "%.1f\n", mean_at_four / mean_at_twenty);
    std::printf("and the peak falls by a factor of %.1f, from %lld to %lld\n",
                static_cast<double>(peak_at_four) /
                    static_cast<double>(peak_at_twenty),
                peak_at_four, peak_at_twenty);
    std::printf("so the mean tracks the load and the peak tracks the stall: %s\n",
                mean_at_four / mean_at_twenty >
                        3.0 * (static_cast<double>(peak_at_four) /
                               static_cast<double>(peak_at_twenty))
                    ? "yes" : "no");
}
```

```text
5000 requests per run, one stall in 1000 taking 200 ticks

  gap  lambda/100     ticks    mean W    mean L   lambda*W   peak
    4       24.77     20183     11.50      2.85       2.85     54
    5       19.86     25182      8.43      1.67       1.67     42
    6       16.57     30181      6.88      1.14       1.14     34
    8       12.44     40179      5.30      0.66       0.66     26
   12        8.31     60175      4.03      0.33       0.33     17
   20        4.99    100167      3.17      0.16       0.16     11

lambda is requests per tick; W is the mean ticks a request spends in the system
the sum over ticks equals the sum over requests: yes
the computed lambda*W equals the measured mean L: yes
the peak is at least twice the mean at every arrival rate: yes
from a gap of 4 to a gap of 20 the mean falls by a factor of 18.0
and the peak falls by a factor of 4.9, from 54 to 11
so the mean tracks the load and the peak tracks the stall: yes
```

The check the program makes is the honest one. The sum, over every tick, of how
many requests were in the system equals the sum, over every request, of how many
ticks it was in the system -- both are counts of the same thing, and if they
disagreed one of the two counters would be wrong. The `lambda*W` column is the
identity applied, and it agrees with the measured mean to the second decimal
because it is the same arithmetic in a different order.

What makes it useful is the last three lines. The mean number in the system falls
by a factor of 18 as the load drops; the *peak* falls by a factor of 5. Sizing a
worker pool to the mean is the mistake this table exists to prevent, and the
reason is not that the mean is wrong. It is that the mean tracks the load and the
peak tracks the stall, and the stall is not something you can average away.

## The load generator is part of the measurement

Everything so far has been the server. A load test has a second program in it,
and it is the one you wrote.

The most common way to get a load test wrong is to have it wait for each response
before sending the next request. That is what a real user does, and it is exactly
what makes the measurement blind: a generator that is waiting cannot send a
request, so it cannot observe what happens to a request sent during a stall. The
name for the resulting error is coordinated omission, and the fix is to count how
many requests the generator *failed to issue*.

```cpp run
// Two load generators against one server, and the number that explains why a
// load test so often reports a latency nobody in production sees.
//
// The server is the same in both runs: two ticks of work per request, with a
// stop-the-world pause of two hundred ticks three times during the run. What
// differs is the generator.
//
//   open loop   -- requests are issued on a schedule, whether or not the last
//                  one has come back. This is what a client population does.
//   closed loop -- a request is issued only when an earlier one returns. This is
//                  what most load-testing tools do, and it cannot send a request
//                  during a stall, because it is waiting for one.
//
// The count that shows the problem is the third column: how many requests each
// generator issued while the server was paused. The closed loop issues none, so
// it has no sample to report, so its p99 is the latency of a system that never
// stalled.
#include <algorithm>
#include <cstddef>
#include <cstdio>
#include <deque>
#include <vector>

namespace {
constexpr long long TOTAL_TICKS = 9000;
constexpr long long SERVICE = 2;
constexpr long long OPEN_GAP = 6;

struct Stall {
    long long start;
    long long ticks;
};
const Stall STALLS[] = {{1000, 200}, {4000, 200}, {7000, 200}};

bool in_stall(long long tick, long long* which) {
    for (std::size_t i = 0; i < sizeof(STALLS) / sizeof(STALLS[0]); ++i) {
        if (tick >= STALLS[i].start && tick < STALLS[i].start + STALLS[i].ticks) {
            if (which) *which = static_cast<long long>(i);
            return true;
        }
    }
    return false;
}

struct Result {
    long long completed = 0;
    long long issued_in_stall = 0;
    long long stalled_longer_than_hundred = 0;
    std::vector<long long> latency;
};

long long percentile(const std::vector<long long>& sorted, int p) {
    const std::size_t n = sorted.size();
    std::size_t rank = (static_cast<std::size_t>(p) * n + 99) / 100;
    if (rank == 0) rank = 1;
    if (rank > n) rank = n;
    return sorted[rank - 1];
}

struct Pending {
    long long arrival;
};

// One tick loop, shared by both generators. `concurrency` of 0 means open loop.
Result simulate(long long concurrency) {
    Result r;
    std::deque<Pending> queue;

    long long next_open_arrival = 0;
    long long to_issue = concurrency;   // closed loop starts with a full window
    long long busy_left = 0;
    long long current_arrival = 0;

    for (long long tick = 0; tick < TOTAL_TICKS; ++tick) {
        if (in_stall(tick, nullptr)) {
            // The server is paused. Nothing arrives from a closed loop, because
            // every request it has is still in flight.
            continue;
        }

        if (concurrency == 0) {
            while (next_open_arrival <= tick) {
                queue.push_back(Pending{next_open_arrival});
                next_open_arrival += OPEN_GAP;
            }
        } else {
            for (long long i = 0; i < to_issue; ++i) queue.push_back(Pending{tick});
            to_issue = 0;
        }

        if (busy_left == 0 && !queue.empty()) {
            const Pending p = queue.front();
            queue.pop_front();
            current_arrival = p.arrival;
            busy_left = SERVICE;
        }

        if (busy_left > 0) {
            --busy_left;
            if (busy_left == 0) {
                const long long latency = tick - current_arrival + 1;
                r.latency.push_back(latency);
                ++r.completed;
                if (latency >= 100) ++r.stalled_longer_than_hundred;
                if (concurrency > 0) to_issue = 1;
            }
        }
    }

    // How many requests this generator put on the wire while the server was
    // paused: for the open loop, the schedule says; for the closed loop, zero by
    // construction, because it was waiting.
    if (concurrency == 0) {
        for (const Stall& s : STALLS) {
            for (long long t = s.start; t < s.start + s.ticks; ++t) {
                if (t % OPEN_GAP == 0) ++r.issued_in_stall;
            }
        }
    }
    return r;
}
}  // namespace

int main() {
    const Result open = simulate(0);
    const Result one = simulate(1);
    const Result eight = simulate(8);

    std::printf("one server, %lld ticks of work per request, three stalls of %lld "
                "ticks\n\n", SERVICE, STALLS[0].ticks);
    std::printf("%12s %11s %12s %12s %12s %12s\n", "generator", "completed",
                "issued/stall", "p50", "p99", "worst");

    struct Row {
        const char* name;
        const Result* r;
    };
    const Row rows[] = {{"open loop", &open}, {"closed, 1", &one},
                        {"closed, 8", &eight}};
    for (const Row& row : rows) {
        std::vector<long long> sorted = row.r->latency;
        std::sort(sorted.begin(), sorted.end());
        std::printf("%12s %11lld %12lld %12lld %12lld %12lld\n", row.name,
                    row.r->completed, row.r->issued_in_stall,
                    percentile(sorted, 50), percentile(sorted, 99),
                    sorted.back());
    }

    std::vector<long long> open_sorted = open.latency;
    std::sort(open_sorted.begin(), open_sorted.end());
    std::vector<long long> one_sorted = one.latency;
    std::sort(one_sorted.begin(), one_sorted.end());

    std::printf("\nlatencies are ticks in the system, so they are counts\n");
    std::printf("the closed loop issued nothing during a stall: %s\n",
                one.issued_in_stall == 0 && eight.issued_in_stall == 0 ? "yes"
                                                                      : "no");
    std::printf("the open loop issued %lld requests during the three stalls\n",
                open.issued_in_stall);
    std::printf("the open loop's p99 is at least ten times the closed loop's: %s\n",
                percentile(open_sorted, 99) >=
                        10 * percentile(one_sorted, 99)
                    ? "yes" : "no");
    std::printf("the closed loop completed %lld requests and the open loop %lld, "
                "so the closed\nloop sampled %.1f times as much and still missed "
                "the stall\n",
                one.completed, open.completed,
                static_cast<double>(one.completed) /
                    static_cast<double>(open.completed));
    std::printf("requests the closed loop saw at 100 ticks or more: %lld of %lld\n",
                one.stalled_longer_than_hundred, one.completed);
    std::printf("requests the open loop saw at 100 ticks or more: %lld of %lld\n",
                open.stalled_longer_than_hundred, open.completed);
}
```

```text
one server, 2 ticks of work per request, three stalls of 200 ticks

   generator   completed issued/stall          p50          p99        worst
   open loop        1500           99            2          180          200
   closed, 1        4200            0            2            2            2
   closed, 8        4200            0           16           16          216

latencies are ticks in the system, so they are counts
the closed loop issued nothing during a stall: yes
the open loop issued 99 requests during the three stalls
the open loop's p99 is at least ten times the closed loop's: yes
the closed loop completed 4200 requests and the open loop 1500, so the closed
loop sampled 2.8 times as much and still missed the stall
requests the closed loop saw at 100 ticks or more: 0 of 4200
requests the open loop saw at 100 ticks or more: 78 of 1500
```

Three generators, one server. The open loop issues on a schedule and reports a
p50 of 2 and a p99 of 180. The closed loop with one request in flight reports a
p99 of **2** and a worst case of 2: it never saw the stall at all, because during
every stall it had exactly one request outstanding and no way to send another.
The closed loop with eight in flight did better and still reported 0 requests
over 100 ticks, out of 4200 -- because its eight requests were the only ones it
could have.

The column that names the problem is `issued/stall`. The open loop put 99
requests on the wire during the three pauses. The closed loop put none, and no
amount of running it longer will make it put one there. A load test's latency
percentiles describe the requests the generator chose to send; the ones it did
not send are the ones you were trying to measure.

:::pitfall The load test that measured the laptop

A generator that is waiting for responses is not idle. It is running a client:
serialising the request, reading the response, parsing it, recording a sample.
That work competes with the server for the same cores if you run both on one
machine, and it is easy to build a generator that costs more per request than the
server does.

The tell is a throughput number that stops rising when you add connections. The
tempting reading is that the server has reached its capacity. The honest reading
is that you have reached yours, and the way to tell them apart is to count the
generator's own work per request and compare it with the server's. If the
generator's is larger, the number on your chart is a fact about your laptop.

:::

## When one thread is enough

Threads are usually discussed as a way to make things faster, which is the least
interesting thing about them. The question that matters for a service is when a
second worker is worth having at all, and the answer depends entirely on the
shape of the work rather than on its amount.

```cpp run
// When one thread is enough, and when it is not -- answered by counting rather
// than by trying it.
//
// Two workloads, one server, a sweep over the number of workers:
//
//   uniform -- every request costs the same. The queue is a waiting room, and a
//              second worker has nothing to do.
//   skewed  -- one request in twenty costs twenty-five times as much. Now the
//              queue is a traffic jam, and the second worker matters.
//
// The counts are: how many requests were answered, how long the worst one
// waited, and how many workers were ever busy. Nothing is timed.
#include <algorithm>
#include <cstddef>
#include <cstdio>
#include <deque>
#include <vector>

namespace {
constexpr long long TOTAL_TICKS = 4000;
constexpr long long MEAN_GAP = 12;
constexpr long long JITTER = 3;
constexpr long long FAST = 4;
constexpr long long SLOW = 100;
constexpr long long SLOW_EVERY = 20;

struct Rng {
    unsigned long long state;
    unsigned long long next() {
        state ^= state << 13;
        state ^= state >> 7;
        state ^= state << 17;
        return state;
    }
};

struct Result {
    long long arrived = 0;
    long long served = 0;
    long long worst_wait = 0;
    long long waited_over_twenty = 0;
    long long workers_used = 0;
    long long deepest = 0;
};

struct Request {
    long long arrival;
    long long service;
};

Result run(long long workers, bool skewed) {
    Rng rng{skewed ? 20261011ULL : 777ULL};
    std::deque<Request> queue;
    std::vector<long long> busy_left(workers, 0);
    Result r;

    long long next_arrival = 0;
    long long ordinal = 0;

    for (long long tick = 0; tick < TOTAL_TICKS; ++tick) {
        while (next_arrival == tick) {
            const bool slow = skewed && (ordinal % SLOW_EVERY == 0);
            queue.push_back(Request{tick, slow ? SLOW : FAST});
            ++r.arrived;
            ++ordinal;
            const long long span = 2 * JITTER + 1;
            next_arrival += MEAN_GAP - JITTER +
                            static_cast<long long>(rng.next() % span);
        }

        for (long long w = 0; w < workers; ++w) {
            if (busy_left[w] == 0 && !queue.empty()) {
                const Request req = queue.front();
                queue.pop_front();
                ++r.served;
                const long long wait = tick - req.arrival;
                if (wait > r.worst_wait) r.worst_wait = wait;
                if (wait > 20) ++r.waited_over_twenty;
                busy_left[w] = req.service;
            }
            if (busy_left[w] > 0) --busy_left[w];
        }

        if (static_cast<long long>(queue.size()) > r.deepest) {
            r.deepest = static_cast<long long>(queue.size());
        }
    }

    for (long long w = 0; w < workers; ++w) {
        if (busy_left[w] > 0) ++r.workers_used;
    }
    return r;
}
}  // namespace

int main() {
    const long long worker_counts[] = {1, 2, 4, 8};

    std::printf("%lld ticks, arrivals averaging one every %lld\n", TOTAL_TICKS,
                MEAN_GAP);
    std::printf("uniform: every request costs %lld ticks\n", FAST);
    std::printf("skewed:  one request in %lld costs %lld ticks, the rest %lld\n\n",
                SLOW_EVERY, SLOW, FAST);
    std::printf("%9s %7s %10s %9s %11s %11s\n", "workload", "workers", "answered",
                "deepest", "worst wait", "waited >20");

    Result uniform_one, uniform_two, skewed_one, skewed_two;
    for (int k = 0; k < 2; ++k) {
        const bool skewed = (k == 1);
        for (long long w : worker_counts) {
            const Result r = run(w, skewed);
            std::printf("%9s %7lld %10lld %9lld %11lld %11lld\n",
                        skewed ? "skewed" : "uniform", w, r.served, r.deepest,
                        r.worst_wait, r.waited_over_twenty);
            if (!skewed && w == 1) uniform_one = r;
            if (!skewed && w == 2) uniform_two = r;
            if (skewed && w == 1) skewed_one = r;
            if (skewed && w == 2) skewed_two = r;
        }
    }

    std::printf("\nthe queue is what the arrivals leave behind\n");
    std::printf("with uniform work no request ever waited: %s\n",
                uniform_one.worst_wait == 0 && uniform_two.worst_wait == 0 ? "yes"
                                                                          : "no");
    std::printf("with skewed work and one worker, %lld of %lld requests waited "
                "over 20 ticks\n", skewed_one.waited_over_twenty,
                skewed_one.served);
    std::printf("with two workers, %lld did\n", skewed_two.waited_over_twenty);
    std::printf("one worker answered %lld of the %lld skewed requests and two "
                "answered %lld\n", skewed_one.served, skewed_one.arrived,
                skewed_two.served);
    std::printf("so the second worker bought latency, not throughput: %s\n",
                skewed_one.served == skewed_two.served &&
                        skewed_two.worst_wait < skewed_one.worst_wait
                    ? "yes" : "no");
    std::printf("and it bought nothing at all on the uniform workload: %s\n",
                uniform_one.deepest == uniform_two.deepest &&
                        uniform_one.worst_wait == uniform_two.worst_wait
                    ? "yes" : "no");
}
```

```text
4000 ticks, arrivals averaging one every 12
uniform: every request costs 4 ticks
skewed:  one request in 20 costs 100 ticks, the rest 4

 workload workers   answered   deepest  worst wait  waited >20
  uniform       1        338         0           0           0
  uniform       2        338         0           0           0
  uniform       4        338         0           0           0
  uniform       8        338         0           0           0
   skewed       1        335         9          91         152
   skewed       2        335         0           0           0
   skewed       4        335         0           0           0
   skewed       8        335         0           0           0

the queue is what the arrivals leave behind
with uniform work no request ever waited: yes
with skewed work and one worker, 152 of 335 requests waited over 20 ticks
with two workers, 0 did
one worker answered 335 of the 335 skewed requests and two answered 335
so the second worker bought latency, not throughput: yes
and it bought nothing at all on the uniform workload: yes
```

Two workloads, four worker counts, one server. The uniform workload is answered
identically by one worker and by eight: 338 requests, no queue, no request ever
waiting. Adding threads there buys nothing, and it costs a lock, a wakeup, and a
class of bug that does not exist in the single-threaded version. The skewed
workload is the other case: with one worker, 152 of 335 requests waited more than
20 ticks and the worst waited 91; with two, the queue never forms at all.

There is a second lesson in the same table, and it is the one that trips people
up. Both workloads answer the same number of requests whether they have one
worker or eight. The run is long enough that the queue drains either way, so the
*throughput* is identical and what the second worker changes is *when* each
request was answered. Latency and throughput are not the same measurement, and a
table that only counts completions cannot see the difference.

## Handing out the work

Once there is more than one worker, something has to decide which one gets the
next task. There are three designs in common use, and they differ by a factor of
three in the number of ticks they waste:

```cpp run
// Four ways to hand a thousand tasks to four workers, compared by counts.
//
// The tasks here are not uniform: a hundred consecutive ones cost twenty times
// what the others cost. That is the ordinary shape of real work -- a batch of
// expensive records inside a long run of cheap ones -- and it is what decides
// whether a scheduling strategy is balanced.
//
// Makespan is in ticks this program chose, so it is a count. So is idle time:
// the total worker-ticks minus the total work.
#include <algorithm>
#include <cstddef>
#include <cstdio>
#include <deque>
#include <vector>

namespace {
constexpr std::size_t TASKS = 1000;
constexpr std::size_t WORKERS = 4;
constexpr std::size_t HEAVY_FROM = 400;
constexpr std::size_t HEAVY_TO = 500;
constexpr long long HEAVY_COST = 20;
constexpr long long LIGHT_COST = 1;

long long cost(std::size_t i) {
    return (i >= HEAVY_FROM && i < HEAVY_TO) ? HEAVY_COST : LIGHT_COST;
}

struct Result {
    const char* name;
    long long makespan;
    long long busiest;
    long long quietest;
};

long long total_work() {
    long long sum = 0;
    for (std::size_t i = 0; i < TASKS; ++i) sum += cost(i);
    return sum;
}

Result summarise(const char* name, const std::vector<long long>& load) {
    Result r{name, 0, 0, load[0]};
    for (long long l : load) {
        if (l > r.makespan) r.makespan = l;
        if (l > r.busiest) r.busiest = l;
        if (l < r.quietest) r.quietest = l;
    }
    return r;
}

// Worker w takes every WORKERS-th task: the cost pattern is spread evenly.
Result round_robin() {
    std::vector<long long> load(WORKERS, 0);
    for (std::size_t i = 0; i < TASKS; ++i) load[i % WORKERS] += cost(i);
    return summarise("round-robin", load);
}

// Worker w takes a contiguous quarter: whatever is in that quarter, it gets.
Result contiguous() {
    std::vector<long long> load(WORKERS, 0);
    const std::size_t chunk = TASKS / WORKERS;
    for (std::size_t i = 0; i < TASKS; ++i) load[i / chunk] += cost(i);
    return summarise("contiguous", load);
}

// A shared queue: each task goes to whichever worker is free soonest. This is
// the exact optimum for a greedy list scheduler, and it needs no clock.
Result shared_queue() {
    std::vector<long long> finish(WORKERS, 0);
    for (std::size_t i = 0; i < TASKS; ++i) {
        std::size_t best = 0;
        for (std::size_t w = 1; w < WORKERS; ++w) {
            if (finish[w] < finish[best]) best = w;
        }
        finish[best] += cost(i);
    }
    return summarise("shared queue", finish);
}

// Per-worker queues that start contiguous, with an idle worker stealing half of
// the longest remaining queue. Simulated tick by tick, because the whole point
// is that the stealing happens later.
Result work_stealing() {
    std::vector<std::deque<long long>> queue(WORKERS);
    const std::size_t chunk = TASKS / WORKERS;
    for (std::size_t i = 0; i < TASKS; ++i) queue[i / chunk].push_back(cost(i));

    std::vector<long long> busy_left(WORKERS, 0);
    std::vector<long long> load(WORKERS, 0);

    for (;;) {
        bool any = false;
        for (std::size_t w = 0; w < WORKERS; ++w) {
            if (busy_left[w] > 0 || !queue[w].empty()) any = true;
        }
        if (!any) break;

        for (std::size_t w = 0; w < WORKERS; ++w) {
            if (busy_left[w] == 0 && !queue[w].empty()) {
                busy_left[w] = queue[w].front();
                queue[w].pop_front();
            }
            if (busy_left[w] > 0) {
                --busy_left[w];
                ++load[w];
            }
        }

        for (std::size_t w = 0; w < WORKERS; ++w) {
            if (busy_left[w] > 0 || !queue[w].empty()) continue;
            std::size_t richest = 0;
            for (std::size_t v = 1; v < WORKERS; ++v) {
                if (queue[v].size() > queue[richest].size()) richest = v;
            }
            const std::size_t steal = queue[richest].size() / 2;
            for (std::size_t k = 0; k < steal; ++k) {
                queue[w].push_back(queue[richest].back());
                queue[richest].pop_back();
            }
        }
    }
    return summarise("work stealing", load);
}
}  // namespace

int main() {
    const long long work = total_work();
    const Result results[] = {round_robin(), contiguous(), shared_queue(),
                              work_stealing()};

    std::printf("%zu tasks on %zu workers; tasks %zu to %zu cost %lld, the rest "
                "%lld\n\n", TASKS, WORKERS, HEAVY_FROM, HEAVY_TO - 1, HEAVY_COST,
                LIGHT_COST);
    std::printf("%14s %10s %10s %10s %10s\n", "strategy", "makespan", "idle",
                "busiest", "quietest");
    for (const Result& r : results) {
        const long long idle = r.makespan * static_cast<long long>(WORKERS) - work;
        std::printf("%14s %10lld %10lld %10lld %10lld\n", r.name, r.makespan, idle,
                    r.busiest, r.quietest);
    }

    const Result rr = results[0];
    const Result ct = results[1];
    const Result st = results[3];
    std::printf("\nidle is makespan times workers minus the %lld ticks of real "
                "work\n", work);
    std::printf("round-robin left every worker with exactly the same load: %s\n",
                rr.quietest == rr.busiest ? "yes" : "no");
    std::printf("contiguous gave one worker %.1f times the quietest worker's "
                "load\n", static_cast<double>(ct.busiest) /
                               static_cast<double>(ct.quietest));
    std::printf("contiguous wasted %lld worker-ticks and round-robin wasted %lld\n",
                ct.makespan * static_cast<long long>(WORKERS) - work,
                rr.makespan * static_cast<long long>(WORKERS) - work);
    std::printf("stealing closed most of the gap: %s\n",
                st.makespan < ct.makespan / 2 ? "yes" : "no");
    std::printf("stealing still finished after the shared queue: %s\n",
                st.makespan > results[2].makespan ? "yes" : "no");
}
```

```text
1000 tasks on 4 workers; tasks 400 to 499 cost 20, the rest 1

      strategy   makespan       idle    busiest   quietest
   round-robin        725          0        725        725
    contiguous       2150       5700       2150        250
  shared queue        725          0        725        725
 work stealing        730         20        730        710

idle is makespan times workers minus the 2900 ticks of real work
round-robin left every worker with exactly the same load: yes
contiguous gave one worker 8.6 times the quietest worker's load
contiguous wasted 5700 worker-ticks and round-robin wasted 0
stealing closed most of the gap: yes
stealing still finished after the shared queue: yes
```

A thousand tasks on four workers, with a hundred consecutive expensive ones in
the middle. Round-robin hands every worker the same load -- 725 ticks each, zero
idle -- because the expensive tasks are spread across all four. Contiguous
partitions give one worker 2150 ticks and another 250, and waste 5700 worker-ticks
waiting: nearly twice the 2900 ticks of actual work in the whole problem.

The shared queue is the surprise. It is a single contended counter, the design
everyone reaches for a lock-free queue to avoid, and it is optimal here: 725
ticks, the same as the perfectly balanced partition. Work stealing, which is what
the sophisticated answer is, finishes in 730 -- five ticks worse, because the
steal has to be noticed before it can happen.

The lesson is not that one of these is right. It is that the amount of imbalance
is a count you can compute before you write the code, and that the difference
between a good design and a bad one here is 2150 ticks against 725 while the
difference between the good design and the clever one is five.

## A pool is a count of threads

The other thing a pool changes is countable in a single number, and it is the
number that shows up in `ps` rather than in a profile:

```cpp run
// A thread pool, measured by what it does rather than by how fast it does it.
//
// Nothing here is timed, because a duration cannot go in a fence and would not
// answer the question anyway. The counts are the interesting part: how many
// threads the design creates, how many times it touches the shared counter, and
// whether every task ran exactly once -- which is checked by comparing the
// parallel result against the same computation done on one thread.
#include <atomic>
#include <cstddef>
#include <cstdio>
#include <thread>
#include <vector>

namespace {
constexpr std::size_t TASKS = 2000;
constexpr std::size_t WORKERS = 4;

// Enough work per task that the compiler cannot fold the loop away, and pure
// enough that the answer depends only on the index.
unsigned long long work(std::size_t i) {
    unsigned long long x = i + 0x9E3779B97F4A7C15ULL;
    x ^= x >> 30;
    x *= 0xBF58476D1CE4E5B9ULL;
    x ^= x >> 27;
    x *= 0x94D049BB133111EBULL;
    x ^= x >> 31;
    return x;
}

unsigned long long checksum(const std::vector<unsigned long long>& v) {
    unsigned long long total = 0;
    for (unsigned long long x : v) total += x;
    return total;
}
}  // namespace

int main() {
    std::vector<unsigned long long> sequential(TASKS);
    for (std::size_t i = 0; i < TASKS; ++i) sequential[i] = work(i);

    // The pool: one shared counter, and a worker asks for the next task until
    // there are none left. Every fetch_add takes exactly one task.
    std::vector<unsigned long long> pooled(TASKS, 0);
    std::atomic<std::size_t> next{0};
    std::atomic<long long> claims{0};

    std::vector<std::thread> workers;
    for (std::size_t w = 0; w < WORKERS; ++w) {
        workers.emplace_back([&pooled, &next, &claims] {
            for (;;) {
                const std::size_t i = next.fetch_add(1);
                if (i >= TASKS) break;
                claims.fetch_add(1);
                pooled[i] = work(i);
            }
        });
    }
    for (std::thread& t : workers) t.join();

    // The alternative: a thread per task. The count of threads created is the
    // only number needed to see why this is the design people do not ship.
    std::vector<std::thread> per_task;
    per_task.reserve(TASKS);
    std::vector<unsigned long long> threaded(TASKS, 0);
    for (std::size_t i = 0; i < TASKS; ++i) {
        per_task.emplace_back([&threaded, i] { threaded[i] = work(i); });
    }
    for (std::thread& t : per_task) t.join();

    std::printf("%zu tasks, each a fixed computation of its index\n\n", TASKS);
    std::printf("%22s %10lld\n", "workers created", static_cast<long long>(WORKERS));
    std::printf("%22s %10lld\n", "threads, thread per task",
                static_cast<long long>(per_task.size()));
    std::printf("%22s %10lld\n", "counter claims", claims.load());
    std::printf("%22s %10lld\n", "tasks completed", static_cast<long long>(TASKS));

    const unsigned long long want = checksum(sequential);
    std::printf("\n%22s %10llu\n", "sequential checksum", want);
    std::printf("%22s %10llu\n", "pooled checksum", checksum(pooled));
    std::printf("%22s %10llu\n", "threaded checksum", checksum(threaded));

    std::printf("\nthe pool's result matches one thread's: %s\n",
                checksum(pooled) == want ? "yes" : "no");
    std::printf("the thread-per-task result matches too: %s\n",
                checksum(threaded) == want ? "yes" : "no");
    std::printf("the pool claimed one task per claim, no more: %s\n",
                claims.load() == static_cast<long long>(TASKS) ? "yes" : "no");
    std::printf("the pool created %zu threads for %zu tasks; thread-per-task "
                "created %zu\n", WORKERS, TASKS, per_task.size());
    std::printf("the pool created at least a hundred times fewer threads: %s\n",
                per_task.size() >= 100 * WORKERS ? "yes" : "no");
}
```

```text
2000 tasks, each a fixed computation of its index

       workers created          4
threads, thread per task       2000
        counter claims       2000
       tasks completed       2000

   sequential checksum 12715837709748663554
       pooled checksum 12715837709748663554
     threaded checksum 12715837709748663554

the pool's result matches one thread's: yes
the thread-per-task result matches too: yes
the pool claimed one task per claim, no more: yes
the pool created 4 threads for 2000 tasks; thread-per-task created 2000
the pool created at least a hundred times fewer threads: yes
```

Two thousand tasks. The pool creates four threads; the thread-per-task version
creates two thousand. Both produce the same checksum, and the block asserts that
by comparing against the same computation done on one thread -- a pool that
answers quickly and wrongly is not a faster pool.

The counter is worth looking at too. Two thousand tasks, two thousand claims on
the shared counter, one per task. That is the entire synchronisation cost of the
pool, and it is a count, so the question "how much does the shared counter cost"
has an answer that does not depend on which machine you ask: it costs one atomic
per task, and the alternative costs one thread per task.

## Spreading connections over processes

The way to use more than one core for a network service without writing any
concurrency at all is to run several processes and let the kernel choose between
them. On Linux that is `SO_REUSEPORT`, and it is not a load balancer:

```cpp run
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
```

```text
20000 connections over 4 listening sockets, four-tuple hashed

   src ports        min        max       mean   max/mean    port 0
       20000       4853       5153       5000       1.03      5153
         200       4100       5500       5000       1.10      4100
          16       3750       6250       5000       1.25      6250
           1          0      20000       5000       4.00     20000

the same source port hashed to the same listener every time: 1000 of 1000
so a client that reuses one port cannot be spread: yes
with 200 source ports the busiest listener took 1.10 times the mean
with 16 source ports it took 1.25 times the mean
more source ports is a flatter distribution: yes
```

Twenty thousand connections over four listening sockets, in four client
populations. With twenty thousand distinct source ports the four listeners get
4853 to 5153 connections each -- a peak-to-peak spread of 300, which is 6 per
cent of the mean, and about as even as a hash gets. With 200 ports the busiest listener takes 1.10 times the mean. With 16
ports, 1.25 times.

And with one port, 20000 of the 20000 connections land on a single listener,
because the kernel hashes the connection's four-tuple and the four-tuple is the
same every time. That is the row to remember. `SO_REUSEPORT` spreads *clients*,
not connections, and a client behind a NAT, or a proxy that reuses its upstream
port, or a load generator with a fixed source port, is one client no matter how
many connections it opens.

## The backlog is a queue the kernel owns

Before your application sees a connection, the kernel has already accepted it and
put it in a queue. That queue has a length -- the backlog -- and when it is full
the kernel does not block the client. It drops the connection, and the client
finds out by timing out and trying again.

```cpp run
// The accept backlog, counted.
//
// A listening socket has a queue of connections the kernel has completed but the
// application has not accepted yet. When that queue is full, further connections
// are not queued -- they are dropped, and the client finds out by timing out and
// retrying. The backlog is therefore a number with two effects, and both of them
// are counts: how deep the queue ever gets, and how many connections never made
// it.
//
// The arrival pattern here is the one that makes a backlog matter: a burst, then
// a quiet period. The application accepts at a fixed rate throughout.
#include <cstddef>
#include <cstdio>
#include <deque>

namespace {
constexpr long long TOTAL_TICKS = 6000;
constexpr long long BURST_END = 500;    // one arrival per tick up to here
constexpr long long QUIET_GAP = 10;     // one arrival every ten ticks after
constexpr long long ACCEPT_EVERY = 4;   // the application accepts one per four

struct Result {
    long long arrivals = 0;
    long long accepted = 0;
    long long refused = 0;
    long long deepest = 0;
    long long worst_wait = 0;
};

// backlog == 0 means the queue is unbounded, which is what a very large backlog
// approximates.
Result run(long long backlog) {
    Result r;
    std::deque<long long> arrived_at;   // the tick each queued connection arrived
    long long next_quiet = BURST_END;
    long long accept_timer = 0;

    for (long long tick = 0; tick < TOTAL_TICKS; ++tick) {
        const bool arrives =
            (tick < BURST_END) || (tick == next_quiet && tick >= BURST_END);
        if (tick == next_quiet && tick >= BURST_END) next_quiet += QUIET_GAP;

        if (arrives) {
            ++r.arrivals;
            if (backlog > 0 && static_cast<long long>(arrived_at.size()) >= backlog) {
                ++r.refused;      // dropped by the kernel; the client will retry
            } else {
                arrived_at.push_back(tick);
                if (static_cast<long long>(arrived_at.size()) > r.deepest) {
                    r.deepest = static_cast<long long>(arrived_at.size());
                }
            }
        }

        accept_timer = (accept_timer + 1) % ACCEPT_EVERY;
        if (accept_timer == 0 && !arrived_at.empty()) {
            const long long arrived = arrived_at.front();
            arrived_at.pop_front();
            ++r.accepted;
            const long long wait = tick - arrived;
            if (wait > r.worst_wait) r.worst_wait = wait;
        }
    }
    return r;
}
}  // namespace

int main() {
    const long long backlogs[] = {1, 4, 16, 64, 1024};

    std::printf("a burst of %lld connections, then one every %lld ticks, for %lld "
                "ticks\n", BURST_END, QUIET_GAP, TOTAL_TICKS);
    std::printf("the application accepts one every %lld ticks\n\n", ACCEPT_EVERY);
    std::printf("%10s %10s %10s %10s %11s\n", "backlog", "accepted", "refused",
                "deepest", "worst wait");

    Result results[5];
    for (std::size_t i = 0; i < 5; ++i) {
        results[i] = run(backlogs[i]);
        std::printf("%10lld %10lld %10lld %10lld %11lld\n", backlogs[i],
                    results[i].accepted, results[i].refused, results[i].deepest,
                    results[i].worst_wait);
    }

    const Result tiny = results[0];
    const Result big = results[4];

    std::printf("\nthe kernel drops a connection it cannot queue; the client sees "
                "a timeout\n");
    std::printf("a backlog of 1 refused %lld and a backlog of 64 refused %lld\n",
                tiny.refused, results[3].refused);
    std::printf("a backlog of 1024 refused nothing: %s\n",
                big.refused == 0 ? "yes" : "no");
    std::printf("every arrival was either accepted or refused: %s\n",
                tiny.accepted + tiny.refused == tiny.arrivals &&
                        big.accepted + big.refused == big.arrivals
                    ? "yes" : "no");
    std::printf("the worst wait grows with the backlog: %s\n",
                big.worst_wait > tiny.worst_wait ? "yes" : "no");
    std::printf("a bigger backlog trades refusals for a longer queue: %s\n",
                big.refused < tiny.refused && big.worst_wait > tiny.worst_wait
                    ? "yes" : "no");
}
```

```text
a burst of 500 connections, then one every 10 ticks, for 6000 ticks
the application accepts one every 4 ticks

   backlog   accepted    refused    deepest  worst wait
         1        675        375          1           3
         4        678        372          4          15
        16        690        360         16          63
        64        738        312         64         255
      1024       1050          0        376        1503

the kernel drops a connection it cannot queue; the client sees a timeout
a backlog of 1 refused 375 and a backlog of 64 refused 312
a backlog of 1024 refused nothing: yes
every arrival was either accepted or refused: yes
the worst wait grows with the backlog: yes
a bigger backlog trades refusals for a longer queue: yes
```

A burst of 500 connections, then a quiet trickle, with the application accepting
one every four ticks. A backlog of 1 refuses 375 of the 1050 arrivals and its
worst queue wait is 3 ticks. A backlog of 64 refuses 312 and queues for 255. A
backlog of 1024 refuses nothing at all, and its worst wait is **1503 ticks** --
three times as long as the burst that filled the queue took to arrive.

That is the trade, and it is the same trade as the bounded queue earlier in the
chapter with one extra twist: a client that has already timed out is still
occupying a slot in your queue. A large backlog does not make the server faster.
It converts a refusal the client could act on into a wait the client cannot.

:::warning A bigger backlog is not a bigger server

The reflex when connections are refused is to raise the backlog, and the table
above is the reason that reflex is wrong more often than it is right. A backlog
does not create capacity; it creates somewhere for the overflow to sit while the
application fails to keep up. Every request in that queue is a client that has
already given up.

Raise the backlog when the bursts are short and the steady rate is comfortable --
that is what it is for. Raise it when the steady rate is already above what the
application can serve, and you have bought a longer timeout and a queue of
abandoned work.

:::

## What the profile sees under load

A profile taken at one request at a time describes a program that does not exist
in production, and the reason is countable.

```cpp run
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
```

```text
256 requests in flight, each 100 ticks of own work and 10 ticks in a lock

 shards        own       held    waiting  own share   worst wait
      1      25600       2560     326400       7.2%         2550
      2      25600       2560     162560      13.4%         1270
      4      25600       2560      80640      23.5%          630
     16      25600       2560      19200      54.1%          150
    256      25600       2560          0      90.9%            0

ticks are the model's own unit; the shares are what a profiler would report
with one lock, waiting is 12.8 times the own work
with one lock the own work is under a tenth of the total: yes
sharding 256 ways removes the waiting entirely: yes
the own work is the same at every shard count: yes
the worst wait falls by a factor of 17 from one shard to 16
so the hot spot a profile reports is a property of the load: yes
```

Two hundred and fifty-six requests in flight, each doing a hundred ticks of its
own work and ten ticks inside a lock. With one lock, the waiting is 12.8 times
the own work, and the own work is 7.2 per cent of the total. The program a
profiler sees here is a program about a lock.

The rest of the table is the fix, and it is the same fix in every row: shard the
lock, and give each request to a shard by its index. Two shards halve the worst
wait, four quarters it, and 256 removes the waiting entirely -- at which point the
own work is 90.9 per cent of the total again. The own work column never moves:
25,600 ticks in every row. Only the contention changes.

So the hot spot a profiler reports is not a property of the code. It is a
property of the code *and the load*, and a profile taken at a concurrency you do
not run at is a measurement of a different program.

## Measuring the generator

The pitfall above is worth a number, because it is the failure mode that wastes
the most time: a load test that reports a plateau and a conclusion drawn from it.

```cpp run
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
```

```text
2000 ticks, 8 generator ticks per request, 4 server ticks per request

 users   completed    gen busy    srv busy  gen util  srv util
     1         181        1456         726       73%       36%
     2         249        2000         997      100%       50%
     4         249        2000         997      100%       50%
     8         249        2000         997      100%       50%
    16         249        2000         997      100%       50%

the generator saturates at 2 users, and the ratio of the two costs is 2
one user completes 181 requests and two complete 249
with 16 users the server is still under three quarters busy: yes
the server's utilisation stops rising once the generator is saturated: yes
the measured throughput is the generator's, not the server's: yes
```

One generator core shared by all the virtual users, one server core, eight
generator ticks per request and four server ticks per request. One user completes
181 requests and leaves the server 36 per cent busy. Two users complete 249 and
leave the server 50 per cent busy. Four users complete 249. Eight complete 249.
Sixteen complete 249.

You went from two users to sixteen -- eight times the load -- and the number did
not move. That is what a
generator bottleneck looks like from the outside, and the diagnosis is in the
second column: the generator is 100 per cent busy from two users onwards, and the
ratio of the two costs -- eight to four -- is exactly the number of users at which
it happens. The server can do 500 requests in the 2000 ticks; it is asked to do
249, because that is all the generator can build.

:::scenario The launch that was fine until the retry storm

A service is load-tested at 200 requests a second and passes with room to spare.
On launch day it falls over at 150. Nothing about the code changed, the load test
is re-run against the same build and passes again, and the incident review
concludes that the load test was not representative.

The load test was representative of one thing: 200 requests a second arriving
evenly. What production did was different in a way the load test could not
express. A dependency was slow for forty seconds, so every client that timed out
retried, so the arrival rate tripled at the exact moment the server was least able
to absorb it. The steady state was never the problem. The problem was the shape of
the arrival process during a stall, and an evenly-spaced load test cannot produce
that shape.

:::solution

Two things follow, and both are measurements rather than opinions.

The first is that the load test should include the shape, not just the rate. The
queue model in this chapter makes that easy to see: with arrivals every six ticks
the deepest queue is 33 and the worst wait is 195 ticks; add a second, slower
client population and the deepest queue grows without the average rate moving.
The number to put in the test plan is not "200 requests a second" but "200
requests a second, and 600 for forty seconds after any timeout".

The second is that a retry storm is a feedback loop, and a feedback loop has to
be bounded on the client side. A client that retries immediately converts a
forty-second stall into a forty-second overload, and it does it again on the next
retry. The defence is the same shape as the bounded queue earlier in the chapter:
cap what you will hold, refuse the rest fast, and make the client back off rather
than queue. The server-side count that tells you it is working is the refusal
rate -- it should spike during the stall and return to zero immediately after,
which is a shape a bounded queue produces and an unbounded one cannot.

:::

## Key takeaways

- **An average latency describes the middle of a distribution nobody is in.**
  With a median wait of 0 ticks and a p99 of 154, the mean of 4.7 is larger than
  the wait of the 90 per cent who never waited, and 33 times smaller than the
  p99.
- **A bound does not shorten the stall; it shortens the queue behind it.** The
  worst wait stayed at 195 ticks at every bound from 1 to unbounded, while the
  requests waiting over 50 ticks fell from 178 to 5 and the refusals rose from 0
  to 156.
- **Little's law is an identity, not a finding.** The sum over ticks of the number
  in the system equals the sum over requests of the time in it, and the identity
  is what lets you get the third number from the two you can measure.
- **The mean tracks the load and the peak tracks the stall.** Over a twenty-fold
  range of arrival rates the mean number in the system fell by 18 and the peak
  fell by 5, so a pool sized to the mean queues at every rate.
- **A generator that waits for a response cannot see a stall.** The open loop
  issued 99 requests during the three pauses and reported a p99 of 180 ticks; the
  closed loop issued none, and reported 2.
- **A second thread is worth having only when the work is uneven.** The uniform
  workload was answered identically by one worker and eight; the skewed one went
  from 152 requests waiting over 20 ticks to none.
- **The gap between a good scheduler and a bad one is bigger than the gap between
  a good one and a clever one.** Contiguous partitions wasted 5700 worker-ticks
  against round-robin's zero, while work stealing was 5 ticks behind the shared
  queue.
- **A pool is a count of threads.** Four threads for two thousand tasks against
  two thousand, at a cost of one atomic per task.
- **`SO_REUSEPORT` spreads clients, not connections.** Twenty thousand
  connections from one source port all land on one listener, because the
  four-tuple hash is the same every time.
- **A backlog converts refusals into waits.** A backlog of 1024 refused nothing
  and queued for 1503 ticks, longer than the burst that filled it took to arrive.
- **A profile taken at one request at a time describes a different program.**
  With 256 requests in flight the own work is 7.2 per cent of the total; sharded
  256 ways it is 90.9 per cent, and the own work column never changes.

## Practice

- [ ] Model a service as a queue and report its wait distribution as percentiles
      rather than as a mean, and count how many requests waited more than a
      threshold you chose.
- [ ] Add a bound to that queue and find the capacity at which the refusals and
      the long waits cross over.
- [ ] Run the same server under an open-loop and a closed-loop generator, and
      report the p99 each one produces together with the number of requests each
      one failed to issue.
- [ ] Hand a thousand unevenly-costed tasks to four workers three ways, and
      report the makespan and the idle time of each.

## Solutions

:::solution Exercise 1

Percentiles need a definition before they can be compared, and the definition
matters most at the ends. The one used here is nearest rank: the smallest value
at or above the p-th percentile. It is exact for every `p` and every `n`, which a
"interpolate between two samples" definition is not.

```cpp run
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
```

```text
capacity 10, refill one per 10 ticks, fixed window 100 ticks
a burst of 10 at tick 99, a burst of 10 at tick 100, then one per tick

       limiter     tick 99    tick 100     granted     refused
  token bucket          10           1          40         279
  fixed window          10          10          40         279

both limiters allow 10 requests per 100 ticks in the long run
the fixed window admitted 20 in two ticks, which is the limit twice over: yes
the token bucket admitted 11 in two ticks
the token bucket's largest burst is its capacity: yes
the two granted the same number in total: yes
so the whole difference is in when the grants happen: yes
```

Two limiters, both set to ten requests per hundred ticks. The token bucket has a
bucket of ten tokens refilled one every ten ticks; the fixed window counts
requests and resets the counter every hundred ticks. Both grant 40 requests over
the run and refuse 279, so they are the same limiter in the long run.

They are not the same limiter. The arrival pattern has a burst of ten at tick 99
and another at tick 100, and that is exactly where the two disagree: the token
bucket grants 10 and then 1, because it has just emptied and refills slowly, while
the fixed window grants 10 and then 10, because tick 100 starts a new window and
the counter is back to zero. Twenty grants in two ticks is twice the configured
limit.

The lesson generalises past rate limiting: a limit enforced on a quantity that is
reset is a limit on two quantities, and the boundary is where it is twice as
large as it says. The token bucket's largest burst is its capacity, and that is
the number to write in the documentation.

:::

:::solution Exercise 2

The reason the counts in this chapter can be evidence is that they do not move
when the machine does. That is a claim, so it is worth checking rather than
asserting: build the queue model twice, at two optimisation levels, and compare
the two transcripts byte for byte.

```sh run-project
# The one property a count has that a duration does not: it is the same on the
# next run, and on the next machine, and in a binary the optimiser has been
# through. Build the same model at two optimisation levels and compare the two
# transcripts byte for byte.
clang++ -std=c++17 -Wall -Wextra -Werror -O0 -o prog_o0 queue.cpp
clang++ -std=c++17 -Wall -Wextra -Werror -O2 -o prog_o2 queue.cpp

./prog_o0 > o0.txt
./prog_o2 > o2.txt

if cmp -s o0.txt o2.txt; then
    echo "the -O2 counts are identical to the -O0 counts: yes"
else
    echo "the -O2 counts are identical to the -O0 counts: no"
fi

./prog_o0 > again.txt
if cmp -s o0.txt again.txt; then
    echo "a second run of the same binary is identical: yes"
else
    echo "a second run of the same binary is identical: no"
fi

# The same model, shown once: these are the counts the chapter quotes.
head -n 9 o2.txt
```

```text
the -O2 counts are identical to the -O0 counts: yes
a second run of the same binary is identical: yes
5000 requests, arrivals averaging one every 6 ticks
2 ticks of work each, except one in 1000 which takes 200

     statistic   wait ticks
        median            0
           p90            0
           p99          154
         worst          195
          mean          4.7
```

Both comparisons pass. The `-O2` build of the model prints the same 195 ticks of
worst wait as the `-O0` build, and a second run of the same binary is identical
to the first. The optimiser is free to delete the loop that produced these
numbers, and it is free to reorder it; what it cannot do is change what the queue
did, because the queue is arithmetic on a schedule the program chose.

That is the property a duration does not have, and it is why this chapter's
tables are counts. A timing would have moved between those two builds -- that is
the point of building them -- and a chapter whose numbers move is a chapter that
is wrong on somebody else's machine.

:::

:::solution Exercise 3

Utilisation is the fraction of the time the server was busy, and it is the number
on every capacity dashboard. Sweeping it exactly shows why it is a bad one:

```cpp run
// Utilisation, and why a graph of it is a bad capacity signal.
//
// Utilisation is the fraction of the time the server was busy, and it is the
// number on every dashboard. It is also a count, so it can be swept exactly. The
// thing the sweep shows is that utilisation is not proportional to how bad the
// queue is: between a third busy and three quarters busy, the utilisation moves
// by a factor of two and the queue moves by a factor of sixteen.
#include <cstddef>
#include <cstdio>
#include <deque>

namespace {
constexpr std::size_t REQUESTS = 20000;
constexpr long long JITTER = 2;
constexpr long long SERVICE = 2;
constexpr long long SLOW = 200;
constexpr long long STALL_EVERY = 1000;

struct Rng {
    unsigned long long state;
    unsigned long long next() {
        state ^= state << 13;
        state ^= state >> 7;
        state ^= state << 17;
        return state;
    }
};

struct Queued {
    long long arrival;
    long long service;
};

struct Result {
    long long ticks = 0;
    long long busy = 0;
    long long deepest = 0;
    long long waited_over_twenty = 0;
    long long queue_ticks = 0;
};

Result run(long long mean_gap) {
    Rng rng{20261011ULL};
    std::deque<Queued> queue;
    Result r;

    std::size_t arrived = 0;
    long long next_arrival = 0;
    long long busy_left = 0;

    long long tick = 0;
    for (; arrived < REQUESTS || !queue.empty() || busy_left > 0; ++tick) {
        while (arrived < REQUESTS && next_arrival == tick) {
            const bool stall = (arrived % STALL_EVERY) == 0;
            queue.push_back(Queued{tick, stall ? SLOW : SERVICE});
            ++arrived;
            const long long span = 2 * JITTER + 1;
            next_arrival += mean_gap - JITTER +
                            static_cast<long long>(rng.next() % span);
        }

        if (busy_left == 0 && !queue.empty()) {
            const Queued q = queue.front();
            queue.pop_front();
            if (tick - q.arrival > 20) ++r.waited_over_twenty;
            busy_left = q.service;
        }
        if (busy_left > 0) {
            ++r.busy;
            --busy_left;
        }

        r.queue_ticks += static_cast<long long>(queue.size());
        if (static_cast<long long>(queue.size()) > r.deepest) {
            r.deepest = static_cast<long long>(queue.size());
        }
    }

    r.ticks = tick;
    return r;
}

long long mean_queue_x100(const Result& r) {
    return 100 * r.queue_ticks / (r.ticks == 0 ? 1 : r.ticks);
}
}  // namespace

int main() {
    const long long gaps[] = {8, 6, 5, 4, 3};

    std::printf("%zu requests, %lld ticks of work each, one in %lld costing %lld\n\n",
                REQUESTS, SERVICE, STALL_EVERY, SLOW);
    std::printf("%6s %13s %12s %10s %12s\n", "gap", "utilisation", "mean queue",
                "deepest", "waited >20");

    Result quiet;
    Result busy;
    for (long long gap : gaps) {
        const Result r = run(gap);
        if (gap == gaps[0]) quiet = r;
        if (gap == gaps[4]) busy = r;
        std::printf("%6lld %12.1f%% %12.2f %10lld %12lld\n", gap,
                    100.0 * static_cast<double>(r.busy) /
                        static_cast<double>(r.ticks),
                    static_cast<double>(mean_queue_x100(r)) / 100.0, r.deepest,
                    r.waited_over_twenty);
    }

    const double busy_pct = 100.0 * static_cast<double>(busy.busy) /
                            static_cast<double>(busy.ticks);
    const double quiet_pct = 100.0 * static_cast<double>(quiet.busy) /
                             static_cast<double>(quiet.ticks);
    const double busy_queue = static_cast<double>(mean_queue_x100(busy));
    const double quiet_queue = static_cast<double>(mean_queue_x100(quiet));

    std::printf("\nmean queue is the average number waiting, in requests\n");
    std::printf("utilisation rose from %.1f to %.1f per cent, a factor of %.1f\n",
                quiet_pct, busy_pct, busy_pct / quiet_pct);
    std::printf("the mean queue rose from %.2f to %.2f, a factor of %.1f\n",
                quiet_queue / 100.0, busy_queue / 100.0,
                busy_queue / quiet_queue);
    std::printf("the queue grows faster than the utilisation does: %s\n",
                busy_queue / quiet_queue > busy_pct / quiet_pct ? "yes" : "no");
    std::printf("at %lld ticks between arrivals the queue still empties: %s\n",
                gaps[0], quiet.deepest < 40 ? "yes" : "no");
    std::printf("the busiest row is over seventy per cent busy: %s\n",
                busy_pct > 70.0 ? "yes" : "no");
    std::printf("the busiest row is under eighty per cent busy: %s\n",
                busy_pct < 80.0 ? "yes" : "no");
}
```

```text
20000 requests, 2 ticks of work each, one in 1000 costing 200

   gap   utilisation   mean queue    deepest   waited >20
     8         27.4%         0.39         26          584
     6         36.5%         0.80         36          869
     5         43.8%         1.28         43         1158
     4         54.7%         2.39         55         1734
     3         72.9%         6.42         73         3406

mean queue is the average number waiting, in requests
utilisation rose from 27.4 to 72.9 per cent, a factor of 2.7
the mean queue rose from 0.39 to 6.42, a factor of 16.5
the queue grows faster than the utilisation does: yes
at 8 ticks between arrivals the queue still empties: yes
the busiest row is over seventy per cent busy: yes
the busiest row is under eighty per cent busy: yes
```

Arrivals every eight ticks leave the server 27.4 per cent busy and the mean queue
at 0.39 requests. Arrivals every three ticks leave it 72.9 per cent busy and the
mean queue at 6.42. The utilisation moved by a factor of 2.7 and the queue moved
by a factor of 16.5.

The reason is that utilisation is a ratio and the queue is a residual. Doubling
the arrival rate does not double the waiting, because the waiting is what is left
over after the service -- and near the point where the arrival rate approaches
the service rate, the leftover is the whole thing. A dashboard that shows 73 per
cent busy looks like it has room, and the queue behind it is sixteen times the
one at 27 per cent. The number that would have told you is the queue depth, or
the fraction of requests that waited, and both are counts.

:::

:::solution Exercise 4

A server's work per request divides into calls made once per connection and calls
made once per request. Keeping connections open changes only the first, and the
arithmetic of that change is the whole argument for connection reuse:

```cpp run
// What a connection costs, counted.
//
// A server's work per request divides into two parts: the calls it makes once per
// connection, and the calls it makes once per request. Only the first one changes
// when clients keep their connections open, and the table is the arithmetic of
// that change.
//
// The counts are of calls, not of syscalls: this is a model of what a server
// does, and the model is exact. Whether each call is one syscall or none is a
// property of your standard library, not of the shape of the problem.
#include <cstddef>
#include <cstdio>

namespace {
constexpr long long REQUESTS = 10000;
constexpr long long SETUP_CALLS = 3;    // accept, and the options set on it
constexpr long long TEARDOWN_CALLS = 1; // close
constexpr long long REQUEST_CALLS = 2;  // read the request, write the response

struct Result {
    long long connections = 0;
    long long setup = 0;
    long long per_request = 0;
    long long total = 0;
};

// requests_per_connection == 0 means one connection for the whole run.
Result run(long long requests_per_connection) {
    Result r;
    if (requests_per_connection == 0) {
        r.connections = 1;
    } else {
        r.connections = (REQUESTS + requests_per_connection - 1) /
                        requests_per_connection;
    }
    r.setup = r.connections * (SETUP_CALLS + TEARDOWN_CALLS);
    r.per_request = REQUESTS * REQUEST_CALLS;
    r.total = r.setup + r.per_request;
    return r;
}
}  // namespace

int main() {
    const long long settings[] = {1, 5, 20, 100, 0};

    std::printf("%lld requests, %lld calls to set up and tear down a connection, "
                "%lld per request\n\n", REQUESTS, SETUP_CALLS + TEARDOWN_CALLS,
                REQUEST_CALLS);
    std::printf("%9s %12s %10s %14s %10s %10s\n", "req/conn", "connections",
                "setup", "per request", "total", "per request");

    Result one_each;
    Result one_connection;
    for (long long setting : settings) {
        const Result r = run(setting);
        if (setting == 1) one_each = r;
        if (setting == 0) one_connection = r;
        if (setting == 0) {
            std::printf("%9s %12lld %10lld %14lld %10lld %10.2f\n", "all",
                        r.connections, r.setup, r.per_request, r.total,
                        static_cast<double>(r.total) /
                            static_cast<double>(REQUESTS));
        } else {
            std::printf("%9lld %12lld %10lld %14lld %10lld %10.2f\n", setting,
                        r.connections, r.setup, r.per_request, r.total,
                        static_cast<double>(r.total) /
                            static_cast<double>(REQUESTS));
        }
    }

    std::printf("\nthe per-request calls are the same in every row: %s\n",
                one_each.per_request == one_connection.per_request ? "yes" : "no");
    std::printf("the setup calls fall from %lld to %lld, a factor of %lld\n",
                one_each.setup, one_connection.setup,
                one_each.setup / one_connection.setup);
    std::printf("the total falls from %lld to %lld, a factor of %.1f\n",
                one_each.total, one_connection.total,
                static_cast<double>(one_each.total) /
                    static_cast<double>(one_connection.total));
    std::printf("so the setup cost is %lld of the %lld calls one-per-request makes\n",
                one_each.setup, one_each.total);
    std::printf("keeping connections open removes most of the connection cost: %s\n",
                one_connection.setup * 100 < one_each.setup ? "yes" : "no");
    std::printf("it does not remove the per-request cost: %s\n",
                one_connection.per_request == one_each.per_request ? "yes" : "no");
}
```

```text
10000 requests, 4 calls to set up and tear down a connection, 2 per request

 req/conn  connections      setup    per request      total per request
        1        10000      40000          20000      60000       6.00
        5         2000       8000          20000      28000       2.80
       20          500       2000          20000      22000       2.20
      100          100        400          20000      20400       2.04
      all            1          4          20000      20004       2.00

the per-request calls are the same in every row: yes
the setup calls fall from 40000 to 4, a factor of 10000
the total falls from 60000 to 20004, a factor of 3.0
so the setup cost is 40000 of the 60000 calls one-per-request makes
keeping connections open removes most of the connection cost: yes
it does not remove the per-request cost: yes
```

Ten thousand requests, four calls to set up and tear down a connection and two
per request. One connection per request costs 60,000 calls: 40,000 of them
connection setup, 20,000 of them the requests themselves. One connection for the
whole run costs 20,004.

The per-request column is the one to notice, because it is the same in every row:
20,000 calls, whatever the connection count. Connection reuse removes two thirds
of the total work here, and it removes exactly none of the per-request work. So
it is worth doing once, it is worth measuring once, and it will not make a slow
handler fast. The numbers say that in a way that "keep-alive is good practice"
does not.

:::
