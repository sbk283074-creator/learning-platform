---
chapter: 69
part: 12
title: Where to Go Next
summary: The closing chapter — the one idea that ran through all sixty-nine that came before it, the last measurement in the book (a framed parser with and without its four checks, five streams, and the 4000 bytes the unguarded walk travels past the end), an honest account of what this book does not cover, and a set of directions that are specific enough to start on.
minutes: 60
tags: [closing, measurement, next-steps, concurrency, testing, fuzzing, tooling, reading-code, scope]
---

This is the last chapter, and it is not a lesson. Everything that needed to be
taught has been taught. What is left is a map of where you have been, an honest
account of what is not on it, and some directions that are specific enough to
start on rather than encouraging enough to nod at.

## The one idea

Sixty-nine chapters before this one, twelve parts, and a great many programs — and
if you remember one thing, it should be this: **every claim in this book is a
measurement.**

Not "this is faster". Not "this is safer". Not "this is the idiomatic way". In
each case there is a program, a run, and a number that came out of it. Where the
number was surprising, the chapter says so. Where the measurement contradicted
the sentence that had been written before it, the sentence was rewritten and the
contradiction was recorded, because the number is the fact and the sentence is a
claim about the fact.

The strongest version of this is a rule about *what kind of number* is allowed.
A count is reproducible. A duration is not. That is why the last five chapters
print no clocks at all: not a millisecond, not a rate, not a percentage of
wall-clock time. A cache-miss count is the same on your laptop and on a server
in another country. A duration is the same on neither, and a book whose numbers
change when the reader runs them is a book that has stopped being evidence.

That is a harder discipline than it sounds, because a duration is usually the
number you *want*. "This made it three times faster" is the sentence that earns
the paragraph. The count you can actually defend is "the instruction count fell
from 5,540 to 847" or "the archive was read by the linker, which the convention
says it must not be" — and both of those were measured in this book, and one of
them contradicted the explanation the chapter had been written to give.

So the habit to take away is not "benchmark your code". It is narrower and more
useful than that: when you make a claim about a program, ask what observation
would make it false, then go and make that observation. If the answer is "a
duration on my machine", you have not found an observation — you have found a
number that will be wrong tomorrow.

## The last measurement

Part XI was about programs that take input from outside, and the four checks
worth applying to anything that arrives from a network. Here is all of it in one
program.

A framed stream arrives: a type byte, a two-byte length, then that many bytes of
payload. Two parsers read it. The first believes every header. The second
applies four checks — the type names a handler that exists, the payload the
header promises is payload that arrived, the stream carries no more frames than
the service agreed to serve, and no more payload than it agreed to carry — and
stops the stream at the first one that fails.

Five streams, each built to trip a different check.

