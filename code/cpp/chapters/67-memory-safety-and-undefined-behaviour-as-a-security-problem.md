---
chapter: 67
part: 11
title: Memory Safety and Undefined Behaviour as a Security Problem
summary: Undefined behaviour as a permission rather than a crash — one byte of overflow and the flag beside it, a length check on the wrong quantity, a size multiplication that wraps, a comparison that tells the attacker where it stopped, the format string the compiler refuses to write, the same three files built with and without a sanitizer, a use-after-free that is silent, and a length that fits in the wrong type.
minutes: 120
tags: [security, undefined-behaviour, buffer-overflow, off-by-one, integer-overflow, truncation, use-after-free, timing-side-channel, constant-time, format-string, sanitizers, addresssanitizer, canary, hardening]
---

Chapter 16 introduced undefined behaviour as a contract: the standard places no
requirements on what a program with UB does, so the compiler is free to assume it
never happens. That chapter treated the freedom as a *hazard* — a program that
appears to work and then does not.

This chapter treats the same freedom as a *permission*, and the permission is
held by whoever can influence the input. Undefined behaviour is not a crash. It
is a licence to write somewhere the program never intended, and a program that
takes input from a network is a program that hands out that licence. The word for
that is a vulnerability.

The good news is that this is the part of security that is most countable. A
buffer overflow is a number of bytes. A wrapping multiplication is a number of
items. A timing side channel is a number of bytes compared. None of the blocks
below needs a clock, a network, or a victim: each one measures the mechanism and
prints the count, and the count is the whole exploit. That is deliberate, and it
is the same discipline as the last two chapters — a duration cannot go in a
fence, and it does not have to.

## Undefined behaviour is a permission, not a crash

Two fields, side by side in a struct: a name, and the flag that says whether the
session is an administrator. The distance between them is a number the compiler
will tell you, and it is not a number you chose.

```cpp run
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
```

```text
offsetof(admin) = 8, sizeof(Session) = 9

 index   unchecked   checked   admin after
     0    accepted  accepted             0
     1    accepted  accepted             0
     2    accepted  accepted             0
     3    accepted  accepted             0
     4    accepted  accepted             0
     5    accepted  accepted             0
     6    accepted  accepted             0
     7    accepted  accepted             0
     8    past end   refused             1

the unchecked writer accepted 9 of 9 writes
the checked writer accepted 8 and refused 1
the flag changed 1 time(s) under the unchecked writer: yes
the flag is still clear under the checked writer: yes
the distance from the last byte of the buffer to the flag is 1 byte
so one byte of overflow is the whole exploit: yes
```

`offsetof(admin)` is 8 and `sizeof(Session)` is 9. There is no padding between
the buffer and the flag, because a `char` array needs no alignment and a `bool`
needs one byte — so the byte immediately after `name[7]` is `admin`. One write
past the end of the name, and the flag is set.

That is the whole exploit. The table shows it twice over: the unchecked writer
accepts 9 of 9 writes because there is nothing in it that could refuse one, and
the single write at index 8 is the one that flips the flag. The checked writer
accepts 8 and refuses 1, and its flag stays clear.

The number worth pausing on is the last one: the distance from the last byte of
the buffer to the flag is **1 byte**. Most buffer overflows are not one byte, and
most do not land on a flag. This one is arranged to, which is the point — it
makes the mechanism visible in a table instead of leaving it as a story about a
struct layout in a compiler nobody has any more.

:::danger A sanitizer turns an exploit into a crash, and that is not the same as fixing it
The block above has undefined behaviour in it and prints a clean table. Compile
it with `-fsanitize=address` and it stops with a report. Both of those are true,
and neither is the point. The point is that the *program* is wrong, and the two
tools disagree about whether you should find out by reading the source or by
running it. A sanitizer is a detector, not a repair: it will tell you that a
write went past a buffer, and it will tell you nothing about the five other
writes in the same function that were one byte short of a bug and passed review
because they never went off the end during the test suite.
:::

## The check that is on the wrong quantity

The first defence against the last block is a length check, and the first way to
write it wrong is to check the wrong length. A message on the wire declares its
own size, and a parser has two sizes in scope: the buffer it will copy into, and
the bytes that actually arrived. Both are sizes. Only one of them bounds the
copy.

```cpp run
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
```

```text
a 64-byte body buffer; the wire format declares its own length

                case  declared   arrived  by buffer  by arrival   overrun
        honest, fits         8        64     accept      accept         0
       honest, exact        64        64     accept      accept         0
 declares the buffer        64         8     accept      reject        56
    declares 63 of 8        63         8     accept      reject        55
     declares 8 of 8         8         8     accept      accept         0

the buffer-size check accepted 5 of the 5 cases
the arrival check accepted 3
the buffer-size check alone would read 111 bytes past the end
the two checks agree on every case: no
a check on the wrong quantity is worse than no check: yes
the largest declared length that fits the buffer is 64
```

The buffer-size check accepts **5 of the 5 cases**. The arrival check accepts
**3**. The two disagree on the two cases that declare more than arrived — 64
declared against 8 arrived, and 63 against 8 — and on those two the buffer-size
check alone would read **111 bytes** past the end of what arrived.

The detail that makes this a security bug rather than a typo is the last line of
the table: the largest declared length that fits the buffer is 64. Every one of
those 111 bytes is inside the buffer. Nothing reads past the *buffer*. It reads
past the *message*, which is a different thing, and the bytes it reads belong to
whatever the previous message left there. That is the shape of most overreads,
and it is not an off-by-one: it is a correct comparison performed against a
quantity that was never the bound.

Notice, too, that `accepts_by_buffer` does not need the message at all — it takes
a number and answers a question about the buffer. A function that never looks at
the data it is validating is a function that cannot validate the data. That is
the smell, and it is visible before the block is run.

## A size that wraps

The second way to get a length wrong is to compute it. `count * sizeof(Item)` is
the first line of almost every allocation, and on an unsigned type it is not
undefined behaviour — it is worse. It is defined, it wraps, and it produces a
small number that passes every check anybody thought to write.

