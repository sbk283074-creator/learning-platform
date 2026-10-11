---
chapter: 68
part: 11
title: Hardening Real Programs
summary: A byte from the wire used as an index, depth as a resource the sender controls, a name that leaves the directory through a symbolic link, a command that is a string instead of an argument list, the window between a check and its use, a 16-bit tag that cannot tell 4032 edits apart, a fuzzer that needs 3 inputs for a shallow bug and 76257 for the same bug behind two magic bytes, and the mitigations measured rather than assumed — a stack protector that aborts without a word, a sanitizer that names the defect, an analyzer that says nothing, and a _FORTIFY_SOURCE that emits no checked call at all.
minutes: 120
tags: [security, hardening, input-validation, path-traversal, injection, toctou, fuzzing, static-analysis, sanitizers, fortify-source, stack-protector, integrity, allowlist, canonicalisation]
---

Chapter 67 was about what goes wrong inside one program. A byte written past a
buffer, a pointer used after it was freed, a comparison that stops early — each
one is a defect you could find by reading the code and asking what the machine
does next.

This chapter is about the other half of the problem. Every defect in it needs a
*second* participant: someone who chooses the input. That changes the question.
"Does this code work" becomes "what can this code be made to do", and the answer
is no longer a property of the code alone. It is a property of the code and the
imagination of whoever is on the other end of the socket.

The word for a defect with that second participant is a vulnerability, and the
work of removing them is hardening. What follows is ten of them, each reduced to
a program you can run, and each measured with a count rather than an opinion.
There is no clock anywhere in this chapter. The one duration a reader might
expect — how long a fuzzer ran — is deliberately absent, because it would be
wrong on the next machine; the fuzzer reports how many *inputs* it took instead.

## A byte from the wire is not a value you chose

A tag arrives as one byte. It is natural to read it as a number and let the
number decide what happens next, because deciding what happens next is what a
tag is for. The trouble is that the number was chosen by the sender and the code
that consumes it was written by you, for the values you had in mind.

Four handlers are defined. One byte can carry 256 tags. Nothing in the program
below is wrong except the missing check, and the counts say exactly what that
costs.

```cpp run
// Chapter 68 -- parse/tag.cpp
//
// A message type arrives as a single byte. Four values are defined. The bug is
// not that the parser can read the byte; it is that the byte is allowed to
// decide, on its own, which code runs.
//
// This block counts the decisions. The read that makes the wrong decision
// dangerous is `pitfall/tag.cpp`, which the sanitizer catches.
#include <cstddef>
#include <cstdio>

namespace {

constexpr std::size_t DEFINED = 4;      // PING, PONG, DATA, BYE
constexpr std::size_t REACHABLE = 256;  // every value one byte can carry

const char* const TABLE[DEFINED] = {"PING", "PONG", "DATA", "BYE"};

}  // namespace

int main() {
    std::size_t unchecked_accepted = 0;
    std::size_t checked_accepted = 0;
    std::size_t checked_refused = 0;

    for (std::size_t tag = 0; tag < REACHABLE; ++tag) {
        // (a) The tag is used exactly as it arrived.
        ++unchecked_accepted;

        // (b) The tag is checked against the table before it is used.
        if (tag < DEFINED) {
            ++checked_accepted;
            (void)TABLE[tag];
        } else {
            ++checked_refused;
        }
    }

    const std::size_t entry = sizeof(const char*);
    const std::size_t table_bytes = DEFINED * entry;
    const std::size_t entries_past = (REACHABLE - 1) - (DEFINED - 1);
    const std::size_t bytes_past = entries_past * entry;

    std::printf("the table holds %zu handlers and is %zu bytes\n", DEFINED, table_bytes);
    std::printf("one byte carries %zu distinct tags\n\n", REACHABLE);
    std::printf("%-20s %9s %9s\n", "", "accepted", "refused");
    std::printf("%-20s %9zu %9zu\n", "tag used unchecked", unchecked_accepted, std::size_t{0});
    std::printf("%-20s %9zu %9zu\n", "tag range-checked", checked_accepted, checked_refused);
    std::printf("\n");
    std::printf("the highest tag names entry %zu of a %zu-entry table:\n",
                REACHABLE - 1, DEFINED);
    std::printf("%zu entries past the end, %zu bytes past the end\n",
                entries_past, bytes_past);
    return 0;
}
```

```text
the table holds 4 handlers and is 32 bytes
one byte carries 256 distinct tags

                      accepted   refused
tag used unchecked         256         0
tag range-checked            4       252

the highest tag names entry 255 of a 4-entry table:
252 entries past the end, 2016 bytes past the end
```

Four of the 256 tags name a handler that exists. Used as it arrived, all 256 are
accepted, because there is no code that could refuse one. Range-checked, four are
accepted and 252 are refused — and the 252 are not a nuisance to be tolerated,
they are the *whole* set of values that would have reached a handler that does
not exist.

The last two lines are the part that matters. Entry 255 of a four-entry table is
252 entries past the end, which is 2,016 bytes on this machine, where a pointer
is eight bytes wide. That number is not a hint about what might happen. It is the
distance the program would travel if the byte were used as an index.

Using it as an index is what the sanitizer is for, and it is worth seeing what
that looks like once:

```cpp run-san-catch
// Chapter 68 -- pitfall/tag.cpp
//
// The same table, on the heap, sized to the handlers that exist. The tag is the
// one the network delivered, and nothing checks it.
#include <cstddef>
#include <cstdio>

int main() {
    constexpr std::size_t DEFINED = 4;
    const char** table = new const char*[DEFINED];
    table[0] = "PING";
    table[1] = "PONG";
    table[2] = "DATA";
    table[3] = "BYE";

    // A byte off the wire. Nothing in this program chose it.
    volatile unsigned int raw = 255;
    const std::size_t tag = raw;

    const char* handler = table[tag];
    std::printf("tag %zu dispatches to %s\n", tag, handler);

    delete[] table;
    return 0;
}
```

```text
ERROR: AddressSanitizer: heap-buffer-overflow on address
```

The program reads `table[tag]` with a tag of 255 and the sanitizer names the
defect in one line. The fix is not the sanitizer, and it is not a bigger table.
It is a range check between the byte and the use — the check whose absence the
first table counted.

## Depth is a resource the sender controls

The first defect was about a value. This one is about a *shape*.

A parser that recurses once per open bracket uses one stack frame for each `[`
it sees. Nothing about that is wrong: recursion is the natural way to parse a
nested grammar. But it means the input, and not the program, decides how much
stack the parse will use, and the input is the sender's choice.

```cpp run
// Chapter 68 -- parse/nesting.cpp
//
// The input is a run of `[` followed by the same number of `]`. A recursive
// descent parser uses one stack frame per open bracket, so the *depth* of the
// input -- which the sender chooses -- sets how much stack the parser uses.
//
// The block measures the exchange rate: bytes sent in, frames used up.
#include <cstddef>
#include <cstdio>
#include <string>

namespace {

constexpr std::size_t CAP = 256;

// Index just past the group starting at `i`, or npos if malformed.
// `frames` counts every call that got past the first check.
std::size_t parse(const std::string& in, std::size_t i, std::size_t& frames) {
    if (i >= in.size() || in[i] != '[') return std::string::npos;
    if (frames >= CAP) return std::string::npos;  // the cap, and nothing else
    ++frames;
    std::size_t j = i + 1;
    while (j < in.size() && in[j] == '[') {
        j = parse(in, j, frames);
        if (j == std::string::npos) return std::string::npos;
    }
    if (j >= in.size() || in[j] != ']') return std::string::npos;
    return j + 1;
}

std::string nested(std::size_t depth) {
    std::string s;
    s.append(depth, '[');
    s.append(depth, ']');
    return s;
}

}  // namespace

int main() {
    const std::size_t depths[] = {1, 10, 100, 256, 257, 1024, 65536};

    std::printf("cap: %zu frames\n\n", CAP);
    std::printf("%12s %12s %10s   %s\n", "depth asked", "bytes sent", "frames used", "verdict");
    for (std::size_t d : depths) {
        const std::string in = nested(d);
        std::size_t frames = 0;
        const std::size_t end = parse(in, 0, frames);
        const bool whole = (end == in.size());
        std::printf("%12zu %12zu %10zu   %s\n", d, in.size(), frames,
                    whole ? "accepted" : "refused");
    }

    std::printf("\nframes used equals the number of '[' in the input\n");
    return 0;
}
```

