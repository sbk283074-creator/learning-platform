// Sorting by two keys: one comparator that looks at both, against two passes
// where only the second one has to be stable.
#include <algorithm>
#include <cstdio>
#include <vector>

namespace {
long long g_compares = 0;
}  // namespace

struct Row {
    int dept;
    int name;
};

int by_dept_then_name(const Row& a, const Row& b) {
    ++g_compares;
    if (a.dept != b.dept)
        return a.dept < b.dept;
    return a.name < b.name;
}

int by_name(const Row& a, const Row& b) {
    ++g_compares;
    return a.name < b.name;
}

int by_dept(const Row& a, const Row& b) {
    ++g_compares;
    return a.dept < b.dept;
}

std::vector<Row> make_rows() {
    std::vector<Row> v;
    unsigned x = 13579u;
    for (int i = 0; i < 4000; ++i) {
        x ^= x << 13;
        x ^= x >> 17;
        x ^= x << 5;
        v.push_back(Row{static_cast<int>(x % 8), static_cast<int>(i)});
    }
    return v;
}

int main() {
    const std::vector<Row> base = make_rows();

    std::vector<Row> one_pass = base;
    g_compares = 0;
    std::sort(one_pass.begin(), one_pass.end(), by_dept_then_name);
    const long long one_cmp = g_compares;

    std::vector<Row> two_pass = base;
    g_compares = 0;
    std::sort(two_pass.begin(), two_pass.end(), by_name);
    std::stable_sort(two_pass.begin(), two_pass.end(), by_dept);
    const long long two_cmp = g_compares;

    int same = 1;
    for (std::size_t i = 0; i < base.size(); ++i)
        if (one_pass[i].dept != two_pass[i].dept ||
            one_pass[i].name != two_pass[i].name)
            same = 0;

    std::printf("rows: %zu, departments: 8\n", base.size());
    std::printf("%-34s %12lld\n", "one comparator on (dept, name)", one_cmp);
    std::printf("%-34s %12lld\n", "sort by name, stable_sort by dept", two_cmp);
    std::printf("\nthe two orders are identical: %s\n", same ? "yes" : "no");

    // Why the second pass has to be stable: the same two passes with a
    // non-stable second pass lose the name ordering inside each department.
    std::vector<Row> unstable = base;
    std::sort(unstable.begin(), unstable.end(), by_name);
    std::sort(unstable.begin(), unstable.end(), by_dept);
    int still_same = 1;
    for (std::size_t i = 0; i < base.size(); ++i)
        if (unstable[i].name != two_pass[i].name)
            still_same = 0;
    std::printf("the same passes with std::sort twice agree: %s\n",
                still_same ? "yes" : "no");
}