```cpp run
// A size calculation that overflows, and the check that catches it.
//
// `count * sizeof(Item)` is the first line of almost every allocation, and on an
// unsigned type it is not undefined behaviour -- it is worse than that. It is
// defined, it wraps, and it produces a small number that passes every check
// anybody thought to write.
//
// The consequence is the classic shape of a heap overflow: the allocation is
// sized for the wrapped value and the loop writes the true one. The block counts
// both, so the defect is visible without allocating anything dangerous.
#include <cstddef>
#include <cstdio>
#include <limits>

namespace {
struct Item {
    char payload[8];
};
constexpr unsigned long long ITEM_BYTES = sizeof(Item);

// The naive calculation. `count * ITEM_BYTES` is unsigned, so it wraps silently.
unsigned long long naive_bytes(unsigned long long count) {
    return count * ITEM_BYTES;
}

// The checked calculation. It asks whether the multiplication fits, rather than
// whether the result looks small.
bool checked_bytes(unsigned long long count, unsigned long long* out) {
    return !__builtin_mul_overflow(count, ITEM_BYTES, out);
}

// How many items the allocation has room for, given what was asked for.
unsigned long long capacity_of(unsigned long long bytes) {
    return bytes / ITEM_BYTES;
}
}  // namespace

int main() {
    const unsigned long long cases[] = {
        16ULL,
        1000ULL,
        1ULL << 60,
        (1ULL << 61) - 1,
        1ULL << 61,
        (1ULL << 61) + 1,
        std::numeric_limits<unsigned long long>::max(),
    };
    const std::size_t n = sizeof(cases) / sizeof(cases[0]);

    std::printf("sizeof(Item) = %llu bytes, unsigned arithmetic wraps silently\n\n",
                ITEM_BYTES);
    std::printf("%22s %21s %7s %8s %21s\n", "count", "naive", "fits?", "checked",
                "room for");

    long long wrapped = 0;
    long long caught = 0;
    unsigned long long worst_missing = 0;
    bool all_smaller = true;
    for (std::size_t i = 0; i < n; ++i) {
        const unsigned long long count = cases[i];
        const unsigned long long naive = naive_bytes(count);
        unsigned long long exact = 0;
        const bool fits = checked_bytes(count, &exact);
        const unsigned long long room = capacity_of(naive);

        if (!fits) {
            ++wrapped;
            ++caught;
            // The true product is count * ITEM_BYTES, which is at least count,
            // so a wrapped value below count is below the true product.
            if (naive >= count) all_smaller = false;
            const unsigned long long missing = count - room;
            if (missing > worst_missing) worst_missing = missing;
        }

        std::printf("%22llu %21llu %7s %8s %21llu\n", count, naive,
                    fits ? "yes" : "no", fits ? "accept" : "reject", room);
    }

    std::printf("\nthe naive calculation produced a value the checked one rejects "
                "in %lld of %zu cases\n", wrapped, n);
    std::printf("the check caught %lld of them\n", caught);
    std::printf("at a count of %llu the allocation has room for %llu items,\n",
                1ULL << 61, capacity_of(naive_bytes(1ULL << 61)));
    std::printf("and the loop writes %llu\n", 1ULL << 61);
    std::printf("the largest shortfall is %llu items\n", worst_missing);
    std::printf("every wrapped value was smaller than the true product: %s\n",
                all_smaller ? "yes" : "no");
    std::printf("a wrapped length is a small number that passes a size check: %s\n",
                capacity_of(naive_bytes(1ULL << 61)) < (1ULL << 61) ? "yes" : "no");
}
```

```text
sizeof(Item) = 8 bytes, unsigned arithmetic wraps silently

                 count                 naive   fits?  checked              room for
                    16                   128     yes   accept                    16
                  1000                  8000     yes   accept                  1000
   1152921504606846976   9223372036854775808     yes   accept   1152921504606846976
   2305843009213693951  18446744073709551608     yes   accept   2305843009213693951
   2305843009213693952                     0      no   reject                     0
   2305843009213693953                     8      no   reject                     1
  18446744073709551615  18446744073709551608      no   reject   2305843009213693951

the naive calculation produced a value the checked one rejects in 3 of 7 cases
the check caught 3 of them
at a count of 2305843009213693952 the allocation has room for 0 items,
and the loop writes 2305843009213693952
the largest shortfall is 16140901064495857664 items
every wrapped value was smaller than the true product: yes
a wrapped length is a small number that passes a size check: yes
```

Seven counts, and the naive calculation produces a value the checked one rejects
in **3** of them. At a count of 2^61 the allocation has room for **0** items and
the loop writes **2^61**. The largest shortfall in the table is
**16,140,901,064,495,857,664** items — a number that is only meaningful as a
count of things that were supposed to exist and do not.

The verdict line is the one to keep: *every wrapped value was smaller than the
true product*. That is not a coincidence of these seven counts. A product that
wraps is congruent to the true product modulo 2^64, and the true product of a
count of at least 2^61 and a size of at least 8 is at least 2^64 — so the wrapped
value is always below it. Which means the failure is always in the direction that
a size check cannot see: too small, plausible, and accepted.

`__builtin_mul_overflow` is the fix, and it is one line. It asks whether the
product fits rather than whether the result looks small, and it answers a
question about the arithmetic instead of about the appearance of a number.

## A comparison that tells the attacker where it stopped

Not every security bug is a memory bug. This one writes nothing out of bounds and
reads nothing it should not: it is correct, and it leaks the secret anyway.

```cpp run
// A timing side channel, counted.
//
// The way to steal a secret one byte at a time is not to guess it. It is to
// guess a prefix, send the guess, and *time the answer*: a comparison that stops
// at the first difference takes longer the longer the prefix it got right. After
// 256 x 16 tries the secret is known.
//
// A duration cannot go in a fence, and it does not need to: the side channel is
// the number of bytes the comparison looked at, and that is a count. The table
// below reads like a clock, and it is arithmetic.
//
// The fix is the second column. A constant-time comparison looks at every byte
// whatever the input is, so the count carries no information -- which is a claim
// you can check, and this block does. The one thing it cannot hide is the
// length, and the block says so rather than pretending otherwise.
#include <cstddef>
#include <cstdio>
#include <string>

namespace {
// The comparison everybody writes. It is correct, and it leaks: it stops at the
// first byte that differs, so the number of bytes it looks at is a function of
// how much of the guess was right.
std::size_t compare_early(const std::string& a, const std::string& b) {
    const std::size_t n = a.size() < b.size() ? a.size() : b.size();
    for (std::size_t i = 0; i < n; ++i) {
        if (a[i] != b[i]) return i + 1;   // stops here; the caller learns where
    }
    return n;
}

// The comparison a secret needs. It looks at every byte whatever the input is,
// so the count carries no information. It still answers the question -- the
// answer is the accumulator, not an early return -- and it reports the count
// through an out-parameter so the table can show the two side by side.
bool compare_constant(const std::string& a, const std::string& b,
                      std::size_t* bytes_seen) {
    *bytes_seen = 0;
    // The length is not hidden by any of this, and a comparison cannot hide it
    // either: two strings of different lengths are simply not equal.
    if (a.size() != b.size()) return false;
    unsigned char difference = 0;
    for (std::size_t i = 0; i < a.size(); ++i) {
        difference = static_cast<unsigned char>(
            difference | static_cast<unsigned char>(a[i] ^ b[i]));
    }
    *bytes_seen = a.size();
    return difference == 0;
}
}  // namespace

int main() {
    const std::string secret = "s3cr3t-p4ssw0rd!";
    const std::size_t n = secret.size();

    std::printf("a %zu-byte secret, and guesses that share a prefix with it\n\n",
                n);
    std::printf("%14s %14s %16s\n", "shared prefix", "early-exit", "constant-time");

    long long leak = 0;
    long long flat = 0;
    bool constant_is_flat = true;
    std::size_t first_constant = 0;
    for (std::size_t shared = 0; shared <= n; ++shared) {
        // A guess that agrees with the secret for `shared` bytes and then does
        // not. This is what an attacker sends.
        std::string guess = secret;
        if (shared < n) guess[shared] = static_cast<char>(secret[shared] ^ 0x01);

        const std::size_t early = compare_early(secret, guess);
        std::size_t constant = 0;
        compare_constant(secret, guess, &constant);
        if (shared == 0) first_constant = constant;
        if (constant != first_constant) constant_is_flat = false;
        leak += static_cast<long long>(early);
        flat += static_cast<long long>(constant);
        std::printf("%14zu %14zu %16zu\n", shared, early, constant);
    }

    // The two comparisons must still agree on the answer itself, or the fix
    // would have traded a leak for a wrong answer.
    std::size_t seen = 0;
    const bool agrees =
        compare_constant(secret, secret, &seen) &&
        !compare_constant(secret, "s3cr3t-p4ssw0rd?", &seen);

    std::size_t mismatch_seen = 0;
    compare_constant(secret, std::string(1, secret[0]), &mismatch_seen);

    std::printf("\nthe early-exit count rises with the shared prefix: %s\n",
                compare_early(secret, secret) >
                        compare_early(secret, std::string(1, secret[0] ^ 1) +
                                                  secret.substr(1))
                    ? "yes" : "no");
    std::printf("the constant-time count is the same for every guess of the same "
                "length: %s\n", constant_is_flat ? "yes" : "no");
    std::printf("the constant-time comparison still returns the right answer: %s\n",
                agrees ? "yes" : "no");
    std::printf("a guess of the wrong length is refused after %zu bytes: %s\n",
                mismatch_seen, mismatch_seen == 0 ? "yes" : "no");
    std::printf("so the fix hides the prefix and leaves only the length: %s\n",
                constant_is_flat && mismatch_seen == 0 ? "yes" : "no");
    std::printf("total bytes seen: early %lld, constant %lld, over %zu guesses\n",
                leak, flat, n + 1);
}
```

