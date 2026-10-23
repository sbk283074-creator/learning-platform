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
@@TAG@@
```

```text
@@TAG_OUT@@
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
@@TAGOOB@@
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
@@NESTING@@
```

```text
@@NESTING_OUT@@
```

The exchange rate is exact: the frames used equal the number of `[` in the
input, up to the cap. At a depth of 256 the parse still succeeds. At 257 it does
not, and the reason is not that the input is malformed — it is that the cap
refused to go further. Below the cap the two columns move together; above it the
frames column stops and the verdict flips.

What the cap is protecting is not visible in that table, because the table only
ever goes as far as the cap allows. Removing the cap is what shows it:

```cpp run-abort
@@DEEP@@
```

```text
@@DEEP_OUT@@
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
@@JOIN@@
```

```text
@@JOIN_OUT@@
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
@@ARGV@@
```

```text
@@ARGV_OUT@@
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
@@TOCTOU@@
```

```text
@@TOCTOU_OUT@@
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
@@TAGWIDTH@@
```

```text
@@TAGWIDTH_OUT@@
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
@@FUZZ@@
```

```text
@@FUZZ_OUT@@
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
@@PROJECT@@
```

The shell block below builds that same file four more ways and reports what each
one does. The listing has already been compiled as `prog` by the time it runs.

```sh run-project
@@SH_HARDENING@@
```

```text
@@SH_HARDENING_OUT@@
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
@@CANARY@@
```

```text
@@CANARY_OUT@@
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
@@CANONICAL@@
```

```text
@@CANONICAL_OUT@@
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
@@QUOTA@@
```

```text
@@QUOTA_OUT@@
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
@@EX_DISPATCH@@
```

```text
@@EX_DISPATCH_OUT@@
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
@@EX_SANITISE@@
```

```text
@@EX_SANITISE_OUT@@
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