```cpp run
// Chapter 69 -- capstone/hardened.cpp
//
// The last measurement in the book is the whole of Part XI in one program.
//
// A framed stream arrives: a type byte, a two-byte length, then that many bytes
// of payload. Two parsers read it. One believes every header; the other applies
// the four checks the security part argued for, and stops the stream at the
// first one that fails -- which is what a real service does when a client
// exceeds its allowance.
//
// Five streams, each built to trip a different check. Neither parser is timed,
// and the streams are fixed, so the counts are the same on every machine.
#include <cstddef>
#include <cstdint>
#include <cstdio>
#include <vector>

namespace {

constexpr unsigned DEFINED = 4;          // the types that have a handler
constexpr std::size_t FRAME_CAP = 32;    // how many frames one stream may carry
constexpr std::size_t BYTE_CAP = 4096;   // how many payload bytes in total

struct Rng {
    std::uint64_t s;
    explicit Rng(std::uint64_t seed) : s(seed) {}
    std::uint64_t next() {
        s ^= s >> 12;
        s ^= s << 25;
        s ^= s >> 27;
        return s * 2685821657736338717ULL;
    }
};

struct Report {
    std::size_t accepted = 0;
    std::size_t type_bad = 0;
    std::size_t length_past = 0;
    std::size_t frame_budget = 0;
    std::size_t byte_budget = 0;
    std::size_t past_the_end = 0;
};

const char* stopped_by(const Report& r) {
    if (r.type_bad) return "type not in the table";
    if (r.length_past) return "length past the end";
    if (r.frame_budget) return "frame budget";
    if (r.byte_budget) return "byte budget";
    return "the end of the stream";
}

// Every header is believed. The parser advances by three plus the declared
// length, and the declared length is a number the sender chose.
Report parse_unguarded(const std::vector<unsigned char>& s) {
    Report r;
    std::size_t i = 0;
    while (i + 3 <= s.size()) {
        const std::size_t len = (static_cast<std::size_t>(s[i + 1]) << 8) | s[i + 2];
        ++r.accepted;
        const std::size_t next = i + 3 + len;
        if (next > s.size()) r.past_the_end += next - s.size();
        i = next;
    }
    return r;
}

// The same walk with four checks. The first one that fails stops the stream.
Report parse_checked(const std::vector<unsigned char>& s) {
    Report r;
    std::size_t i = 0;
    std::size_t payload = 0;
    std::size_t frames = 0;

    while (i + 3 <= s.size()) {
        const unsigned type = s[i];
        const std::size_t len = (static_cast<std::size_t>(s[i + 1]) << 8) | s[i + 2];
        const std::size_t remaining = s.size() - i - 3;

        if (type >= DEFINED) {          // (1) the type names a handler
            ++r.type_bad;
            return r;
        }
        if (len > remaining) {          // (2) the payload arrived
            ++r.length_past;
            return r;
        }
        if (frames >= FRAME_CAP) {      // (3) the frame allowance
            ++r.frame_budget;
            return r;
        }
        if (payload + len > BYTE_CAP) { // (4) the payload allowance
            ++r.byte_budget;
            return r;
        }

        ++r.accepted;
        ++frames;
        payload += len;
        i += 3 + len;
    }
    return r;
}

void push_frame(std::vector<unsigned char>& s, unsigned type, std::size_t len,
                bool payload, Rng& rng) {
    s.push_back(static_cast<unsigned char>(type));
    s.push_back(static_cast<unsigned char>((len >> 8) & 0xFF));
    s.push_back(static_cast<unsigned char>(len & 0xFF));
    if (payload) {
        for (std::size_t k = 0; k < len; ++k) {
            s.push_back(static_cast<unsigned char>(rng.next() & 0xFFu));
        }
    }
}

std::vector<unsigned char> stream_well_formed() {
    Rng rng(0x1111ULL);
    std::vector<unsigned char> s;
    for (unsigned f = 0; f < 24; ++f) push_frame(s, f % DEFINED, 8, true, rng);
    return s;
}

std::vector<unsigned char> stream_bad_type() {
    Rng rng(0x2222ULL);
    std::vector<unsigned char> s;
    for (unsigned f = 0; f < 6; ++f) push_frame(s, f % DEFINED, 8, true, rng);
    push_frame(s, 7, 8, true, rng);              // type 7 has no handler
    for (unsigned f = 0; f < 4; ++f) push_frame(s, f % DEFINED, 8, true, rng);
    return s;
}

std::vector<unsigned char> stream_short_payload() {
    Rng rng(0x3333ULL);
    std::vector<unsigned char> s;
    for (unsigned f = 0; f < 7; ++f) push_frame(s, f % DEFINED, 8, true, rng);
    push_frame(s, 0, 4000, false, rng);          // declares 4000, carries none
    return s;
}

std::vector<unsigned char> stream_too_many() {
    Rng rng(0x4444ULL);
    std::vector<unsigned char> s;
    for (unsigned f = 0; f < 40; ++f) push_frame(s, f % DEFINED, 4, true, rng);
    return s;
}

std::vector<unsigned char> stream_too_much() {
    Rng rng(0x5555ULL);
    std::vector<unsigned char> s;
    for (unsigned f = 0; f < 20; ++f) push_frame(s, f % DEFINED, 300, true, rng);
    return s;
}

struct Row {
    const char* name;
    std::vector<unsigned char> bytes;
};

}  // namespace

int main() {
    const std::vector<Row> rows = {
        {"well-formed", stream_well_formed()},
        {"a type with no handler", stream_bad_type()},
        {"a length longer than the payload", stream_short_payload()},
        {"more frames than the allowance", stream_too_many()},
        {"more payload than the allowance", stream_too_much()},
    };

    std::printf("guarded: the first check that fails stops the stream\n\n");
    std::printf("%-34s %8s   %s\n", "stream", "accepted", "stopped by");
    for (const Row& row : rows) {
        const Report r = parse_checked(row.bytes);
        std::printf("%-34s %8zu   %s\n", row.name, r.accepted, stopped_by(r));
    }

    std::printf("\nunguarded: every header is believed\n\n");
    std::printf("%-34s %8s   %s\n", "stream", "accepted", "bytes past the end");
    for (const Row& row : rows) {
        const Report r = parse_unguarded(row.bytes);
        std::printf("%-34s %8zu   %zu\n", row.name, r.accepted, r.past_the_end);
    }
    return 0;
}
```