```text
a 16-byte secret, and guesses that share a prefix with it

 shared prefix     early-exit    constant-time
             0              1               16
             1              2               16
             2              3               16
             3              4               16
             4              5               16
             5              6               16
             6              7               16
             7              8               16
             8              9               16
             9             10               16
            10             11               16
            11             12               16
            12             13               16
            13             14               16
            14             15               16
            15             16               16
            16             16               16

the early-exit count rises with the shared prefix: yes
the constant-time count is the same for every guess of the same length: yes
the constant-time comparison still returns the right answer: yes
a guess of the wrong length is refused after 0 bytes: yes
so the fix hides the prefix and leaves only the length: yes
total bytes seen: early 152, constant 272, over 17 guesses
```

The early-exit column rises from 1 to 16 as the shared prefix grows, and it rises
by exactly one per byte. The constant-time column is 16 in every row. Over the 17
guesses the early comparison looks at **152** bytes and the constant one looks at
**272** — the fix costs more work, and it buys the property that the work is the
same for every input.

The attack does not need the secret to be compared byte by byte in a loop. It
needs the *number of bytes compared* to depend on the input, and that is what the
first column provides: the byte count rises by one for each byte of the prefix a
guess got right, so two guesses that differ by one correct byte differ by one in
the count. The fix is to look at every byte whatever the input is, and to return
the answer as an accumulator rather than as an early return — `difference` is
never used to decide *when* to stop, only *what* to report at the end.

The block also reports the thing the fix does not do, and it is important that it
does rather than leaving it as a footnote: a guess of the wrong length is refused
after **0** bytes. The length is not hidden. No comparison hides the length, and
a reader who is told that constant-time comparison hides everything will write
one that compares lengths first and believe it is safe. The honest statement is
narrower and more useful: the fix hides the *content*, and the length is a
separate problem with a separate answer.

## What the compiler will not write for you

One class of vulnerability has been designed out of the language, and the way it
was designed out is a diagnostic.

```cpp warn
// The bug the compiler refuses to write for you.
//
// `printf(argv[1])` reads like "print what the user typed". It is a format
// string vulnerability: the argument is not data, it is a *format*, so the user
// controls how many arguments are popped off the stack and -- with `%n` -- where
// a count gets written. This is not a bug you can find by running the program,
// because the program does exactly what you told it to.
//
// The compiler knows. `-Wformat-security` is part of `-Wall`, and it says so.
// This block is a `warn` block: the diagnostic is real, and it is not fatal
// unless you make it fatal, which is the reason `-Werror` is in this book's
// compile line and not merely in its prose.
#include <cstdio>

int main(int argc, char** argv) {
    if (argc > 1) std::printf(argv[1]);
    return 0;
}
```

```text
warning: format string is not a string literal (potentially insecure) [-Wformat-security]
```

`printf(argv[1])` is not a call that prints a string. It is a call that *compiles
a program* from a string, at run time, using the caller's data as the source.
`%n` writes a count to an address taken from the argument list; `%s` reads one.
The compiler knows this and says so, and the message is a warning rather than an
error because C's `printf` is not going to change.

The line this book compiles everything with is `-Wall -Wextra -Werror`, and this
is the reason. A diagnostic you do not promote is a diagnostic you will ship.
The correct call is `std::printf("%s", argv[1])` — which is not a shorter way of
writing the same thing, it is a different thing: one takes a format and
arguments, the other takes a string.

## The same three files, built twice

Everything above is a defect you can read. The next one you cannot, and the
reason is not that it is subtle. It is that the plain build of it works.

```cpp compile-files
/* ===== token.h ===== */
#pragma once

#include <string>

// A session token. The caller owns it once acquired, and owns the obligation to
// release it exactly once.
std::string* acquire_token(const std::string& value);
void release_token(std::string* token);
/* ===== token.cpp ===== */
#include "token.h"

std::string* acquire_token(const std::string& value) {
    return new std::string(value);
}

void release_token(std::string* token) {
    delete token;
}
/* ===== main.cpp ===== */
#include "token.h"

#include <cstdio>

int main() {
    std::string* token = acquire_token("s3ss10n-t0ken");
    std::string* stale = token;   // a second name for the same object

    release_token(token);         // the object is gone; the name is not

    // The use-after-free. A real program does this in a log line, or in a
    // cleanup path that runs after the session it belonged to has ended.
    std::printf("the stale token reports %zu bytes\n", stale->size());
    return 0;
}
```

Three files: a token the caller owns, a function that frees it, and a `main` that
takes a second name for it before the free and reads through that name after.
Compile it and it runs to completion. Build the same three files with a sanitizer
and it stops:

```sh run-project
# The same three files, built twice. This is the whole tooling claim of the
# chapter: a sanitizer is not a different program, it is the same program with a
# different build. The plain build of a use-after-free runs to completion, which
# is exactly why the defect survives review; the sanitised build is the one that
# stops.
set -e

clang++ -std=c++17 -Wall -Wextra -Werror -o plain main.cpp token.cpp
echo "the plain build compiled without complaint: yes"

clang++ -std=c++17 -Wall -Wextra -fsanitize=address -g -o checked main.cpp token.cpp
echo "the sanitised build came from the same three files: yes"

if ./plain >/dev/null 2>&1; then
    echo "the plain build ran to completion: yes"
else
    echo "the plain build ran to completion: no"
fi

if ./checked >/dev/null 2>report.txt; then
    echo "the sanitised build was caught: no"
else
    echo "the sanitised build was caught: yes"
fi

if grep -q "heap-use-after-free" report.txt; then
    echo "the report names the defect: yes"
else
    echo "the report names the defect: no"
fi
```

