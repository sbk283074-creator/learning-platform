// A check that is on the wrong quantity.
//
// The message on the wire is `[declared length][body]`. A parser has to decide
// whether the declared length is acceptable, and there are two numbers it could
// compare it against: the size of the buffer it is going to copy into, or the
// number of bytes that actually arrived.
//
// Both are lengths. Only one of them is the thing the copy depends on. When the
// check is on the buffer size, a message that declares more than it delivered
// passes the check and the copy reads past the end of what arrived -- which is
// the shape of most buffer overreads, and it is not an off-by-one.
//
// Nothing here is undefined: the block counts the bytes the copy would read and
// compares that with the bytes that exist. The defect is visible without
// triggering it, which is the point of counting.
#include <cstddef>
#include <cstdio>

namespace {
constexpr std::size_t BODY = 64;

struct Message {
    char body[BODY];
    std::size_t used;        // how many bytes actually arrived
};

// The check everybody writes first: is the declared length too big for the
// buffer? It is a real check, and it answers a different question -- which is
// why it does not need the message at all.
bool accepts_by_buffer(std::size_t declared) {
    return declared <= BODY;
}

// The check the copy depends on: is the declared length bigger than what is
// there to copy?
bool accepts_by_arrival(const Message& m, std::size_t declared) {
    return declared <= m.used;
}

std::size_t overrun(const Message& m, std::size_t declared) {
    return declared > m.used ? declared - m.used : 0;
}
}  // namespace

int main() {
    const Message small{ {}, 8 };
    const Message full{ {}, BODY };

    struct Case {
        const char* label;
        std::size_t declared;
        const Message* m;
    };
    const Case cases[] = {
        {"honest, fits", 8, &full},
        {"honest, exact", BODY, &full},
        {"declares the buffer", BODY, &small},
        {"declares 63 of 8", 63, &small},
        {"declares 8 of 8", 8, &small},
    };

    std::printf("a %zu-byte body buffer; the wire format declares its own length\n\n",
                BODY);
    std::printf("%20s %9s %9s %10s %11s %9s\n", "case", "declared", "arrived",
                "by buffer", "by arrival", "overrun");

    long long passed_buffer_only = 0;
    long long passed_both = 0;
    long long total_overrun = 0;
    for (const Case& c : cases) {
        const bool by_buffer = accepts_by_buffer(c.declared);
        const bool by_arrival = accepts_by_arrival(*c.m, c.declared);
        const std::size_t over = overrun(*c.m, c.declared);
        if (by_buffer) ++passed_buffer_only;
        if (by_buffer && by_arrival) ++passed_both;
        total_overrun += static_cast<long long>(over);
        std::printf("%20s %9zu %9zu %10s %11s %9zu\n", c.label, c.declared,
                    c.m->used, by_buffer ? "accept" : "reject",
                    by_arrival ? "accept" : "reject", over);
    }

    std::printf("\nthe buffer-size check accepted %lld of the %zu cases\n",
                passed_buffer_only, sizeof(cases) / sizeof(cases[0]));
    std::printf("the arrival check accepted %lld\n", passed_both);
    std::printf("the buffer-size check alone would read %lld bytes past the end\n",
                total_overrun);
    std::printf("the two checks agree on every case: %s\n",
                passed_buffer_only == passed_both ? "yes" : "no");
    std::printf("a check on the wrong quantity is worse than no check: %s\n",
                passed_buffer_only > passed_both && total_overrun > 0 ? "yes"
                                                                      : "no");
    std::printf("the largest declared length that fits the buffer is %zu\n", BODY);
}