```text
cap: 256 frames

 depth asked   bytes sent frames used   verdict
           1            2          1   accepted
          10           20         10   accepted
         100          200        100   accepted
         256          512        256   accepted
         257          514        256   refused
        1024         2048        256   refused
       65536       131072        256   refused

frames used equals the number of '[' in the input
```

The exchange rate is exact: the frames used equal the number of `[` in the
input, up to the cap. At a depth of 256 the parse still succeeds. At 257 it does
not, and the reason is not that the input is malformed — it is that the cap
refused to go further. Below the cap the two columns move together; above it the
frames column stops and the verdict flips.

What the cap is protecting is not visible in that table, because the table only
ever goes as far as the cap allows. Removing the cap is what shows it:

```cpp run-abort
// Chapter 68 -- pitfall/deep.cpp
//
// The same parser with the cap removed, driven by an input the sender chose.
// Nothing here is a memory bug in the usual sense: every index is in range,
// every read is legal. The resource that runs out is the stack.
#include <cstddef>
#include <cstdio>
#include <string>

namespace {

long depth_of(const std::string& in, std::size_t i) {
    if (i >= in.size() || in[i] != '[') return 0;
    return 1 + depth_of(in, i + 1);
}

}  // namespace

int main() {
    const std::size_t depth = 20000000;
    std::fprintf(stderr, "recursing once per byte of input, with no cap\n");
    std::fflush(stderr);
    const std::string in(depth, '[');
    std::printf("depth %ld\n", depth_of(in, 0));
    return 0;
}
```

```text
recursing once per byte of input, with no cap
```

Every index in that program is in range and every read is legal. There is no
buffer to overflow and no pointer to free twice. The resource that runs out is
the stack, and the input chose the depth. This is the shape of a class of
attacks that has nothing to do with memory safety in the narrow sense: a
decompression bomb, a deeply nested JSON document, a regular expression with
nested quantifiers. In each case the attacker sends a few bytes and the program
does the rest.

The defence is the same in every case, and it is a cap. A cap is a policy — how
deep is deep enough — and it belongs in the program, not in the hope that the
input will be reasonable.

## A name that leaves the directory

A file server has a base directory. The client sends a name. The server joins
them and opens the result. The only question worth asking is whether the thing
it opens is still inside the base, and there are two ways to answer it.

The first normalises the name as text and checks the prefix. The second asks the
filesystem where the name actually points. They agree on everything except the
case that matters.

```cpp run
// Chapter 68 -- path/join.cpp
//
// The base directory is one the server chose. Every name below is one the
// client chose. A containment check has to answer one question -- is the thing
// I am about to touch still inside the base? -- and there are two ways to
// answer it, only one of which survives a symbolic link.
#include <cstdio>
#include <filesystem>
#include <fstream>
#include <string>
#include <system_error>
#include <vector>

namespace fs = std::filesystem;

namespace {

// True when `p` is `base` itself or sits underneath it. Compared as text, so
// both callers must hand in paths that are already in the same form -- the two
// checks below are careful to compare like with like.
bool inside(const fs::path& base, const fs::path& p) {
    const std::string b = base.string();
    const std::string s = p.string();
    if (s.size() < b.size()) return false;
    if (s.compare(0, b.size(), b) != 0) return false;
    if (s.size() == b.size()) return true;
    return s[b.size()] == '/';
}

}  // namespace

int main() {
    const fs::path base = "sandbox/data";
    const fs::path outside = "sandbox/outside";
    fs::create_directories(base / "sub");
    fs::create_directories(outside);
    { std::ofstream(base / "safe.txt") << "ok\n"; }
    { std::ofstream(outside / "secret.txt") << "secret\n"; }

    // The one thing a lexical check cannot see: a link inside the base that
    // points out of it.
    std::error_code ec;
    fs::remove(base / "link", ec);
    fs::create_directory_symlink(fs::absolute(outside), base / "link", ec);

    // The canonical check compares absolute to absolute; the lexical check
    // compares relative to relative. Mixing the two forms would answer "no" to
    // every name and look like a very strict check.
    const fs::path base_abs = fs::weakly_canonical(base, ec);

    const std::vector<std::string> names = {
        "safe.txt",
        "sub/../safe.txt",
        "../../etc/passwd",
        "a/../../../etc/passwd",
        "..",
        "/etc/passwd",
        "sub/../../etc/passwd",
        "link/secret.txt",
        "sub/../link/secret.txt",
        "./link/secret.txt",
    };

    std::size_t lexical_accept = 0;
    std::size_t canonical_accept = 0;
    std::size_t only_lexical = 0;

    std::printf("%-26s %10s %11s\n", "name", "lexical", "canonical");
    for (const std::string& name : names) {
        const bool lex = inside(base, (base / name).lexically_normal());
        std::error_code e2;
        const fs::path canon = fs::weakly_canonical(base / name, e2);
        const bool can = !e2 && inside(base_abs, canon);
        if (lex) ++lexical_accept;
        if (can) ++canonical_accept;
        if (lex && !can) ++only_lexical;
        std::printf("%-26s %10s %11s\n", name.c_str(), lex ? "inside" : "outside",
                    can ? "inside" : "outside");
    }

    std::printf("\n");
    std::printf("names tried                                        %zu\n", names.size());
    std::printf("the lexical check accepted                         %zu\n", lexical_accept);
    std::printf("the canonical check accepted                       %zu\n", canonical_accept);
    std::printf("accepted by the lexical check, outside by the canonical %zu\n",
                only_lexical);
    return 0;
}
```

```text
name                          lexical   canonical
safe.txt                       inside      inside
sub/../safe.txt                inside      inside
../../etc/passwd              outside     outside
a/../../../etc/passwd         outside     outside
..                            outside     outside
/etc/passwd                   outside     outside
sub/../../etc/passwd          outside     outside
link/secret.txt                inside     outside
sub/../link/secret.txt         inside     outside
./link/secret.txt              inside     outside

names tried                                        10
the lexical check accepted                         5
the canonical check accepted                       2
accepted by the lexical check, outside by the canonical 3
```

Ten names, and the two columns disagree about three of them. The lexical check
accepted five names; the canonical check accepted two. The three in between are
the `link` names, and `link` is a symbolic link inside the base that points
outside it.

That is the whole difficulty. A lexical check compares strings, and `sandbox/data/link/secret.txt`
is a string that starts with `sandbox/data/`. Every character of it is correct.
It is also, when the filesystem is asked, a different file entirely.

The canonical check is not cleverer — it is asking a different question. It
resolves the link, then checks the prefix of the *result*, and the result does
not start with the base. The five `..` names are refused by both, which is why
the first column is not useless; it is simply not sufficient, and the three rows
where it is wrong are the ones an attacker would use.

Notice what the fix costs. Canonicalisation touches the filesystem, so it cannot
be done before the base exists, and it can fail. A real implementation has to
decide what to do when it does — refuse, which is what the table shows. The
tempting alternative, checking the string, has no failure mode at all and is
wrong three times out of ten.