```text
the plain build compiled without complaint: yes
the sanitised build came from the same three files: yes
the plain build ran to completion: yes
the sanitised build was caught: yes
the report names the defect: yes
```

This is the block the chapter was built around, and the thing it demonstrates is
not that the sanitizer works. It is that **the plain build ran to completion**.
There is no crash, no wrong answer printed, no warning at compile time. The
program read a block of memory that had been freed, and the read returned
something, and the program continued, because reading freed heap memory is not
something the operating system stops. It stops when the block has been unmapped,
which happens to pages, not to sixteen-byte allocations.

That is why this class of bug survives review and survives testing. A test suite
that checks the *answer* will not catch it, because the answer was right. The
same source, two builds, and only one of them tells you.

:::pitfall The bug that works when you run it
The three-file listing above has a use-after-free, and the way you would normally
find it is by running it and seeing it fail. It does not fail. The failure mode of
a use-after-free is that it works — until an unrelated change moves an allocation
and the freed block is handed to something else, at which point the program reads
another object's bytes and the bug is reported as a bug in *that* object. The
distance between the cause and the symptom is the reason this is a security
problem rather than a maintenance problem: an attacker does not need the program
to fail, only to read the wrong bytes and act on them.
:::

## What the sanitizer actually says

The shell block reports that the sanitizer caught the defect. This is the same
defect in one file, and what the report looks like:

```cpp run-san-catch
// A use-after-free, and the only thing that notices.
//
// The token is freed, and then read through a pointer that was taken before the
// free. Nothing about the *source* is wrong on the line that reads it: the
// pointer is valid, the type is right, and the program compiles. What is wrong
// is a fact about time, and no type system in C++ carries that fact.
//
// Run this without a sanitizer and it does not crash. It reads whatever now
// occupies that block -- the chapter's shell companion does exactly that and
// records the exit code -- which is what makes it a security bug rather than a
// crash: the failure is silent, and silence is what an attacker wants.
//
// This block is a `run-san-catch`: the claim is not that the program works, but
// that the sanitizer names the defect.
#include <cstdio>
#include <cstring>

int main() {
    char* token = new char[16];
    std::strcpy(token, "s3ss10n-t0ken");
    char* alias = token;   // a second name for the same block

    delete[] token;        // the block is gone; the name is not

    // The read below is the use-after-free. It is also how a session token gets
    // logged after the session it belonged to has been destroyed.
    std::printf("the stale pointer still reads: %s\n", alias);
    return 0;
}
```

```text
ERROR: AddressSanitizer: heap-use-after-free on address
```

The report is worth reading rather than counting, because it is the only part of
this chapter that produces a *narrative*. It says what the access was, where the
block was allocated, and where it was freed — three lines that together answer
the question a reviewer cannot answer from the source: which free made this
pointer stale, and how long ago. That is a different kind of evidence from a
count, and it is the reason the sanitizer is worth its cost even though this
chapter is otherwise built out of numbers.

Two details in the report are not reproducible and must not be read as claims.
The address (`0x6020000009b0`) changes between runs, and so does the process id
in the `==NNNN==` prefix. They are in the report because the report is a
transcript; they are not in the fence above, because the fence is a claim. That
distinction is the whole reason this chapter's other blocks print counts.

## A length that fits, in a type that does not

The wrapped multiplication of the earlier section is a wrap. Its sibling is a
conversion, and the conversion is worse in one specific way: it produces no
diagnostic at all, not even from a sanitizer, because it is not undefined. It is
defined, and it is wrong.

```cpp run
// A length that fits, in a type that does not.
//
// The wire carries a 64-bit length. The code that copies the body keeps it in an
// `int`, because that is what the buffer index is, and the conversion is
// silent -- it is one of the "usual arithmetic conversions", so it produces no
// warning even under `-Wall -Wextra -Werror`. A length of 2^32 + 8 arrives,
// becomes 8, passes every check written against the small number, and the copy
// that follows is not the copy anybody reasoned about.
//
// The consequence the table makes visible is a collision: two lengths that are
// not equal narrow to the same `int`, so no check performed on the narrowed
// value can tell them apart. This is the sibling of the wrapped multiplication
// -- the multiplication wraps, the conversion truncates, and both produce a
// small number that a size check accepts. Nothing here is undefined, which is
// why a sanitizer does not catch it either.
#include <cstddef>
#include <cstdint>
#include <cstdio>

namespace {
// What the code does: keep a 64-bit length in an `int`.
int as_int(std::uint64_t length) {
    return static_cast<int>(length);
}

// What it should do: refuse the ones that do not fit.
bool fits_in_int(std::uint64_t length) {
    return length <= 0x7FFFFFFFu;
}
}  // namespace

int main() {
    const std::uint64_t cases[] = {
        8ULL,
        64ULL,
        0x7FFFFFFFULL,
        0x80000000ULL,
        0x100000000ULL + 8ULL,
        0x1FFFFFFFFULL,
        0xFFFFFFFFFFFFFFFFULL,
    };
    const std::size_t n = sizeof(cases) / sizeof(cases[0]);

    std::printf("a 64-bit length, narrowed to the int a buffer index uses\n\n");
    std::printf("%22s %14s %9s\n", "declared length", "as int", "fits?");

    long long accepted = 0;
    long long refused = 0;
    long long collisions = 0;
    for (std::size_t i = 0; i < n; ++i) {
        const std::uint64_t length = cases[i];
        const int narrowed = as_int(length);
        const bool fits = fits_in_int(length);
        if (fits) {
            ++accepted;
        } else {
            ++refused;
        }
        // Does any *other* length in the list narrow to the same value?
        bool collides = false;
        for (std::size_t j = 0; j < n; ++j) {
            if (j != i && as_int(cases[j]) == narrowed) collides = true;
        }
        if (collides) ++collisions;
        std::printf("%22llu %14d %9s\n",
                    static_cast<unsigned long long>(length), narrowed,
                    fits ? "yes" : "no");
    }

    std::printf("\nthe range check accepted %lld of the %zu lengths\n", accepted, n);
    std::printf("it refused %lld\n", refused);
    std::printf("the length that arrives as 2^32 + 8 becomes %d\n",
                as_int(0x100000000ULL + 8ULL));
    std::printf("and the length 8 becomes %d as well\n", as_int(8ULL));
    std::printf("two different declared lengths narrow to the same int: %s\n",
                as_int(8ULL) == as_int(0x100000000ULL + 8ULL) ? "yes" : "no");
    std::printf("so a check on the narrowed value cannot tell them apart: %s\n",
                collisions > 0 ? "yes" : "no");
    std::printf("and the 2^32 + 8-byte message is copied as %d bytes\n",
                as_int(0x100000000ULL + 8ULL));
}
```

