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
@@ADJACENT@@
```

```text
@@ADJACENT_OUT@@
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
@@BOUNDS@@
```

```text
@@BOUNDS_OUT@@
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
@@SIZEMUL@@
```

```text
@@SIZEMUL_OUT@@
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
@@CONSTANTTIME@@
```

```text
@@CONSTANTTIME_OUT@@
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
@@FORMAT@@
```

```text
@@FORMAT_OUT@@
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
@@PROJECT@@
```

Three files: a token the caller owns, a function that frees it, and a `main` that
takes a second name for it before the free and reads through that name after.
Compile it and it runs to completion. Build the same three files with a sanitizer
and it stops:

```sh run-project
@@SH_HARDENING@@
```

```text
@@SH_HARDENING_OUT@@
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
@@UAF@@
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
@@TRUNCATE@@
```

```text
@@TRUNCATE_OUT@@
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
@@CANARY@@
```

```text
@@CANARY_OUT@@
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
@@FRAMING@@
```

```text
@@FRAMING_OUT@@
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
@@SAFEALLOC@@
```

```text
@@SAFEALLOC_OUT@@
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
@@VERIFY@@
```

```text
@@VERIFY_OUT@@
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