```text
guarded: the first check that fails stops the stream

stream                             accepted   stopped by
well-formed                              24   the end of the stream
a type with no handler                    6   type not in the table
a length longer than the payload          7   length past the end
more frames than the allowance           32   frame budget
more payload than the allowance          13   byte budget

unguarded: every header is believed

stream                             accepted   bytes past the end
well-formed                              24   0
a type with no handler                   11   0
a length longer than the payload          8   4000
more frames than the allowance           40   0
more payload than the allowance          20   0
```

Read the two tables together, row by row, because the difference between them is
the entire argument of Part XI.

On the well-formed stream the two parsers are identical: 24 frames, nothing
refused, nothing past the end. The checks cost the correct input nothing at all.
That is the first thing to notice, and it is the answer to the objection that
hardening is a tax on the honest case.

The second row is a stream with one frame whose type has no handler. The guarded
parser accepted 6 frames and stopped. The unguarded parser accepted 11 — because
it does not know what a type is, so the byte that should have ended the stream
became part of the next header's arithmetic. Both parsers read the same bytes and
disagree about how many frames were in the stream.

The third row is the one that matters most. A frame declares 4,000 bytes of
payload and carries none. The guarded parser refused it after 7 frames. The
unguarded parser accepted 8 and then advanced its cursor 4,000 bytes past the end
of a stream that was never that long. Nothing was read at that address in this
program, because the walk only counts. In a program that had read it, that number
would have been the size of the overrun.

The last two rows are the budgets. Forty small frames exceed a frame allowance of
32; twenty frames of 300 bytes exceed a payload allowance of 4,096 at the 14th
frame, which is why the guarded parser accepted 13. Both budgets are the same
kind of check — a policy about how much work the service agreed to do — and both
exist because the alternative is letting the client decide.

That is the whole of it: four comparisons, a stop instead of a continue, and the
difference between a stream that was parsed and a stream that was obeyed.

## What is not in this book

A book that does not say what it left out is a book that implies it left nothing
out. Here is the list, and it is not short.

**Modern C++ beyond C++17.** The book is written to C++17, deliberately, because
it is the last version you can hold in your head and the first one where the
standard library is complete enough that the interesting questions are about your
code rather than about the library's gaps. Coroutines, modules, ranges, concepts,
and the three-way comparison operator are all real and all useful, and none of
them is taught here. When you meet them, the parts of this book that will help
are the ones about what the compiler does with your code, not the ones about
syntax.

**Concurrency beyond the basics.** There are chapters on threads, on the memory
model's simplest guarantees, and on a thread pool under load. What is not here is
the hard part: the happens-before relation in full, relaxed atomics, lock-free
data structures, and the reason a correct-looking lock-free queue is usually
wrong. That material needs its own book, and it is the part of C++ where
experience is least substitutable.

**Everything outside a program.** No GUI toolkit, no graphics API, no GPU, no
embedded target, no mobile platform, no game engine. The two capstones are a
service and a game, and both are deliberately small enough to read in one
sitting. A real game engine is a different subject.

**Third-party libraries.** The book uses the standard library and nothing else.
That is a teaching decision — a dependency is a thing you did not write, and
learning to debug what you did not write is a separate skill — and it is not a
recommendation. In real work you will use libraries, and choosing them well is
itself a skill this book does not cover.

**Formal methods.** Nothing here proves a program correct. The closest the book
comes is a property-based test and a sanitizer, both of which find counterexamples
rather than establish theorems. Proof assistants, model checkers, and refinement
calculi are real tools with real uses, and they are not in this book.

**Performance beyond the cache and the count.** There is a chapter on the memory
hierarchy, one on profiling, and two on measuring a service. What is not here is
the last twenty per cent: vectorisation by hand, memory-mapped I/O at scale,
NUMA, and the tuning of a specific allocator. Those are the subjects you learn
when you have a workload that needs them, and learning them earlier does not
help.

## Where to go next