```text
a 64-bit length, narrowed to the int a buffer index uses

       declared length         as int     fits?
                     8              8       yes
                    64             64       yes
            2147483647     2147483647       yes
            2147483648    -2147483648        no
            4294967304              8        no
            8589934591             -1        no
  18446744073709551615             -1        no

the range check accepted 3 of the 7 lengths
it refused 4
the length that arrives as 2^32 + 8 becomes 8
and the length 8 becomes 8 as well
two different declared lengths narrow to the same int: yes
so a check on the narrowed value cannot tell them apart: yes
and the 2^32 + 8-byte message is copied as 8 bytes
```

The range check accepted **3** of the 7 lengths and refused **4**. The line that
matters is the pair below the table: the length that arrives as 2^32 + 8 becomes
**8**, and the length **8** becomes **8** as well. Two different declared lengths
narrow to the same `int`, so no check performed on the narrowed value can tell
them apart — and the 2^32 + 8-byte message is copied as 8 bytes.

An unsigned multiplication that wraps and a narrowing conversion are the same
shape of bug: a number that does not fit in the type the code uses for it, a
silent reduction to a smaller number, and a check downstream that was written
against the small one. The difference is only which tool notices. `-fsanitize=undefined`
catches the signed overflow that would otherwise be the third member of this
family; it does not catch the wrap of an unsigned type and it does not catch the
narrowing, because neither is undefined. Both are the code doing exactly what it
was told.

:::warning The three checks that are the same check
A size check is only as good as the type it is performed in. `if (count > MAX)`
is a correct check on `count` and a useless one on `count` narrowed to `int`,
because the comparison happens after the narrowing. The three defects in this
chapter — the wrap, the truncation, and the off-by-one — share a single fix that
is not a check at all: do the arithmetic in a type that can hold the answer, and
validate the *value that bounds the copy* rather than a value that resembles it.
:::

:::scenario The message that declared more than it delivered

A binary protocol carries messages as `[declared length][body]`, and the reader
validates the declared length before copying the body into a fixed buffer. The
check is `declared <= sizeof(buffer)`. It has been in the code for two years and
it has never fired, which has been taken as evidence that it is correct.

It has never fired because the clients are honest: they declare what they send.
The defect needs a message that declares more than it delivers, and the only way
to produce one used to be a bug in a client. Then a mobile client ships with a
write that the network interrupts, and the receiver gets a header claiming 64
bytes and 8 bytes of body. The check passes — 64 is not bigger than the buffer —
and the copy reads 56 bytes past the end of what arrived. Those 56 bytes belong
to the previous message on the same connection, and they are re-emitted in the
response.

:::solution

The check is a correct comparison against a quantity that was never the bound.
The bound on the copy is the number of bytes that arrived, not the size of the
destination, and the two are equal only when the message is intact. So the check
has to be against the bytes that remain, and the block earlier in this chapter
counts what the difference costs: the buffer-size check accepts 5 of 5 cases and
reads 111 bytes past the end of the data, while the remaining-bytes check accepts
3 and reads none.

The second thing to fix is the evidence. "The check has never fired" is not
evidence that the check is correct; it is evidence that the input has never been
malformed. A check on a quantity that only the sender controls stays silent until
a sender is wrong, and the response to that is a test that sends a malformed
message on purpose, not a note in the incident review.

:::

## Key takeaways

- **Undefined behaviour is a permission, not a crash.** One byte past an 8-byte
  buffer set the `bool` beside it, and the write was accepted by a function with
  nothing in it that could refuse one.
- **The distance is the exploit.** `offsetof(admin)` was 8 against a buffer of 8,
  so the overflow was 1 byte — and a 1-byte overflow is the one that never looks
  like one.
- **A check on the wrong quantity is worse than no check.** The buffer-size check
  accepted 5 of 5 cases and would have read 111 bytes past the end of the data,
  because every one of those bytes was inside the buffer.
- **A wrapped product is always too small.** In 3 of 7 cases the naive
  multiplication produced a value the checked one rejected, and at a count of
  2^61 the allocation had room for 0 items against a loop that wrote 2^61.
- **A timing side channel is a count, not a clock.** The early-exit comparison
  looked at 152 bytes over 17 guesses and the constant-time one at 272; the
  difference is that the second number is the same for every guess.
- **A constant-time comparison hides the content and not the length.** A guess of
  the wrong length was refused after 0 bytes, and pretending otherwise produces a
  fix that is worse than the bug.
- **`printf` with a user string is a program, not a call.** The compiler says so,
  and `-Werror` is what turns the sentence into a build failure.
- **The plain build of a use-after-free works.** The same three files ran to
  completion without a sanitizer and stopped with one, and only the second run
  told the truth.
- **A narrowing conversion is a wrap the sanitizer cannot see.** 2^32 + 8 and 8
  both became 8, so the check that ran on the narrowed value could not tell a
  huge message from a small one.

## Practice

- [ ] Put a guard value between a buffer and the field after it, overflow the
      buffer by a string copy, and count how many overflow lengths the guard
      catches and which of them it cannot.
- [ ] Write a reader for a message that holds several length-prefixed fields, and
      report for each field whether the correct bound is the buffer size or the
      bytes that remain.
- [ ] Write the checked version of the allocation size calculation, and count
      both what it refuses and whether it refuses anything it should accept.
- [ ] Verify a list of candidate tokens against a secret with a constant-time
      comparison, and report the byte count for each candidate together with
      whether the two comparisons agree on the answer.

## Solutions

:::solution Exercise 1

The guard is a canary: a known value placed between the buffer and the return
address, checked before the function returns. What it catches turns out to depend
on the *kind* of overflow, and the reason is one byte.

