// One byte past the end of a buffer, and what it costs.
//
// The buffer here is a name, and the field next to it is the flag that says
// whether the session is an administrator. They are adjacent because that is
// what the compiler does with two small members, and the distance between them
// is a number you can print.
//
// Writing name[8] is undefined behaviour: the standard places no requirements on
// it. What the standard cannot say is where the byte goes, and the answer on this
// ABI is the flag. This block shows the consequence rather than the sanitizer,
// which is the whole point -- a sanitizer turns an exploit into a crash, and this
// is what happens when nobody turned it on.
#include <cstddef>
#include <cstdio>

namespace {
struct Session {
    char name[8];
    bool admin;
};

constexpr std::size_t CAPACITY = sizeof(Session::name);

// The version without a check. Every index is accepted, because there is nothing
// here that could refuse one.
bool write_unchecked(Session& s, std::size_t i, char c) {
    s.name[i] = c;
    return true;
}

// The version with the check, which is the entire difference between the two.
bool write_checked(Session& s, std::size_t i, char c) {
    if (i >= CAPACITY) return false;
    s.name[i] = c;
    return true;
}
}  // namespace

int main() {
    std::printf("offsetof(admin) = %zu, sizeof(Session) = %zu\n\n",
                offsetof(Session, admin), sizeof(Session));
    std::printf("%6s %11s %9s %13s\n", "index", "unchecked", "checked",
                "admin after");

    Session loose{};
    Session tight{};
    long long loose_ok = 0;
    long long tight_ok = 0;
    long long tight_refused = 0;
    long long flips = 0;
    bool was_admin = false;

    for (std::size_t i = 0; i <= CAPACITY; ++i) {
        // `volatile` stands in for "a byte the attacker chose": the value is not
        // visible to the optimiser, so the index cannot be folded away.
        volatile std::size_t index = i;
        // The byte an attacker would choose for a flag is 1.
        if (write_unchecked(loose, index, 1)) ++loose_ok;
        if (write_checked(tight, index, 1)) {
            ++tight_ok;
        } else {
            ++tight_refused;
        }
        if (loose.admin != was_admin) {
            ++flips;
            was_admin = loose.admin;
        }
        std::printf("%6zu %11s %9s %13d\n", i,
                    i < CAPACITY ? "accepted" : "past end",
                    i < CAPACITY ? "accepted" : "refused",
                    loose.admin ? 1 : 0);
    }

    std::printf("\nthe unchecked writer accepted %lld of %zu writes\n", loose_ok,
                CAPACITY + 1);
    std::printf("the checked writer accepted %lld and refused %lld\n", tight_ok,
                tight_refused);
    std::printf("the flag changed %lld time(s) under the unchecked writer: %s\n",
                flips, flips > 0 ? "yes" : "no");
    std::printf("the flag is still clear under the checked writer: %s\n",
                tight.admin ? "no" : "yes");
    std::printf("the distance from the last byte of the buffer to the flag is "
                "%zu byte\n", offsetof(Session, admin) - CAPACITY + 1);
    std::printf("so one byte of overflow is the whole exploit: %s\n",
                flips > 0 && !tight.admin ? "yes" : "no");
}
