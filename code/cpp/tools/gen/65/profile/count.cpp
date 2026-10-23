// A profiler that counts instead of samples. The shape of the answer is the
// point: one phase does almost all of the work, and the other three are not
// worth looking at however fast you make them.
#include <cstddef>
#include <cstdio>
#include <string>
#include <vector>

namespace {
constexpr std::size_t RECORDS = 20000;

struct Record {
    int key;
    int payload;
};

// Every phase adds to this, so the profile is a count and not an estimate.
long long g_operations = 0;

struct Xorshift {
    unsigned long long s;
    explicit Xorshift(unsigned long long seed) : s(seed) {}
    unsigned long long next() {
        s ^= s << 13;
        s ^= s >> 7;
        s ^= s << 17;
        return s;
    }
};

std::vector<Record> load(std::size_t n, unsigned long long seed) {
    Xorshift rng(seed);
    std::vector<Record> records;
    records.reserve(n);
    for (std::size_t i = 0; i < n; ++i) {
        ++g_operations;
        records.push_back(Record{static_cast<int>(rng.next() % 1000000),
                                 static_cast<int>(rng.next() % 1000)});
    }
    return records;
}

void clean(std::vector<Record>& records) {
    for (Record& record : records) {
        ++g_operations;
        if (record.payload < 0) record.payload = -record.payload;
        record.key %= 1000000;
    }
}

// Deliberately the wrong sort for this size. It is what somebody writes when the
// list looks short.
void sort_slow(std::vector<Record>& records) {
    for (std::size_t i = 1; i < records.size(); ++i) {
        const Record key = records[i];
        std::size_t j = i;
        while (j > 0) {
            ++g_operations;
            if (records[j - 1].key <= key.key) break;
            records[j] = records[j - 1];
            --j;
        }
        records[j] = key;
    }
}

void merge_ranges(std::vector<Record>& records, std::vector<Record>& scratch,
                  std::size_t lo, std::size_t mid, std::size_t hi) {
    std::size_t i = lo, j = mid, out = lo;
    while (i < mid && j < hi) {
        ++g_operations;
        scratch[out++] = records[i].key <= records[j].key ? records[i++] : records[j++];
    }
    while (i < mid) {
        ++g_operations;
        scratch[out++] = records[i++];
    }
    while (j < hi) {
        ++g_operations;
        scratch[out++] = records[j++];
    }
    for (std::size_t k = lo; k < hi; ++k) {
        ++g_operations;
        records[k] = scratch[k];
    }
}

void sort_fast(std::vector<Record>& records, std::vector<Record>& scratch,
               std::size_t lo, std::size_t hi) {
    if (hi - lo < 2) return;
    const std::size_t mid = lo + (hi - lo) / 2;
    sort_fast(records, scratch, lo, mid);
    sort_fast(records, scratch, mid, hi);
    merge_ranges(records, scratch, lo, mid, hi);
}

bool sorted(const std::vector<Record>& records) {
    for (std::size_t i = 1; i < records.size(); ++i)
        if (records[i - 1].key > records[i].key) return false;
    return true;
}

void emit(const std::vector<Record>& records) {
    long long checksum = 0;
    for (const Record& record : records) {
        ++g_operations;
        checksum += record.key + record.payload;
    }
    if (checksum == 0) std::printf("the checksum is zero\n");
}
}  // namespace

int main() {
    std::printf("%zu records, every phase counted\n", RECORDS);
    std::printf("%10s %16s %9s\n", "phase", "operations", "share");

    long long phase[4] = {0, 0, 0, 0};
    const char* names[4] = {"load", "clean", "sort", "emit"};
    long long first_phase[4] = {0, 0, 0, 0};
    long long first_total = 0;
    long long total = 0;

    for (int variant = 0; variant < 2; ++variant) {
        g_operations = 0;
        std::vector<Record> records = load(RECORDS, 20261011ULL);
        phase[0] = g_operations;

        g_operations = 0;
        clean(records);
        phase[1] = g_operations;

        g_operations = 0;
        if (variant == 0) {
            sort_slow(records);
        } else {
            std::vector<Record> scratch(records.size());
            sort_fast(records, scratch, 0, records.size());
        }
        phase[2] = g_operations;

        g_operations = 0;
        emit(records);
        phase[3] = g_operations;

        if (!sorted(records)) {
            std::printf("the records are not sorted, which cannot happen\n");
            return 1;
        }

        total = 0;
        for (long long value : phase) total += value;
        if (variant == 0) {
            for (int i = 0; i < 4; ++i) first_phase[i] = phase[i];
            first_total = total;
        }

        std::printf("\n%s\n", variant == 0 ? "as written" : "with a merge sort");
        for (int i = 0; i < 4; ++i)
            std::printf("%10s %16lld %8.1f%%\n", names[i], phase[i],
                        100.0 * static_cast<double>(phase[i]) /
                            static_cast<double>(total));
        std::printf("%10s %16lld\n", "total", total);
    }

    std::printf("\nin the original, the sort was more than 99 per cent of the "
                "operations: %s\n",
                first_phase[2] * 100 > first_total * 99 ? "yes" : "no");
    std::printf("the three other phases together were %lld operations, against "
                "%lld for the sort\n",
                first_phase[0] + first_phase[1] + first_phase[3], first_phase[2]);
}
