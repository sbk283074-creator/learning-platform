// Chapter 68 -- race/toctou.cpp
//
// Two fixed programs. A checks a thing and later uses it. B replaces the thing.
// Neither program has a bug on its own; the bug lives in the interleavings.
//
// This block enumerates every interleaving of the two and counts the ones in
// which B's swap lands between A's check and A's use -- the window. Nothing is
// timed and nothing is random: the count is a property of the two programs.
#include <cstddef>
#include <cstdio>

namespace {

// A: 0 check, 1..3 work, 4 use.
// B: 0 work, 1 swap.
constexpr int A_STEPS = 5;
constexpr int B_STEPS = 2;

struct Tally {
    std::size_t total = 0;
    std::size_t exploited = 0;
    std::size_t rejected = 0;
    std::size_t missed = 0;
};

struct State {
    bool checked = false;
    bool swapped_before_check = false;
    bool swapped = false;
    bool used = false;
    bool swapped_before_use = false;
    bool rejected = false;
};

// `handle` models the fix: the check captures the thing it checked, and the use
// touches that capture rather than the name. A swap after the check then
// changes a name nobody reads again.
void walk(int a, int b, State st, Tally& t, bool handle) {
    if (a == A_STEPS && b == B_STEPS) {
        ++t.total;
        if (st.rejected) {
            ++t.rejected;
            return;
        }
        // What the use actually touches: the captured handle, or whatever the
        // name points at when the use finally runs.
        const bool touched = handle ? st.swapped_before_check : st.swapped_before_use;
        if (st.checked && st.used && touched) ++t.exploited;
        else ++t.missed;
        return;
    }
    if (a < A_STEPS) {
        State next = st;
        if (a == 0) {
            next.checked = true;
            next.swapped_before_check = next.swapped;
            if (next.swapped_before_check) next.rejected = true;
        }
        if (a == 4 && !next.rejected) {
            next.used = true;
            next.swapped_before_use = next.swapped;
        }
        walk(a + 1, b, next, t, handle);
    }
    if (b < B_STEPS) {
        State next = st;
        if (b == 1) next.swapped = true;
        walk(a, b + 1, next, t, handle);
    }
}

}  // namespace

int main() {
    Tally check_then_use;
    walk(0, 0, State{}, check_then_use, /*handle=*/false);

    Tally handle_at_check;
    walk(0, 0, State{}, handle_at_check, /*handle=*/true);

    std::printf("%-24s %8s %11s %10s %8s\n", "program", "total",
                "exploited", "rejected", "missed");
    std::printf("%-24s %8zu %11zu %10zu %8zu\n", "check, work, then use",
                check_then_use.total, check_then_use.exploited,
                check_then_use.rejected, check_then_use.missed);
    std::printf("%-24s %8zu %11zu %10zu %8zu\n", "handle taken at check",
                handle_at_check.total, handle_at_check.exploited,
                handle_at_check.rejected, handle_at_check.missed);

    std::printf("\n");
    std::printf("interleavings of the two programs                  %zu\n",
                check_then_use.total);
    std::printf("those in which the swap lands after the check\n");
    std::printf("and before the use                                 %zu\n",
                check_then_use.exploited);
    std::printf("the same interleavings, with the handle fix        %zu\n",
                handle_at_check.exploited);
    return 0;
}