## A command is an argument list, not a string

The next defect is one sentence long: a name from the client is put into a
command. Whether that is a bug depends entirely on *how* it is put in.

A shell does not receive a command. It receives text, and it reads that text
looking for the boundaries of words and the characters that mean something. A
name that is concatenated into that text is read the same way the rest of the
text is, which means the client gets to write part of the program.

```cpp run
// Chapter 68 -- inject/argv.cpp
//
// The same nine client-supplied names, put into a command two ways. In the
// first the name is *text* the shell reads; in the second it is an *argument*
// the shell never parses. The count is how many names change what runs.
//
// The command is `echo`, and every injected command is another `echo`, so
// nothing here touches the machine it runs on.
#include <cstdio>
#include <string>
#include <sys/wait.h>
#include <unistd.h>
#include <vector>

namespace {

// Run an argv with no shell in the way, and collect stdout.
std::string run(const std::vector<std::string>& argv) {
    int fds[2];
    if (pipe(fds) != 0) return {};
    const pid_t pid = fork();
    if (pid == 0) {
        if (dup2(fds[1], STDOUT_FILENO) < 0) _exit(126);
        close(fds[0]);
        close(fds[1]);
        std::vector<char*> a;
        a.reserve(argv.size() + 1);
        for (const std::string& s : argv) a.push_back(const_cast<char*>(s.c_str()));
        a.push_back(nullptr);
        execvp(a[0], a.data());
        _exit(127);
    }
    close(fds[1]);
    std::string out;
    char buf[256];
    ssize_t n = 0;
    while ((n = read(fds[0], buf, sizeof buf)) > 0) {
        out.append(buf, static_cast<std::size_t>(n));
    }
    close(fds[0]);
    int status = 0;
    waitpid(pid, &status, 0);
    return out;
}

std::size_t lines(const std::string& s) {
    std::size_t n = 0;
    for (char c : s) if (c == '\n') ++n;
    return n;
}

// The name may itself contain a newline, so print it the way a reader can read.
std::string display(const std::string& s) {
    std::string out;
    for (char c : s) {
        if (c == '\n') out += "\\n";
        else if (c == '\t') out += "\\t";
        else out += c;
    }
    return out;
}

}  // namespace

int main() {
    const std::vector<std::string> names = {
        "report.txt",
        "a; echo INJECTED",
        "a && echo INJECTED",
        "a || echo INJECTED",
        "a | echo INJECTED",
        "$(echo INJECTED)",
        "`echo INJECTED`",
        "a\necho INJECTED",
        "a'; echo INJECTED; '",
    };

    std::size_t interpreted = 0;
    std::size_t literal = 0;

    std::printf("%-22s %7s %7s   %s\n", "name from the client", "as text",
                "as arg", "interpreted");
    for (const std::string& name : names) {
        // (a) The name is concatenated into the command the shell reads.
        const std::string as_text = run({"sh", "-c", "echo " + name});
        // (b) The name is one argument; the shell's program text is fixed.
        const std::string as_arg = run({"sh", "-c", "echo \"$1\"", "sh", name});
        const bool differs = as_text != as_arg;
        if (differs) ++interpreted;
        // The argument form should have echoed the name back, byte for byte.
        if (as_arg == name + "\n") ++literal;
        std::printf("%-22s %7zu %7zu   %s\n", display(name).c_str(),
                    lines(as_text), lines(as_arg), differs ? "yes" : "no");
    }

    std::printf("\n");
    std::printf("names tried                                        %zu\n", names.size());
    std::printf("names that changed what ran as text                %zu\n", interpreted);
    std::printf("names that came back byte for byte as argument     %zu\n", literal);
    return 0;
}
```

```text
name from the client   as text  as arg   interpreted
report.txt                   1       1   no
a; echo INJECTED             2       1   yes
a && echo INJECTED           2       1   yes
a || echo INJECTED           1       1   yes
a | echo INJECTED            1       1   yes
$(echo INJECTED)             1       1   yes
`echo INJECTED`              1       1   yes
a\necho INJECTED             2       2   yes
a'; echo INJECTED; '         1       1   yes

names tried                                        9
names that changed what ran as text                8
names that came back byte for byte as argument     9
```

Nine names. Eight of them changed what ran when they were text. The one that did
not is the one with nothing in it worth reading — `report.txt`, which is what the
client was supposed to send.

The second column is the same nine names passed as an argument. The shell still
runs, and it still runs `echo`, but the program text is fixed: `echo "$1"`. The
name arrives as a parameter, and a parameter is a value, not something the shell
reads. All nine come back byte for byte, including the eight that were dangerous
a column earlier.

This is why the fix is stated as a rule about *mechanism* and not about
characters. Escaping is a list, and a list can be incomplete; every shell has
characters that mean something, and the set differs between them. Passing an
argument list is a rule with no exceptions, because there is nothing left for the
client to be part of.

## The window between checking and using

A check is a statement about the world at the moment the check runs. A use is a
statement about the world at the moment the use runs. If those are two different
moments, they can be two different worlds.

This is the one defect in the chapter that has no bad line of code in it. Both
programs below are correct on their own. What is wrong is the *pair*.

```cpp run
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
```

```text
program                     total   exploited   rejected   missed
check, work, then use          21          14          1        6
handle taken at check          21           0          1       20

interleavings of the two programs                  21
those in which the swap lands after the check
and before the use                                 14
the same interleavings, with the handle fix        0
```

The block does not run anything and does not time anything. It enumerates the
interleavings of two fixed step sequences — A checks, works, and uses; B works
and swaps — and counts which ones put the swap in the window. There are 21
interleavings.

One of them has the swap before the check. The check then sees the bad object and
refuses it, which is a safe outcome, and the column calls it what it is. Fourteen
have the swap strictly after the check and strictly before the use: the check
validated one object and the use touched another, and the table counts those as
exploited. The remaining six put the swap after the use, which is too late to
matter.

The second row is the same 21 interleavings with one change: the check captures
what it checked, and the use touches the capture. The swap still happens in
fourteen of them; it simply changes a name nobody reads again. The exploited
column is zero, and nothing was added to the program except the decision to use
the thing that was checked rather than its name.

That is the general shape of the fix. A time-of-check-to-time-of-use bug is not
removed by making the window smaller — the window is always there. It is removed
by making the check and the use the same act.

## What not to write yourself

An integrity tag is a short value that travels with a message. Its one job is to
change when the message changes. Whether the arithmetic is correct is not the
interesting question; the interesting question is how many changes it fails to
notice, because that number is the tag's security.

Two tags, two widths, and one attack: change one byte up by one and another down
by one, so the total is exactly what it was.