```cpp run
// A canary, and the one byte that makes it work.
//
// The previous block put a flag next to a buffer and let one byte of overflow
// reach it. The standard mitigation is to put a *known value* between the buffer
// and the return address, and check it before returning. This block builds that
// and then asks the two questions a mitigation has to answer: what does it
// catch, and what does it not.
//
// The answer to the second is the reason the canary's low byte is zero. A string
// overflow copies until it finds a NUL, so it must deposit a zero *somewhere* in
// the canary -- and the canary's own low byte is already zero, so either the copy
// stops at that byte and changes nothing beyond it, or it writes a non-zero byte
// there and the canary no longer matches. Either way the check fires.
//
// An attacker who is not copying a string has no such constraint, and one who
// knows the canary can simply write it back. The block counts both.
#include <cstddef>
#include <cstdio>

namespace {
constexpr std::size_t BUF = 8;
constexpr std::size_t CANARY_BYTES = 8;
constexpr std::size_t RET = 8;
constexpr std::size_t TOTAL = BUF + CANARY_BYTES + RET;

// The low byte is zero, and that is not an accident of this constant.
constexpr unsigned long long CANARY = 0x0123456789ABCD00ULL;

void lay_out(unsigned char* mem) {
    for (std::size_t i = 0; i < TOTAL; ++i) mem[i] = 0;
    // Little-endian, so byte 0 of the canary is the low byte.
    for (std::size_t i = 0; i < CANARY_BYTES; ++i)
        mem[BUF + i] = static_cast<unsigned char>((CANARY >> (8 * i)) & 0xFF);
}

unsigned long long read_canary(const unsigned char* mem) {
    unsigned long long value = 0;
    for (std::size_t i = 0; i < CANARY_BYTES; ++i)
        value |= static_cast<unsigned long long>(mem[BUF + i]) << (8 * i);
    return value;
}

// A string overflow: `k` attacker bytes, then the terminator the copy must
// supply. This is `strcpy` into `buf` from a `k`-byte source.
void overflow_string(unsigned char* mem, std::size_t k) {
    for (std::size_t i = 0; i < k && BUF + i < TOTAL; ++i) mem[BUF + i] = 0x41;
    if (BUF + k < TOTAL) mem[BUF + k] = 0x00;
}

// A byte copy: no terminator, and the attacker knows the canary, so the bytes
// that land on the canary are written back afterwards.
void overflow_memcpy(unsigned char* mem, std::size_t k) {
    for (std::size_t i = 0; i < k && BUF + i < TOTAL; ++i) mem[BUF + i] = 0x41;
    for (std::size_t i = 0; i < CANARY_BYTES; ++i)
        mem[BUF + i] = static_cast<unsigned char>((CANARY >> (8 * i)) & 0xFF);
}
}  // namespace

int main() {
    const std::size_t K = 16;
    std::printf("a buffer of %zu bytes, then a %zu-byte canary, then the return "
                "address\n", BUF, CANARY_BYTES);
    std::printf("the canary is 0x%016llx; its low byte is %02llx\n\n", CANARY,
                CANARY & 0xFFULL);
    std::printf("%10s %12s %12s\n", "overflow", "string", "byte copy");

    unsigned char mem[TOTAL];
    long long caught_string = 0;
    long long caught_copy = 0;
    for (std::size_t k = 1; k <= K; ++k) {
        lay_out(mem);
        overflow_string(mem, k);
        const bool string_detected = read_canary(mem) != CANARY;
        if (string_detected) ++caught_string;

        lay_out(mem);
        overflow_memcpy(mem, k);
        const bool copy_detected = read_canary(mem) != CANARY;
        if (copy_detected) ++caught_copy;

        std::printf("%10zu %12s %12s\n", k, string_detected ? "caught" : "missed",
                    copy_detected ? "caught" : "missed");
    }

    std::printf("\nthe canary caught %lld of the %zu string overflows\n",
                caught_string, K);
    std::printf("it caught %lld of the %zu byte copies by an attacker who knows "
                "it\n", caught_copy, K);
    std::printf("the canary's low byte is zero: %s\n",
                (CANARY & 0xFFULL) == 0 ? "yes" : "no");
    std::printf("a string overflow must leave a zero inside the canary: %s\n",
                caught_string == static_cast<long long>(K) ? "yes" : "no");
    std::printf("so a canary stops the accident and not the attacker: %s\n",
                caught_string == static_cast<long long>(K) && caught_copy == 0
                    ? "yes" : "no");
}
```

```text
a buffer of 8 bytes, then a 8-byte canary, then the return address
the canary is 0x0123456789abcd00; its low byte is 00

  overflow       string    byte copy
         1       caught       missed
         2       caught       missed
         3       caught       missed
         4       caught       missed
         5       caught       missed
         6       caught       missed
         7       caught       missed
         8       caught       missed
         9       caught       missed
        10       caught       missed
        11       caught       missed
        12       caught       missed
        13       caught       missed
        14       caught       missed
        15       caught       missed
        16       caught       missed

the canary caught 16 of the 16 string overflows
it caught 0 of the 16 byte copies by an attacker who knows it
the canary's low byte is zero: yes
a string overflow must leave a zero inside the canary: yes
so a canary stops the accident and not the attacker: yes
```

The canary is `0x0123456789abcd00`, and its low byte is zero on purpose. A string
overflow copies until it finds a NUL, so it must deposit a zero somewhere inside
the canary. If that zero lands on the canary's own low byte — which is already
zero — the copy stops there and changes nothing past it. If it lands later, the
low byte has been overwritten with a non-zero attacker byte and the canary no
longer matches. Either way the check fires, and the table shows it firing on all
**16** of the 16 string overflows.

A byte copy has no such constraint. The attacker writes arbitrary bytes, and an
attacker who knows the canary simply writes it back: **0** of the 16 are caught.
That is the honest statement of what a canary is. It converts an accident into a
detected failure, and it raises the cost of an attack from "write some bytes" to
"write some bytes and know a secret". It is a speed bump, and the table says so
rather than describing it as a defence.

:::

:::solution Exercise 2

The message is a sequence of `[4-byte length][body]` fields in one buffer, and
the reader has two numbers it could compare a length against: the size of the
whole buffer, and the bytes that remain. Both are named `length` somewhere in the
code, and only one of them bounds the read.

```cpp run
// The check that looks right because the variable is named `length`.
//
// A message is a sequence of length-prefixed fields packed into one buffer. Each
// field is `[4-byte length][body]`. The reader for field i has a number to
// compare the length against, and there are two of them in scope: the size of
// the whole buffer, and the number of bytes that remain after the fields already
// read. Both are sizes. Only one of them bounds the read.
//
// When the check is against the whole buffer, a field that declares more than
// remains passes, and the body read walks into the next field and then off the
// end. The block counts, for each field, how many bytes the correct check refuses
// and how many bytes the wrong check reads anyway -- so the defect is a number
// before it is a crash.
#include <cstddef>
#include <cstdio>

namespace {
constexpr std::size_t BUFFER = 32;
constexpr std::size_t PREFIX = 4;

// The wrong check: is the length too big for the buffer?
bool fits_buffer(std::size_t declared) {
    return declared <= BUFFER;
}

// The right check: is the length bigger than what is left?
bool fits_remaining(std::size_t declared, std::size_t remaining) {
    return declared <= remaining;
}

// How much of the buffer is left after `cursor` bytes have been consumed. Once
// the cursor is past the end there is nothing left, and saying so is the whole
// point -- a plain subtraction would wrap.
std::size_t remaining_of(std::size_t cursor) {
    return cursor < BUFFER ? BUFFER - cursor : 0;
}

std::size_t overrun(std::size_t declared, std::size_t remaining) {
    return declared > remaining ? declared - remaining : 0;
}
}  // namespace

int main() {
    // Five fields. The first three tile the buffer honestly; the last two
    // declare more than is left, which is what a malformed message looks like.
    const std::size_t declared[] = {4, 4, 4, 12, 20};
    const std::size_t n = sizeof(declared) / sizeof(declared[0]);

    std::printf("a %zu-byte buffer holding %zu length-prefixed fields\n\n",
                BUFFER, n);
    std::printf("%6s %9s %10s %11s %11s %9s\n", "field", "declared",
                "remaining", "by buffer", "by remain", "overrun");

    std::size_t cursor = 0;
    long long passed_buffer_only = 0;
    long long passed_both = 0;
    long long total_overrun = 0;
    for (std::size_t i = 0; i < n; ++i) {
        const std::size_t remaining = remaining_of(cursor);
        const bool by_buffer = fits_buffer(declared[i]);
        const bool by_remaining = fits_remaining(declared[i], remaining);
        const std::size_t over = overrun(declared[i], remaining);
        if (by_buffer) ++passed_buffer_only;
        if (by_buffer && by_remaining) ++passed_both;
        total_overrun += static_cast<long long>(over);
        std::printf("%6zu %9zu %10zu %11s %11s %9zu\n", i, declared[i], remaining,
                    by_buffer ? "accept" : "reject",
                    by_remaining ? "accept" : "reject", over);
        // Advance past this field, whether or not it was acceptable: the reader
        // that gets this wrong is the reader this block is about.
        cursor += PREFIX + declared[i];
    }

    std::printf("\nthe buffer-size check accepted %lld of the %zu fields\n",
                passed_buffer_only, n);
    std::printf("the remaining-bytes check accepted %lld\n", passed_both);
    std::printf("the buffer-size check alone would read %lld bytes past the end\n",
                total_overrun);
    std::printf("the two checks agree on every field: %s\n",
                passed_buffer_only == passed_both ? "yes" : "no");
    std::printf("the correct check is on the bytes that remain, not the buffer: %s\n",
                passed_buffer_only > passed_both && total_overrun > 0 ? "yes" : "no");
    std::printf("both variables are named `length` and only one is the bound: %s\n",
                passed_buffer_only != passed_both ? "yes" : "no");
}
```

