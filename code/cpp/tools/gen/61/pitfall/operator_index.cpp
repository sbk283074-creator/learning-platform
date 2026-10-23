#include <cstdio>
#include <map>
#include <string>
#include <unordered_map>

// `operator[]` is a write. It is called a read at every call site, it appears in
// conditions that look like lookups, and it silently inserts a default value
// when the key is absent -- which changes the container's size and, for a map of
// counters, changes the answer.
int main() {
    std::map<std::string, int> counters;
    counters["alpha"] = 3;

    std::printf("size before: %zu\n", counters.size());

    // This looks like a lookup. It is an insertion.
    if (counters["beta"] == 0) {
        std::printf("beta looks absent, and the size is now %zu\n", counters.size());
    }

    std::printf("count(\"beta\") after: %zu\n", counters.count("beta"));

    // The read that does not write.
    const std::map<std::string, int> &readonly = counters;
    if (readonly.find("gamma") == readonly.end()) {
        std::printf("gamma absent, and the size is still %zu\n", counters.size());
    }
    return 0;
}