```cpp run
// Chapter 68 -- crypto/tag.cpp
//
// An integrity tag has one job: if the message changed, the tag must change.
// The question a tag has to answer is not "is the arithmetic right" but "how
// many changes does it fail to notice", and that number is the security of the
// tag.
//
// Two edit classes. The first changes one byte, which any tag notices. The
// second changes two bytes by equal and opposite amounts, which leaves the
// total alone -- and that is the whole of the attack.
//
// Nothing here is random, so the counts are fixed.
#include <cstddef>
#include <cstdint>
#include <cstdio>
#include <vector>

namespace {

constexpr std::size_t MESSAGE = 64;

// A 16-bit additive checksum: the classic thing people write first.
std::uint16_t sum16(const std::vector<unsigned char>& m) {
    std::uint16_t s = 0;
    for (unsigned char c : m) s = static_cast<std::uint16_t>(s + c);
    return s;
}

// A 64-bit mixing function, so the output is as wide as the state.
std::uint64_t mix64(const std::vector<unsigned char>& m) {
    std::uint64_t h = 1469598103934665603ULL;
    for (unsigned char c : m) {
        h ^= c;
        h *= 1099511628211ULL;
    }
    return h;
}

}  // namespace

int main() {
    std::vector<unsigned char> message(MESSAGE);
    for (std::size_t i = 0; i < MESSAGE; ++i) {
        message[i] = static_cast<unsigned char>(7 * i + 13);
    }
    const std::uint16_t base16 = sum16(message);
    const std::uint64_t base64 = mix64(message);

    // One byte up by one.
    std::size_t singles = 0, single16 = 0, single64 = 0;
    for (std::size_t i = 0; i < MESSAGE; ++i) {
        std::vector<unsigned char> m = message;
        m[i] = static_cast<unsigned char>(m[i] + 1);
        ++singles;
        if (sum16(m) == base16) ++single16;
        if (mix64(m) == base64) ++single64;
    }

    // One byte up by one, another down by one: the total is unchanged.
    std::size_t pairs = 0, pair16 = 0, pair64 = 0;
    for (std::size_t i = 0; i < MESSAGE; ++i) {
        for (std::size_t j = 0; j < MESSAGE; ++j) {
            if (i == j) continue;
            std::vector<unsigned char> m = message;
            m[i] = static_cast<unsigned char>(m[i] + 1);
            m[j] = static_cast<unsigned char>(m[j] - 1);
            ++pairs;
            if (sum16(m) == base16) ++pair16;
            if (mix64(m) == base64) ++pair64;
        }
    }

    std::printf("message bytes   %zu\n\n", MESSAGE);
    std::printf("%-30s %7s %9s %9s\n", "edit", "edits", "16-bit", "64-bit");
    std::printf("%-30s %7zu %9zu %9zu\n", "one byte up by one", singles, single16, single64);
    std::printf("%-30s %7zu %9zu %9zu\n", "one up by one, one down by one", pairs, pair16, pair64);
    std::printf("\n");
    std::printf("tag width   values\n");
    std::printf("16-bit       65536\n");
    std::printf("64-bit        2^64\n");
    std::printf("\n");
    std::printf("the 16-bit tag cannot tell %zu of the %zu two-byte\n", pair16, pairs);
    std::printf("edits apart from the original\n");
    return 0;
}
```

```text
message bytes   64

edit                             edits    16-bit    64-bit
one byte up by one                  64         0         0
one up by one, one down by one    4032      4032         0

tag width   values
16-bit       65536
64-bit        2^64

the 16-bit tag cannot tell 4032 of the 4032 two-byte
edits apart from the original
```

The first row is the control. A single byte changed by one is noticed by both
tags — 64 edits, nothing undetected, for either. If the block stopped there it
would look like a defence of the 16-bit tag.

The second row is the attack. 4,032 edits, each one changing two bytes by equal
and opposite amounts. The 16-bit additive checksum does not notice a single one
of them: 4,032 out of 4,032. The 64-bit mixing function notices all of them.

The reason is in the tag's construction. An additive checksum is a sum, and a
sum is a quantity that two changes can leave alone. The mixing function is not
additive, so the same trick does not work — but the *width* is the parameter that
makes the difference measurable. A 16-bit tag has 65,536 values and a 64-bit tag
has 2^64, and a tag is only ever as strong as the number of values it can take.

The honest conclusion is narrower than the slogan. The 64-bit tag in this block
is not a cryptographic hash, and nothing here says it is safe to use as one. What
the table shows is that width is *necessary* — the 16-bit tag fails for a reason
that has nothing to do with how clever the attacker is. What it does not show is
that a wide non-cryptographic function is *sufficient*, and it is not. Comparing
secrets, deriving keys, and authenticating messages are three jobs where the
correct move is to use a library that has been attacked by people who do this for
a living, and the reason is not that the arithmetic is hard. It is that the
failure modes are invisible until someone finds them.

## Let the machine find the input

Everything so far has been a person thinking of the input that breaks the
program. A fuzzer replaces the person with a loop: generate an input, run the
target, watch for a failure, repeat.

The interesting number is not whether it finds the bug. It is how many inputs it
takes, because that number says where the bug is.

```cpp run
// Chapter 68 -- solo/fuzz.cpp
//
// A fuzzer is a loop that generates inputs and watches for a failure. The
// interesting number is not "did it find the bug" but "how many inputs did it
// take" -- because that number says whether the bug is in the first byte or
// behind a structure the generator has to guess.
//
// The target reports whether the parser WOULD accept a record it cannot have
// received: a declared length longer than the bytes that arrived. It does not
// perform the overrun, so the block is deterministic and does not depend on
// what happens to sit past the end of the buffer.
//
// The generator is a named PRNG, so the counts are the same on every machine.
#include <cstddef>
#include <cstdint>
#include <cstdio>
#include <vector>

namespace {

// xorshift64*. The sequence is specified, so "input number 70,123" is a fact
// about this program and not about the machine.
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

constexpr std::size_t INPUT = 8;
constexpr std::size_t BUDGET = 4000000;
constexpr std::uint64_t SEED = 0x1234567890ABCDEFULL;
constexpr std::size_t MAX_DECLARED = 64;  // the length the parser is willing to see

// `at` is where the length byte sits. The bytes that follow it are the payload.
bool would_accept_bad_record(const std::vector<unsigned char>& in, std::size_t at) {
    if (at >= in.size()) return false;
    const std::size_t declared = in[at];
    const std::size_t present = in.size() - at - 1;
    // The bug: `declared` is checked against the maximum the parser can handle
    // and never against the bytes that actually arrived.
    const bool accepted = declared <= MAX_DECLARED;
    return accepted && declared > present;
}

// The bug is in the first byte.
bool target_shallow(const std::vector<unsigned char>& in) {
    return would_accept_bad_record(in, 0);
}

// The same bug, behind a two-byte magic the generator has to guess.
bool target_magic(const std::vector<unsigned char>& in) {
    if (in.size() < 3) return false;
    if (in[0] != 'M' || in[1] != 'S') return false;
    return would_accept_bad_record(in, 2);
}

using Target = bool (*)(const std::vector<unsigned char>&);

std::size_t inputs_to_first_failure(Target target, bool& found) {
    Rng rng(SEED);
    std::vector<unsigned char> in(INPUT);
    for (std::size_t n = 1; n <= BUDGET; ++n) {
        for (std::size_t i = 0; i < INPUT; ++i) {
            in[i] = static_cast<unsigned char>(rng.next() & 0xFFu);
        }
        if (target(in)) {
            found = true;
            return n;
        }
    }
    found = false;
    return BUDGET;
}

void report(const char* label, Target target) {
    bool found = false;
    const std::size_t n = inputs_to_first_failure(target, found);
    std::printf("%-34s %9zu   %s\n", label, n, found ? "found" : "not found");
}

}  // namespace

int main() {
    std::printf("input %zu bytes, budget %zu inputs per target\n\n", INPUT, BUDGET);
    std::printf("%-34s %9s   %s\n", "target", "inputs", "verdict");
    report("bug in the first byte", target_shallow);
    report("\"MS\" then the same bug", target_magic);
    std::printf("\n");
    std::printf("blind generation reaches a shallow bug almost at once\n");
    std::printf("and a structured one only after the structure is guessed\n");
    return 0;
}
```

```text
input 8 bytes, budget 4000000 inputs per target

target                                inputs   verdict
bug in the first byte                      3   found
"MS" then the same bug                 76257   found

blind generation reaches a shallow bug almost at once
and a structured one only after the structure is guessed
```

The same bug, twice. In the first target the length byte is the first byte of the
input, and the generator reaches it in 3 inputs. In the second the identical bug
sits behind a two-byte magic — `MS` — that the parser requires before it reads
the length, and the generator needs 76,257 inputs to get there.