```text
a 32-byte buffer holding 5 length-prefixed fields

 field  declared  remaining   by buffer   by remain   overrun
     0         4         32      accept      accept         0
     1         4         24      accept      accept         0
     2         4         16      accept      accept         0
     3        12          8      accept      reject         4
     4        20          0      accept      reject        20

the buffer-size check accepted 5 of the 5 fields
the remaining-bytes check accepted 3
the buffer-size check alone would read 24 bytes past the end
the two checks agree on every field: no
the correct check is on the bytes that remain, not the buffer: yes
both variables are named `length` and only one is the bound: yes
```

The buffer-size check accepted **5 of the 5 fields**; the remaining-bytes check
accepted **3**. The last two fields declare 12 bytes against 8 remaining and 20
bytes against 0 remaining, and the buffer-size check reads **24 bytes** past the
end of the data in total — all of it inside the buffer, which is why it is not a
crash.

The two fields that disagree are the two that declare more than is left, and the
reason the buffer-size check cannot see them is that it is asking about the
buffer, which is 32 bytes and has not changed. The bound a copy depends on is not
the size of the destination; it is the size of the source. That is the same
lesson as the earlier block, stated as a rule: the number you compare against is
the number the copy is bounded by, and if those two are different numbers the
check is decoration.

:::

:::solution Exercise 3

The fix for the wrapped multiplication is one call, and the question a reviewer
has to ask about it is whether it introduces a new failure while removing the old
one.

```cpp run
// The fix, and what it costs.
//
// The wrapped multiplication from the earlier block has a one-line fix:
// `__builtin_mul_overflow` asks whether the product fits rather than whether the
// result looks small. A check has two failure modes, though -- refusing
// something it should accept, and accepting something it should refuse -- and a
// fix that only moves the failure is not a fix.
//
// So this block counts both. Every count is classified by whether the product
// fits, and the refused ones are classified again by how many items the naive
// allocation would actually have had room for. The rows where the product fits
// and the check accepts are the second failure mode, and there are as many of
// those as there are honest requests -- including one at 2^61 - 1 items, which
// is absurd and still fits.
#include <cstddef>
#include <cstdio>
#include <limits>

namespace {
struct Item {
    char payload[8];
};
constexpr unsigned long long ITEM_BYTES = sizeof(Item);

// The naive calculation: the product, wrapped if it does not fit.
unsigned long long naive_bytes(unsigned long long count) {
    return count * ITEM_BYTES;
}

// How many items the naive allocation actually has room for.
unsigned long long naive_room(unsigned long long count) {
    return naive_bytes(count) / ITEM_BYTES;
}
}  // namespace

int main() {
    const unsigned long long cases[] = {
        0ULL,
        1ULL,
        16ULL,
        1ULL << 20,
        1ULL << 40,
        (1ULL << 61) - 1,
        1ULL << 61,
        (1ULL << 61) + 1,
        std::numeric_limits<unsigned long long>::max(),
    };
    const std::size_t n = sizeof(cases) / sizeof(cases[0]);

    std::printf("sizeof(Item) = %llu bytes; the product fits up to count = %llu\n\n",
                ITEM_BYTES,
                std::numeric_limits<unsigned long long>::max() / ITEM_BYTES);
    std::printf("%22s %21s %21s %9s\n", "count", "naive", "room for", "checked");

    long long overflowed = 0;
    long long accepted = 0;
    long long accepted_that_wrap = 0;
    long long shorted = 0;
    unsigned long long worst_shortfall = 0;
    unsigned long long largest_accepted = 0;
    for (std::size_t i = 0; i < n; ++i) {
        const unsigned long long count = cases[i];
        unsigned long long exact = 0;
        const bool wraps = __builtin_mul_overflow(count, ITEM_BYTES, &exact);
        const bool checked = !wraps;
        const unsigned long long room = naive_room(count);

        if (wraps) ++overflowed;
        if (checked) {
            ++accepted;
            if (count > largest_accepted) largest_accepted = count;
            if (wraps) ++accepted_that_wrap;
        } else if (room < count) {
            ++shorted;
            const unsigned long long gap = count - room;
            if (gap > worst_shortfall) worst_shortfall = gap;
        }

        std::printf("%22llu %21llu %21llu %9s\n", count, naive_bytes(count), room,
                    checked ? "accept" : "reject");
    }

    std::printf("\nthe multiplication overflowed in %lld of the %zu cases\n",
                overflowed, n);
    std::printf("the check accepted %lld and refused %lld\n", accepted,
                static_cast<long long>(n) - accepted);
    std::printf("the largest count it accepted is %llu items (2^61 - 1)\n",
                largest_accepted);
    std::printf("every accepted count has a product that fits: %s\n",
                accepted_that_wrap == 0 ? "yes" : "no");
    std::printf("of the refused ones, %lld would have been sized for fewer items "
                "than asked\n", shorted);
    std::printf("the worst shortfall is %llu items\n", worst_shortfall);
    std::printf("so the check refuses the wrap and keeps every fit: %s\n",
                accepted_that_wrap == 0 && shorted == overflowed ? "yes" : "no");
}
```