Directions, in the order that they tend to pay off.

**Finish something.** The single highest-value thing you can do after a book like
this is to take one of the capstones, break it in a way that matters to you, and
ship it. Not polish it — *finish* it. A program that runs and has one real user
will teach you more than the next three chapters would, because the problems it
puts in front of you are the ones you did not anticipate, and the ones you did
not anticipate are the ones this book cannot prepare you for.

**Read code that is older than you are.** Pick one small, complete, well-regarded
C or C++ program and read all of it. Not a framework — a program. There is a
particular kind of education in seeing how someone solved a problem in 1985 with
a tenth of the language, and the constraints they worked under are often the ones
you are working under without knowing it.

**Learn a second language properly, not a third one casually.** Rust is the
obvious next step from here, because it makes the memory questions this book
taught you into compile errors, and the experience of having the compiler refuse
a program you believe is correct is worth having once. Go is worth it for the
opposite reason: it makes the concurrency questions look easy and you will spend
a week finding out where the difficulty went. Python is worth it because you
will use it for the glue either way.

**Learn the memory model, slowly.** If you are going to keep writing C++ that
uses threads, this is the part where a plausible mental model will eventually
produce a program that works on your machine and fails on someone else's. Read
the standard's chapter on the memory model once a year. It will mean something
different each time.

**Put the sanitizers in CI.** Every program in this book was checked with
`-fsanitize=address,undefined` before it was written down. That is a habit, not a
technique: two flags, run on every commit, and the class of bug they catch stops
reaching production. Add a fuzzer for anything that parses input from outside,
and note what the last chapter measured — a bug behind two magic bytes took
76,257 inputs to find, which is why the fuzzer needs to start from a valid input
rather than from nothing.

**Profile a real workload.** Everything in this book about performance is
measured on programs written for the purpose. Take something you actually run,
put `perf` or Instruments on it, and find out whether the hot function is the one
you would have guessed. It usually is not, and the experience of being wrong
about that is the one that makes the lesson stick.

**Write down what you measure.** A result you did not record is a result you will
re-derive, badly, in six months. This is the least glamorous advice in the
chapter and the one with the highest return.

:::warning The thing that will not change

Every technique in this book is a technique for asking a question. None of them
is a technique for knowing the answer. The compiler will optimise your loop away
and tell you it got faster; the benchmark will report a number that measures your
laptop's thermal state; the test will pass because it only tested the case you
already knew worked; the sanitizer will stay silent because the bug needs an
input you did not think of.

In every one of those cases the tool did exactly what it was asked to do. The
failure was in the asking. Which is why the last chapter of a book about
measurement is not a summary of the measurements — it is a warning that the
number you have is only ever as good as the question you asked to get it.

:::

## Key takeaways

- **A count is reproducible; a duration is not.** This is why the last five
  chapters print no clocks. A cache-miss count is the same everywhere; a
  wall-clock number is the same nowhere, and a book whose numbers change when the
  reader runs them has stopped being evidence.
- **When you make a claim about a program, name the observation that would make
  it false — then make it.** If the answer is "a duration on my machine", you have
  not found an observation. Where a chapter's prose contradicted its own table,
  the table won and the prose was rewritten — that happened more than once in
  this book, and each time it is recorded.
- **Hardening costs the honest case nothing.** On the well-formed stream the
  guarded parser and the unguarded one accepted the same 24 frames. The four
  checks exist for the other four streams, and they were refusals rather than
  slowdowns.
- **A parser that believes its input is not parsing, it is obeying.** The
  unguarded walk accepted 8 frames of a stream that had 8, and advanced 4,000
  bytes past the end because a header said so. Both parsers read the same bytes;
  only one of them decided what they meant.
- **A budget is a policy, and the alternative is letting the client set it.** The
  frame allowance and the payload allowance are the only two checks in the
  capstone that are about the service rather than about the data, and they are
  what stops a request from becoming an amount of work the service did not agree
  to do.
- **A tool that answers the wrong question answers confidently.** The static
  analyzer said nothing about a defect the sanitizer named in one line; the
  `_FORTIFY_SOURCE` flag was accepted and changed nothing. Neither tool failed.
  The question did.
- **Finish a thing.** The next real step after this book is not another book. It
  is a program you complete, with a user who is not you, and a bug you did not
  anticipate — because that is the only source of problems this book has not
  already chosen for you.