That ratio is the lesson. Blind generation is a search over a space with no
structure to it, and adding two bytes to the front of a bug multiplies the search
by 65,536. Nothing about the bug changed. What changed is how much of the input
the generator has to guess before it is even asking the right question.

Which is why a real fuzzing setup is not a random loop. It starts from inputs
that already work — a valid message, a real file — and mutates them, so the
generator spends its budget inside the region where the parser is doing something
rather than outside it. The block above is the argument for that, measured: 3
inputs against 76,257, for one bug, with two bytes of structure in between.

There is a second reason the target in this block reports whether the parser
*would* accept a record it cannot have received, rather than performing the
overrun. A block that actually overran would produce a different number on a
different machine, because what sits past the end of a buffer is not the
program's to choose. The count here is a property of the program and the
generator, and it is the same everywhere.

## The mitigations, measured

Every defence in this chapter so far has been a change to the program. The rest
of them are changes to the *build*, and they have a property that makes them easy
to get wrong: they are invisible in the source, so a program can look hardened
and not be.

One source, five builds. The defect is a twelve-byte copy into an eight-byte
field, and the length arrives from outside.

```cpp compile-files
/* ===== field.cpp ===== */
// Chapter 68 -- the listing the hardening shell block builds.
//
// A fixed-size field and a length that arrives from outside. The length is the
// only thing that decides how much is written, and nothing checks it.
#include <cstddef>
#include <cstdio>
#include <cstdlib>
#include <cstring>

__attribute__((noinline)) int copy_field(const char* src, std::size_t n) {
    char field[8];
    std::memcpy(field, src, n);
    return static_cast<unsigned char>(field[0]);
}

int main(int argc, char** argv) {
    const std::size_t n =
        argc > 1 ? static_cast<std::size_t>(std::atoi(argv[1])) : std::size_t{8};
    const char src[] = "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA";
    std::fprintf(stderr, "copying %zu bytes into an 8-byte field\n", n);
    std::fflush(stderr);
    return copy_field(src, n) == 0 ? 1 : 0;
}
```

The shell block below builds that same file four more ways and reports what each
one does. The listing has already been compiled as `prog` by the time it runs.

```sh run-project
#!/bin/sh
# Chapter 68 -- sh/hardening.sh
#
# One source, five builds. The question a mitigation has to answer is not
# "does it exist" but "does it catch THIS defect", and the only way to find out
# is to build the same program each way and watch what it does.
#
# The listing `field.cpp` has already been built as `./prog` by the time this
# runs. Everything else here is built from the same source.

set -u

CXX=clang++
FLAGS="-std=c++17 -Wall -Wextra -Werror"

status() {
    "$@" >/dev/null 2>&1
    echo $?
}

# 1. the build the harness made: whatever this toolchain does by default
DEFAULT=$(status ./prog 12)

# 2. the same source with the protector switched off
$CXX $FLAGS -fno-stack-protector -o off field.cpp || exit 1
OFF=$(status ./off 12)

# 3. the address sanitizer. The braces keep the shell's own "Abort trap" notice
#    off stderr: the report is the file, and the exit status is the verdict.
$CXX $FLAGS -fsanitize=address -g -o asan field.cpp || exit 1
{ ./asan 12 >/dev/null 2>asan.txt; } 2>/dev/null
ASAN_STATUS=$?
ASAN=$(grep -c "stack-buffer-overflow" asan.txt)

# 4. the static analyzer, on the source with the defect
$CXX -std=c++17 --analyze -Xanalyzer -analyzer-output=text field.cpp 2>analyze.txt
ANALYZE=$(grep -c "warning:" analyze.txt)

# 5. _FORTIFY_SOURCE: does it put a checked call in the object at all?
$CXX $FLAGS -O2 -D_FORTIFY_SOURCE=2 -S -o fortify.s field.cpp || exit 1
FORTIFY=$(grep -c "memcpy_chk" fortify.s)

printf 'one source, five builds -- a 12-byte copy into an 8-byte field\n\n'
printf '%-28s %5s   %s\n' 'build' 'exit' 'verdict'
printf '%-28s %5s   %s\n' 'default' "$DEFAULT" 'died'
printf '%-28s %5s   %s\n' '-fno-stack-protector' "$OFF" 'ran to completion'
printf '%-28s %5s   %s\n' '-fsanitize=address' "$ASAN_STATUS" \
    "names the defect: $([ "$ASAN" -gt 0 ] && echo yes || echo no)"
printf '\n'
printf '%-28s %s\n' 'check' 'result'
printf '%-28s %s\n' 'clang --analyze' "warnings: $ANALYZE"
printf '%-28s %s\n' '-D_FORTIFY_SOURCE=2 -O2' "checked memcpy calls: $FORTIFY"
```

```text
one source, five builds -- a 12-byte copy into an 8-byte field

build                         exit   verdict
default                        134   died
-fno-stack-protector             0   ran to completion
-fsanitize=address             134   names the defect: yes

check                        result
clang --analyze              warnings: 0
-D_FORTIFY_SOURCE=2 -O2      checked memcpy calls: 0
```

Read the table as a set of claims about *this* toolchain, because that is all it
is.

The default build died with 134. Nothing in the command line asked for a stack
protector, and one was there anyway: the first row is the toolchain's default,
not a feature the block switched on. That is worth knowing before assuming a
build has no protection, and equally worth knowing that it is a default and can
be a different default elsewhere.

Turning the protector off explicitly gives exit 0. The program runs to completion
and returns a wrong answer, which is exactly the failure mode the protector
exists to convert into a crash. A canary does not prevent the write; it makes the
write *loud*.

The sanitizer names the defect, and it is the only row that says what is wrong
rather than that something is. The analyzer — a different tool, run on the same
source — reported no warnings at all. That is not a failure of the analyzer. It
is a boundary: a static analyzer reasons about the paths it can see, and this
defect depends on a value that arrives at run time.

The last row is the one to remember. `_FORTIFY_SOURCE=2` is a real mitigation on
a system whose C library implements it, and the way it works is that a call like
`memcpy` is replaced by a checked variant, `__memcpy_chk`, which aborts when the
length exceeds the object. The count is how many such calls appear in the
assembly, and it is zero. The flag was accepted, the build succeeded, and nothing
changed — on this platform the checked variants do not exist.

That is the general shape of a mitigation you believe you have. A build flag that
is silently a no-op is worse than no flag, because it ends the search. The only
way to know is to build both ways and look at what the compiler produced, which
is what the last two rows do.

There is a second half to the protector that the table cannot show, because it is
a single build rather than a comparison. A canary is checked when a function
returns:

```cpp run-abort
// Chapter 68 -- pitfall/canary.cpp
//
// One function, one buffer, one copy that is four bytes too long. The copy
// itself succeeds -- there is no check during it. The check happens on the way
// out of the function, and by then the damage is already written.
#include <cstddef>
#include <cstdio>
#include <cstring>

__attribute__((noinline)) void touch(const char* src, std::size_t n) {
    char buf[8];
    std::memcpy(buf, src, n);
    std::fprintf(stderr, "copied %zu bytes into an 8-byte buffer\n", n);
    std::fflush(stderr);
}

int main() {
    const char src[] = "AAAAAAAAAAAAAAAA";
    touch(src, 12);
    std::printf("returned normally\n");
    return 0;
}
```

```text
copied 12 bytes into an 8-byte buffer
```

The copy succeeded — there is no check during it. The check is on the way out,
and by then the twelve bytes are already written. On this platform the abort
carries no message of its own; the line above is printed by the program, and the
evidence that the protector fired is the exit status, not a sentence. On a system
whose C library prints one, you would see it here instead. What is constant is
the shape: the write happens, the return is refused, and the process dies.