```text
sizeof(Item) = 8 bytes; the product fits up to count = 2305843009213693951

                 count                 naive              room for   checked
                     0                     0                     0    accept
                     1                     8                     1    accept
                    16                   128                    16    accept
               1048576               8388608               1048576    accept
         1099511627776         8796093022208         1099511627776    accept
   2305843009213693951  18446744073709551608   2305843009213693951    accept
   2305843009213693952                     0                     0    reject
   2305843009213693953                     8                     1    reject
  18446744073709551615  18446744073709551608   2305843009213693951    reject

the multiplication overflowed in 3 of the 9 cases
the check accepted 6 and refused 3
the largest count it accepted is 2305843009213693951 items (2^61 - 1)
every accepted count has a product that fits: yes
of the refused ones, 3 would have been sized for fewer items than asked
the worst shortfall is 16140901064495857664 items
so the check refuses the wrap and keeps every fit: yes
```

The multiplication overflowed in **3** of the 9 cases; the check accepted **6**
and refused **3**. The largest count it accepted is 2^61 − 1 items, which is
absurd and still fits — and accepting it is correct, because the check's job is
to refuse a product that does not fit, not to enforce a policy about what a
reasonable request is. Conflating those two is how a fix becomes a new bug.

The measurement that answers the reviewer's question is the pair of counts at the
bottom. Every accepted count has a product that fits, and all **3** of the
refused ones would have been sized for fewer items than asked, with a worst
shortfall of 16,140,901,064,495,857,664 items. So the check refuses exactly the
wrap and keeps every fit. That is what "the fix works" means, stated as two
numbers instead of as an assurance.

:::

:::solution Exercise 4

A list of candidates is closer to the real attack than a single guess, because
the attacker sends many and times each one.

```cpp run
// Constant time, verified against a list of candidates.
//
// The earlier block showed one guess at a time. This is the shape the attack
// actually takes: an attacker sends a list of guesses and times each one, and
// the one that takes longest shares the longest prefix. So the question a
// reviewer has to answer is not "does it use a constant-time compare" but "is
// the byte count the same across *these* inputs".
//
// The block answers it for six candidates: one correct, one that differs at the
// first byte, one at the last, one of the wrong length, and one unrelated. It
// checks that both comparisons still agree on the answer -- a fix that hid the
// timing but changed the verdict would be worse than the bug -- and it counts
// the total bytes, which is where the cost of the fix shows up.
#include <cstddef>
#include <cstdio>
#include <string>

namespace {
struct Outcome {
    bool equal;
    std::size_t bytes;
};

// Correct, and the byte count is a function of the input.
Outcome compare_early(const std::string& a, const std::string& b) {
    const std::size_t n = a.size() < b.size() ? a.size() : b.size();
    for (std::size_t i = 0; i < n; ++i) {
        if (a[i] != b[i]) return Outcome{false, i + 1};
    }
    return Outcome{a.size() == b.size(), n};
}

// Correct, and the byte count is not.
Outcome compare_constant(const std::string& a, const std::string& b) {
    if (a.size() != b.size()) return Outcome{false, 0};
    unsigned char difference = 0;
    for (std::size_t i = 0; i < a.size(); ++i) {
        difference = static_cast<unsigned char>(
            difference | static_cast<unsigned char>(a[i] ^ b[i]));
    }
    return Outcome{difference == 0, a.size()};
}
}  // namespace

int main() {
    const std::string secret = "s3ss10n-t0ken-42";

    struct Candidate {
        const char* label;
        std::string value;
    };
    const Candidate candidates[] = {
        {"correct", secret},
        {"differs at 0", "X3ss10n-t0ken-42"},
        {"differs at 8", "s3ss10n-X0ken-42"},
        {"differs at 15", "s3ss10n-t0ken-4X"},
        {"too short", "s3ss10n"},
        {"unrelated", "aaaaaaaaaaaaaaa"},
    };
    const std::size_t n = sizeof(candidates) / sizeof(candidates[0]);

    std::printf("verifying %zu candidates against a %zu-byte secret\n\n", n,
                secret.size());
    std::printf("%16s %9s %10s %9s %12s\n", "candidate", "early", "early bytes",
                "constant", "const bytes");

    long long early_total = 0;
    long long constant_total = 0;
    long long answers_agree = 0;
    long long early_min = 1 << 20;
    long long early_max = 0;
    long long constant_min = 1 << 20;
    long long constant_max = 0;
    for (std::size_t i = 0; i < n; ++i) {
        const Outcome e = compare_early(secret, candidates[i].value);
        const Outcome c = compare_constant(secret, candidates[i].value);
        if (e.equal == c.equal) ++answers_agree;
        early_total += static_cast<long long>(e.bytes);
        constant_total += static_cast<long long>(c.bytes);
        if (static_cast<long long>(e.bytes) < early_min)
            early_min = static_cast<long long>(e.bytes);
        if (static_cast<long long>(e.bytes) > early_max)
            early_max = static_cast<long long>(e.bytes);
        if (static_cast<long long>(c.bytes) < constant_min)
            constant_min = static_cast<long long>(c.bytes);
        if (static_cast<long long>(c.bytes) > constant_max)
            constant_max = static_cast<long long>(c.bytes);
        std::printf("%16s %9s %10zu %9s %12zu\n", candidates[i].label,
                    e.equal ? "yes" : "no", e.bytes, c.equal ? "yes" : "no",
                    c.bytes);
    }

    std::printf("\nthe two comparisons agree on every candidate: %lld of %zu\n",
                answers_agree, n);
    std::printf("the early-exit byte count ranges from %lld to %lld\n", early_min,
                early_max);
    std::printf("the constant-time byte count ranges from %lld to %lld\n",
                constant_min, constant_max);
    std::printf("the early-exit spread is what the attacker reads: %lld bytes\n",
                early_max - early_min);
    std::printf("only the correct answer was accepted: %s\n",
                compare_early(secret, secret).equal ? "yes" : "no");
    std::printf("the constant-time comparison cost more bytes in total: %s\n",
                constant_total > early_total ? "yes" : "no");
    std::printf("total bytes: early %lld, constant %lld\n", early_total,
                constant_total);
}
```

```text
verifying 6 candidates against a 16-byte secret

       candidate     early early bytes  constant  const bytes
         correct       yes         16       yes           16
    differs at 0        no          1        no           16
    differs at 8        no          9        no           16
   differs at 15        no         16        no           16
       too short        no          7        no            0
       unrelated        no          1        no            0

the two comparisons agree on every candidate: 6 of 6
the early-exit byte count ranges from 1 to 16
the constant-time byte count ranges from 0 to 16
the early-exit spread is what the attacker reads: 15 bytes
only the correct answer was accepted: yes
the constant-time comparison cost more bytes in total: yes
total bytes: early 50, constant 64
```

The two comparisons agree on all **6** candidates, which is the first thing to
check: a fix that hid the timing and changed the verdict would be worse than the
bug it replaced. The early-exit count ranges from **1** to **16**, a spread of
**15** bytes, and that spread is what the attacker reads. The constant-time count
is 16 for every candidate of the right length and 0 for the two of the wrong
length — the same length leak the earlier block reported, and reported here
again on purpose.

The cost is at the bottom: **50** bytes for the early comparison against **64**
for the constant-time one, over the same six candidates. That is the price of the
property, and it is not zero. A reviewer who is told that constant-time
comparison is free will not budget for it, and the place it gets removed to save
a few nanoseconds is a comparison of a secret.

:::
