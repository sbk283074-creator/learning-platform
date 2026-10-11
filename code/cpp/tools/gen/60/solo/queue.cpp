#include <cstdio>
#include <vector>

// A job queue, drained two ways. Both pop n jobs; one relocates about half a
// million elements doing it and the other relocates none, and the difference is
// invisible in the source.
struct Job {
    int id = 0;
    static long long relocations;

    Job() = default;
    explicit Job(int v) : id(v) {}
    Job(const Job &other) : id(other.id) { ++relocations; }
    Job(Job &&other) noexcept : id(other.id) { ++relocations; }
    Job &operator=(const Job &other) {
        id = other.id;
        ++relocations;
        return *this;
    }
    Job &operator=(Job &&other) noexcept {
        id = other.id;
        ++relocations;
        return *this;
    }
};

long long Job::relocations = 0;

int main() {
    const std::size_t n = 1000;

    std::vector<Job> queue;
    queue.reserve(n);
    for (std::size_t i = 0; i < n; ++i) {
        queue.emplace_back(static_cast<int>(i));
    }

    // Drain by erasing the front. Every pop shifts everything behind it.
    long long erased_total = 0;
    Job::relocations = 0;
    {
        std::vector<Job> q = queue;
        Job::relocations = 0;
        while (!q.empty()) {
            erased_total += q.front().id;
            q.erase(q.begin());
        }
    }
    const long long erase_relocations = Job::relocations;

    // Drain by advancing an index. Nothing moves; the vector is just read once.
    long long indexed_total = 0;
    Job::relocations = 0;
    {
        const std::vector<Job> &q = queue;
        for (std::size_t head = 0; head < q.size(); ++head) {
            indexed_total += q[head].id;
        }
    }
    const long long index_relocations = Job::relocations;

    std::printf("%10s %16s %16s\n", "n", "erase(begin)", "advance index");
    std::printf("%10zu %16lld %16lld\n", n, erase_relocations, index_relocations);
    std::printf("%10s %16s %16s\n", "drained",
                erased_total == indexed_total ? "same" : "DIFFERENT",
                "same");
    return 0;
}