## Names that are encoded

Back to the file server. The previous version of it compared strings, and the
strings were the client's to write — so the client can also write them in a form
the comparison does not recognise.

A denylist is a check for a pattern. Canonicalisation is a check on where the
name ends up. When the name is encoded, the two stop agreeing.

```cpp run
// Chapter 68 -- solo/canonical.cpp
//
// A denylist answers "does this string look dangerous". A canonicalisation
// answers "where does this string actually point". The two disagree exactly
// when the string is encoded -- and the encoder is the attacker's choice.
//
// The block decodes each name to a fixed point, walks the segments, and counts
// how often the denylist said yes to something that climbs out.
#include <cstddef>
#include <cstdio>
#include <string>
#include <vector>

namespace {

int hex_value(char c) {
    if (c >= '0' && c <= '9') return c - '0';
    if (c >= 'a' && c <= 'f') return c - 'a' + 10;
    if (c >= 'A' && c <= 'F') return c - 'A' + 10;
    return -1;
}

std::string decode_once(const std::string& s) {
    std::string out;
    for (std::size_t i = 0; i < s.size(); ++i) {
        if (s[i] == '%' && i + 2 < s.size()) {
            const int hi = hex_value(s[i + 1]);
            const int lo = hex_value(s[i + 2]);
            if (hi >= 0 && lo >= 0) {
                out += static_cast<char>(hi * 16 + lo);
                i += 2;
                continue;
            }
        }
        out += s[i];
    }
    return out;
}

// Decode until the string stops changing: the fixed point is what the last
// consumer of the name will see.
std::string decode_fully(const std::string& s) {
    std::string cur = s;
    for (int round = 0; round < 8; ++round) {
        const std::string next = decode_once(cur);
        if (next == cur) break;
        cur = next;
    }
    return cur;
}

// The denylist, applied to what the first decoder produced.
bool denylist_rejects(const std::string& s) {
    return s.find("..") != std::string::npos;
}

// The truth: walk the segments and see whether the path ever climbs above root.
bool escapes(const std::string& s) {
    const std::string cur = decode_fully(s);
    int depth = 0;
    std::size_t i = 0;
    while (i <= cur.size()) {
        std::size_t j = cur.find('/', i);
        if (j == std::string::npos) j = cur.size();
        const std::string seg = cur.substr(i, j - i);
        if (seg == "..") {
            if (--depth < 0) return true;
        } else if (!seg.empty() && seg != ".") {
            ++depth;
        }
        i = j + 1;
    }
    return false;
}

}  // namespace

int main() {
    const std::vector<std::string> names = {
        "safe/file.txt",
        "../etc/passwd",
        "%2e%2e/etc/passwd",
        "%2e%2e%2fetc/passwd",
        "%2E%2E/etc/passwd",
        "..%2fetc/passwd",
        "a/%2e%2e/%2e%2e/etc/passwd",
        "%252e%252e%252fetc/passwd",
        "%252e%252e/%252e%252e/etc/passwd",
        "sub/file.txt",
    };

    std::size_t rejected = 0;
    std::size_t accepted = 0;
    std::size_t missed = 0;

    std::printf("%-34s %9s %8s\n", "name", "denylist", "escapes");
    for (const std::string& name : names) {
        const bool reject = denylist_rejects(decode_once(name));
        const bool out = escapes(name);
        if (reject) ++rejected;
        else {
            ++accepted;
            if (out) ++missed;
        }
        std::printf("%-34s %9s %8s\n", name.c_str(), reject ? "reject" : "accept",
                    out ? "yes" : "no");
    }

    std::printf("\n");
    std::printf("names tried                                      %zu\n", names.size());
    std::printf("the denylist rejected                            %zu\n", rejected);
    std::printf("the denylist accepted                            %zu\n", accepted);
    std::printf("accepted, and the path still escapes              %zu\n", missed);
    return 0;
}
```

```text
name                                denylist  escapes
safe/file.txt                         accept       no
../etc/passwd                         reject      yes
%2e%2e/etc/passwd                     reject      yes
%2e%2e%2fetc/passwd                   reject      yes
%2E%2E/etc/passwd                     reject      yes
..%2fetc/passwd                       reject      yes
a/%2e%2e/%2e%2e/etc/passwd            reject      yes
%252e%252e%252fetc/passwd             accept      yes
%252e%252e/%252e%252e/etc/passwd      accept      yes
sub/file.txt                          accept       no

names tried                                      10
the denylist rejected                            6
the denylist accepted                            4
accepted, and the path still escapes              2
```

The denylist rejected six of the ten names and accepted four. Of the four it
accepted, two climb out of the directory — the two whose `..` is written as
`%252e%252e`, which decodes once to `%2e%2e` and only decodes to `..` if
something decodes it a second time.

The denylist is not wrong about the six it rejected. It is wrong about the two it
accepted, and the reason is that a denylist is a statement about a string while
the danger is a statement about a path. The path is what the last consumer of the
name will act on, and if any layer between here and there decodes the name again,
the string the denylist saw is not the string that arrives.

The alternative is not a better denylist. It is to decode to a fixed point —
decode until the name stops changing — and then canonicalise, and then check the
prefix. The second column does that, and the two names that fooled the denylist
are refused. The count of names that were accepted *and* still escaped is the
only number that matters here, and it goes from two to zero without the check
ever having to know which encoding was used.

## How much work one byte can buy

The last defect is the one that leaves no trace. Nothing is corrupted, no check
is bypassed, and the response to each individual request is correct. The program
is simply asked to do more work than the request is worth.

A run-length field is the smallest possible example: a count, an `x`, and a byte
to repeat.

```cpp run
// Chapter 68 -- solo/quota.cpp
//
// The smallest input an attacker can send is one byte. The amount of work the
// server does in response is the server's choice -- unless the input gets to
// declare it. This block measures the exchange rate for one such field and
// shows what a cap does to it.
#include <cstddef>
#include <cstdio>
#include <string>
#include <vector>

namespace {

constexpr std::size_t CAP = 1u << 20;  // 1 MiB of output per field

// A run-length field: digits, an `x`, then the byte to repeat. "1024xZ".
struct Decl {
    std::size_t count = 0;
    char byte = 0;
};

bool parse_decl(const std::string& s, Decl& d) {
    std::size_t i = 0;
    std::size_t count = 0;
    while (i < s.size() && s[i] >= '0' && s[i] <= '9') {
        count = count * 10 + static_cast<std::size_t>(s[i] - '0');
        ++i;
    }
    if (i == 0 || i + 1 >= s.size() || s[i] != 'x') return false;
    d.count = count;
    d.byte = s[i + 1];
    return true;
}

}  // namespace

int main() {
    const std::vector<std::string> fields = {
        "64xA",
        "1024xZ",
        "1048576xZ",
        "1048577xZ",
        "10000000xZ",
        "999999999xZ",
    };

    std::size_t accepted = 0;
    std::size_t refused = 0;
    std::size_t produced = 0;

    std::printf("cap: %zu bytes per field\n\n", CAP);
    std::printf("%-16s %8s %14s %14s   %s\n", "field", "bytes in", "declared out",
                "amplification", "at the cap");
    for (const std::string& field : fields) {
        Decl d;
        if (!parse_decl(field, d)) {
            std::printf("%-16s %8zu %14s %14s   %s\n", field.c_str(), field.size(),
                        "-", "-", "malformed");
            continue;
        }
        const std::size_t amplification = d.count / (field.size() ? field.size() : 1);
        const bool fits = d.count <= CAP;
        if (fits) {
            // Materialise it, so the count below is bytes actually written.
            std::string out;
            out.reserve(d.count);
            out.append(d.count, d.byte);
            produced += out.size();
            ++accepted;
        } else {
            ++refused;
        }
        std::printf("%-16s %8zu %14zu %14zu   %s\n", field.c_str(), field.size(),
                    d.count, amplification, fits ? "accepted" : "refused");
    }

    std::printf("\n");
    std::printf("fields tried                                     %zu\n", fields.size());
    std::printf("accepted                                         %zu\n", accepted);
    std::printf("refused by the cap                               %zu\n", refused);
    std::printf("bytes actually produced                          %zu\n", produced);
    std::printf("bytes sent, all fields together                  ");
    std::size_t sent = 0;
    for (const std::string& f : fields) sent += f.size();
    std::printf("%zu\n", sent);
    return 0;
}
```

