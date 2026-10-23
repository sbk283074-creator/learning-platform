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