```text
cap: 1048576 bytes per field

field            bytes in   declared out  amplification   at the cap
64xA                    4             64             16   accepted
1024xZ                  6           1024            170   accepted
1048576xZ               9        1048576         116508   accepted
1048577xZ               9        1048577         116508   refused
10000000xZ             10       10000000        1000000   refused
999999999xZ            11      999999999       90909090   refused

fields tried                                     6
accepted                                         3
refused by the cap                               3
bytes actually produced                          1049664
bytes sent, all fields together                  49
```

Forty-nine bytes of input, all six fields together. The third row declares
1,048,576 bytes of output from nine bytes of input — an amplification of 116,508
times — and it is accepted, because it fits under the cap. The rows below it
declare more and are refused.

The amplification column is the whole argument. A cap does not make the small
requests cheaper; it makes the exchange rate bounded. Without one, a client can
choose how much memory the server allocates, how much CPU it spends, and how much
bandwidth it returns, all by editing a number. The bytes the attacker sends are
not the attack; they are the *price* of the attack, and a compression bomb is
simply a case where that price is very low.

Which is why the caps that matter are per-request and per-client, and why they
belong at the point where the untrusted number is first read. A cap applied after
the allocation has already happened is a cap that measured the wrong thing.

:::warning Four checks, four different questions

These four look like one check and are not. A range check asks whether a value is
in the set of values that exist. A containment check asks whether a path is under
a root. A cap asks whether the work a request implies is work you agreed to do. A
canary asks whether something was written where it should not have been — and
asks it *after* the write.

Only the first three can refuse. The canary cannot: by the time it is asked, the
damage is done, and the best it can do is stop the program before the damage is
used. That is worth a great deal and it is not the same as a check, which is why
a build that turns it on is not a build that has been reviewed.

:::

:::pitfall A check that is correct is not a check that is sufficient

Every check in this chapter passed on the input it was written for. The range
check accepted the four tags that exist. The lexical containment check accepted
every name whose text began with the base. The denylist rejected every name that
contained `..`. The 16-bit tag was right about every message it was ever shown.

None of them was wrong. Each was answering a slightly different question from the
one that mattered, and the difference only appeared for an input nobody had
written yet. This is why the useful question is not "is this check correct" but
"what is the set of inputs for which it agrees with the truth" — and why a check
whose answer is a *string* rather than a *path*, or a *sum* rather than a *hash*,
or a *text* rather than an *argument*, should be treated as an unfinished
thought.

:::

:::scenario The upload that declared more than it sent

A service accepts a framed upload. Each frame begins with a four-byte length,
then that many bytes of payload. The parser reads the length, allocates a buffer
of that size, and reads the payload into it. A reviewer looks at the parser,
notes that the length is validated against a maximum frame size of one megabyte,
and approves it.

A client sends a frame declaring 900,000 bytes and then closes the connection
after sending 12. The read returns 12 bytes and the connection ends. The parser
has a buffer of 900,000 bytes, 12 of them meaningful, and no rule about what the
remaining 899,988 contain. Depending on what the code does next — hashing the
whole buffer, copying it, logging it — the service now processes 900,000 bytes
of its own memory as though the client had sent them.

:::

:::solution

The check that was performed is real and it is not the check that was needed. The
length was compared against the maximum frame size, which is a fact about the
server, and never against the bytes that actually arrived, which is a fact about
this request. The parser accepted a frame it cannot have received.

The fix is a check on the right quantity, and it has to happen before the
allocation rather than after the read: the declared length must be no greater
than the bytes remaining in the stream, and the allocation must be for the length
that arrived rather than the length that was promised. If the read then returns
fewer bytes than that, the frame is incomplete and the connection is closed
without the buffer being used.

The general form is the same one the chapter keeps meeting. A number from the
client is not a fact about the client. It is a *claim*, and the only claims worth
acting on are the ones the program has independently confirmed — in this case by
counting the bytes it actually has. The frame size limit was not a substitute for
that count; it was a bound on the damage the count could fail to prevent.

:::

## Key takeaways

- **A value from the wire is a claim, not a fact.** A tag, a length, a count, a
  name — each one is the client's assertion about the world, and it becomes a
  fact only when the program has confirmed it against something it controls.
- **A byte used as an index needs a range check between the byte and the use.**
  Four handlers and 256 tags means 252 values that name a handler that does not
  exist; the check is what turns those 252 into refusals instead of 2,016 bytes
  of travel past the table.
- **Depth is a resource, and on a recursive parser the sender chooses it.** The
  frames used equal the number of `[` in the input. A cap converts an
  input-chosen number into a fixed one, and the cap is a policy decision that
  belongs in the program.
- **A lexical containment check is not a containment check.** Three names out of
  ten were accepted by the string comparison and refused by the canonical one,
  and the difference was a symbolic link — a string that is correct in every
  character and points somewhere else.
- **A command is an argument list.** Eight of nine hostile names changed what ran
  when they were text; none did when they were an argument. Escaping is a list of
  characters and a list can be incomplete; an argument list has nothing left for
  the client to be part of.
- **A check and a use in two different moments are two different worlds.** Fourteen
  of twenty-one interleavings put the swap inside the window. Capturing what was
  checked, so the use touches the capture, took the exploited count to zero
  without shrinking the window at all.
- **A tag is only as wide as its output.** A 16-bit additive checksum failed to
  notice all 4,032 two-byte edits; a 64-bit mixing function failed to notice
  none. Width is necessary and it is not sufficient — deriving keys and
  authenticating messages belong to a library, not to a chapter.
- **A fuzzer's useful number is how many inputs it took.** Three for a bug in the
  first byte, 76,257 for the same bug behind a two-byte magic. That ratio is why
  real fuzzing mutates inputs that already work.
- **A mitigation is a measurement, not a flag.** The stack protector was on by
  default, `_FORTIFY_SOURCE=2` emitted no checked call at all, and the static
  analyzer said nothing about a defect the sanitizer named in one line. A flag
  that is silently a no-op ends the search.

## Practice

- [ ] A message type is a 16-bit field with three defined values. Write the check
  that makes the other 65,533 values refusals, and say which of the 65,533 would
  have reached a handler and which would merely have been rejected.
- [ ] A recursive descent parser for a bracketed grammar is capped at 64 frames.
  An input of 100 nested brackets arrives. Say what the parser reports, what the
  client learns from that report, and why the second answer is a problem.
- [ ] A file server canonicalises names before checking them. Give a name that
  passes the canonical containment check and still opens a file outside the base,
  or explain why none exists.
- [ ] A service logs each request by writing a line to a file whose name comes
  from a header. Rewrite the log call so that no header value can change which
  file is written or what is in it.
- [ ] A tag is 32 bits wide. Estimate how many two-byte edits of a 64-byte message
  it would fail to notice, and say what the estimate depends on.

## Solutions

:::solution Exercise 1

The check is a range check between the field and the dispatch table, and the
program below is the whole answer — it applies the check to all 65,536 values the
field can carry and counts what it accepts.

```cpp run
// Chapter 68 -- Exercise 1, worked.
//
// A 16-bit message type with three defined values. The check is the only thing
// between the field and a table with three entries in it, and this counts what
// it is worth.
#include <cstddef>
#include <cstdio>

namespace {

constexpr std::size_t HANDLERS = 3;
constexpr std::size_t REACHABLE = 65536;  // every value a 16-bit field can carry

const char* const TABLE[HANDLERS] = {"PING", "DATA", "BYE"};

}  // namespace

int main() {
    std::size_t accepted = 0;
    std::size_t refused = 0;

    for (std::size_t type = 0; type < REACHABLE; ++type) {
        if (type >= HANDLERS) {
            ++refused;
            continue;
        }
        ++accepted;
        (void)TABLE[type];
    }

    const std::size_t entries_past = (REACHABLE - 1) - (HANDLERS - 1);
    const std::size_t bytes_past = entries_past * sizeof(const char*);

    std::printf("handlers defined            %zu\n", HANDLERS);
    std::printf("values a 16-bit field has   %zu\n", REACHABLE);
    std::printf("accepted by the check       %zu\n", accepted);
    std::printf("refused by the check        %zu\n", refused);
    std::printf("\n");
    std::printf("the highest type names entry %zu of a %zu-entry table:\n",
                REACHABLE - 1, HANDLERS);
    std::printf("%zu entries past the end, %zu bytes past the end\n",
                entries_past, bytes_past);
    return 0;
}
```

```text
handlers defined            3
values a 16-bit field has   65536
accepted by the check       3
refused by the check        65533

the highest type names entry 65535 of a 3-entry table:
65533 entries past the end, 524264 bytes past the end
```

Three of the 65,536 values name a handler that exists. The check accepts those
three and refuses the other 65,533 — the same distance the chapter measured for a
byte, scaled up: 65,533 entries past the end of a three-entry table, which is
524,264 bytes on a machine where a pointer is eight bytes wide.

The point of counting rather than asserting is the ratio. One comparison stands
between 65,533 wrong answers and three right ones, and the number that makes the
case is the 65,533 rather than the adjective "unsafe".

:::

:::solution Exercise 2

The parser reports a malformed input, because the cap refuses to recurse past 64
and the refusal is indistinguishable from a syntax error. What the client learns
is that its 100-bracket input was rejected — which is correct — and also that the
parser's limit is somewhere at or below 64, which is not information the server
intended to give.

The second answer is the problem because it makes the limit probeable. A client
can binary-search the cap by sending inputs of increasing depth and watching for
the change in response, and a limit that is discoverable is a limit an attacker
can plan around. The fix is to make the two refusals indistinguishable: an input
that exceeds the depth cap should be reported the same way as any other malformed
input, and the cap itself should be generous enough that reaching it is itself a
signal worth logging.

:::

:::solution Exercise 3

None exists, and that is the point of using canonicalisation. If the check
resolves every symbolic link in the name and then verifies that the result is
under the base, then by construction the path that will be opened is the path
that was checked.

The gap is not in the check but in the *ordering*: canonicalising and then
opening is two filesystem operations, and between them the link can change. That
is the time-of-check-to-time-of-use defect from earlier in this chapter, and the
fix is the same one — open the file and check what was opened, rather than check
a name and then open it. On a system that offers it, opening with a flag that
refuses to follow the final link removes the window entirely.

:::

:::solution Exercise 4

The header value must not reach the file name at all, and the program below is
the answer with both checks in it.

```cpp run
// Chapter 68 -- Exercise 4, worked.
//
// A log file named from a header value. The fix is two checks that answer
// different questions: an alphabet that makes a separator unrepresentable, and a
// containment test that catches the case where the alphabet was too generous.
#include <cstddef>
#include <cstdio>
#include <filesystem>
#include <string>
#include <system_error>
#include <vector>

namespace fs = std::filesystem;

namespace {

// Reduce to an alphabet that cannot contain a separator, a dot, or a percent.
bool sanitise(const std::string& in, std::string& out) {
    out.clear();
    for (char c : in) {
        const bool ok = (c >= 'a' && c <= 'z') || (c >= 'A' && c <= 'Z') ||
                        (c >= '0' && c <= '9') || c == '-';
        if (!ok) return false;
        out += c;
    }
    return !out.empty();
}

bool inside(const fs::path& base, const fs::path& p) {
    const std::string b = base.string();
    const std::string s = p.string();
    if (s.size() < b.size()) return false;
    if (s.compare(0, b.size(), b) != 0) return false;
    if (s.size() == b.size()) return true;
    return s[b.size()] == '/';
}

}  // namespace

int main() {
    const fs::path log_dir = "logs";
    fs::create_directories(log_dir);
    std::error_code ec;
    const fs::path base_abs = fs::weakly_canonical(log_dir, ec);

    const std::vector<std::string> headers = {
        "service-a", "SERVICE-A", "svc42", "a",
        "../../etc/passwd", "a/b", "..", "", "svc.log", "%2e%2e%2fetc",
    };

    std::size_t written = 0;
    std::size_t refused = 0;

    std::printf("%-20s %10s %11s\n", "header", "alphabet", "contained");
    for (const std::string& header : headers) {
        std::string name;
        const bool clean = sanitise(header, name);
        bool contained = false;
        if (clean) {
            const fs::path p = fs::weakly_canonical(log_dir / (name + ".log"), ec);
            contained = !ec && inside(base_abs, p);
        }
        if (clean && contained) ++written;
        else ++refused;
        std::printf("%-20s %10s %11s\n", header.c_str(), clean ? "yes" : "no",
                    (clean && contained) ? "yes" : "no");
    }

    std::printf("\n");
    std::printf("headers tried                    %zu\n", headers.size());
    std::printf("written to a log file            %zu\n", written);
    std::printf("refused                          %zu\n", refused);
    return 0;
}
```

```text
header                 alphabet   contained
service-a                   yes         yes
SERVICE-A                   yes         yes
svc42                       yes         yes
a                           yes         yes
../../etc/passwd             no          no
a/b                          no          no
..                           no          no
                             no          no
svc.log                      no          no
%2e%2e%2fetc                 no          no

headers tried                    10
written to a log file            4
refused                          6
```

Two checks, and they answer different questions. The alphabet is a policy: it
makes a separator, a dot, and a percent unrepresentable, so `..`, `a/b`, and
`%2e%2e%2fetc` are not *rejected* — they cannot be written at all. Six of the ten
headers are refused by it and four pass, and the four that pass are the four that
were safe to begin with.

The containment test is the second question, and it is the one that survives a
mistake in the first. If the alphabet were widened later — to allow a dot, so a
file extension could be kept — the canonical check would still refuse anything
that resolved outside the log directory. That is why both are present: the
alphabet keeps the common case impossible, and containment catches the case where
the alphabet was too generous. A single check would have to be perfect; two
checks only have to be independent.

:::

:::solution Exercise 5

A 32-bit tag has 2^32 values, so a random two-byte edit has a 1 in 2^32 chance of
being missed, and 4,032 edits give an expected count of 4,032 / 2^32, which is
less than one in a million.

The estimate depends on the tag behaving like a random function of its input, and
that is exactly what the additive checksum in this chapter did not do. Its misses
were not rare — they were all 4,032 of them — because the construction had a
property the attacker could exploit: the tag was a sum, and a sum is invariant
under equal and opposite changes. The estimate is a statement about a *good*
narrow function, and the only way to know whether a particular function is one is
to attack it. Which is the argument for using a function that other people have
already attacked.

:::
