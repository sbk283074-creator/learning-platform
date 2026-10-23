#!/usr/bin/env python3
"""Generate chapters/39-capstone-a-bulletin-the-complete-web-service.md.

    python3 tools/gen/39/gen.py

CAPSTONE A. Everything Part IV to Part VI built, assembled into one service that
actually runs: config with provenance, JSON logging, a bounded pool, sessions in an
HttpOnly cookie, one escaper on every untrusted value, an acceptance test, and a
runtime image built from what jdeps measured. The whole thing is driven end to end
by a real client over a real socket -- no transcript here was typed.
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from javagen import Gen  # noqa: E402

CHAPTERS = HERE.parent.parent.parent / "chapters"
gen = Gen(HERE, CHAPTERS, "39-capstone-a-bulletin-the-complete-web-service.md")

BLOCKS = {
    "core": gen.run_files([
        "Version.java", "Config.java", "Log.java", "Json.java",
        "Message.java", "Store.java", "Session.java", "Page.java", "Bulletin.java",
    ]),
    "conf": gen.sh("conf.sh", "run-project"),
    "store": gen.sh("store.sh", "run-project"),
    "escape": gen.sh("json.sh", "run-project"),
    "auth": gen.sh("auth.sh", "run-project"),
    "graceful": gen.sh("graceful.sh", "run-project"),
    "accept": gen.sh("check.sh", "run-project"),
    "package": gen.sh("package.sh", "run-project"),
    "scenario": gen.sh("scenario.sh", "run-project"),
}

TEMPLATE = r"""---
chapter: 39
part: 6
title: CAPSTONE A — Bulletin, the Complete Web Service
summary: Track A assembled. Nine files that are a real service: configuration with provenance and a secret that never prints, JSON logging, a bounded thread pool behind the JDK HTTP server, sessions in an HttpOnly cookie, one escaper applied to every untrusted value, an acceptance test that drives the whole thing over a socket, and a runtime image built from what jdeps measured rather than from a guess.
minutes: 150
tags: [capstone, http, server, sessions, json, escaping, jlink, acceptance-test]
---

This is the chapter Part IV has been building towards. Everything before it was a piece: a server that
handles one request at a time (26), a router (27), a JSON parser (28), an HTML escaper (29), a bounded
pool (30), a memory model (31), a database layer (32–33), sessions (34), configuration and shutdown
(35), an end-to-end test (36), and a build (37–38). Here they go together, and the interesting part is
not any one of them — it is the seams.

A seam is where two pieces meet, and a seam is where the bugs are. The router meets the session store
and the question is whether an unknown cookie is a `null` or an exception. The handler meets the HTML
escaper and the question is whether every value went through it. The server meets the thread pool and
the question is what happens to the eleventh concurrent request. The program meets its configuration
and the question is whether a value that cannot work is caught at startup or at three in the morning.
Four seams, four decisions, and this chapter makes each of them explicitly.

Here is the whole service. Nine files, in dependency order, and it runs.

@@core@@

Read that transcript once more before the prose, because it is the actual argument of this chapter: a
process that starts, answers eight requests across five routes, refuses what it should refuse, escapes
what it should escape, and stops. Everything below is an explanation of decisions already visible in
those forty lines.

## Seam one: configuration, and the secret that never prints

@@conf@@

Three properties, all of them deliberate.

**Every value remembers where it came from.** `port = 9001 (flag)` is not decoration. When a service
behaves unexpectedly in a place you cannot attach a debugger to, the first question is always "what
made it choose that", and an answer that names the layer is worth ten answers that name the value.

**`printed()` cannot leak.** `token` is replaced at the point of printing, not at the point of logging,
so there is no call site that has to remember. Chapter 35's rule — a secret that can be printed will be
printed — is enforced by making the safe path the only path.

**Validation happens in one place, at startup.** `validate()` throws on a port out of range and on an
empty token, and `main` calls it before anything is bound. A configuration error discovered at startup
costs a restart; the same error discovered on the first request costs an incident. Note also that
`set` rejects an unknown key outright: `prot` instead of `port` is a typo that a `Map<String, String>`
would have silently accepted, and a silently accepted typo is a setting you believe you changed.

## Seam two: the model, and the threads that share it

@@store@@

The `Store` is `synchronized` on every method that touches the list, and that is the whole concurrency
story for the model. It is worth being precise about *why*, because "just use a synchronized list"
is the version of this advice that goes wrong.

Chapter 31's point was that a `List` is not thread-safe and that `synchronized` on each method buys you
two things: mutual exclusion, so two threads cannot interleave inside `add`, and a happens-before edge,
so a thread that calls `latest` after another thread's `add` returns is guaranteed to *see* the new
element. Without the second property the code would mostly work, and "mostly" is the expensive kind of
correct.

The eight-thread section is the part worth staring at. Eight threads add one message each and the store
ends with eleven: two seeded, one added directly, eight from the threads. Nothing was lost and no id
was reused, because `AtomicInteger.getAndIncrement()` is the one operation here that is atomic without
a lock. Compare that with `messages.size() + 1` as an id, which is the version of this code that loses
messages under exactly the load you will not be able to reproduce.

:::pitfall The id that is a size

`messages.size() + 1` looks like an id and is a race. Two threads that add at the same moment both read
`size() == 2`, both compute `3`, and both append a message with id `3`. Nothing throws, both messages
are stored, and the store now holds two rows that the API, the log and the client all treat as the same
object.

The reason it is worth naming is that the *symptom* is not a lost message. The list is `synchronized`,
so nothing is lost and the count is right -- what is wrong is that one id now refers to two messages,
and the damage shows up much later, in whatever deletes or edits by id. That is the expensive shape of
a concurrency bug: the write is where it happens, and the read is where it hurts.

Chapter 31's rule applies exactly. The operation that has to be atomic is *produce the next id*;
`AtomicInteger.getAndIncrement()` is that operation, and `size() + 1` is two operations wearing one
expression.

:::

## Seam three: two escapers, two contexts

@@escape@@

JSON escaping and HTML escaping are **different functions**, and using one for the other is the bug.
`Json.escape` turns `"` into `\"` and a newline into `\n`; `Page.escape` turns `<` into `&lt;` and `"`
into `&quot;`. Neither output is safe in the other's context — a string that is perfectly valid inside a
JSON string is an XSS payload the moment it is concatenated into HTML, which is exactly what happens
when a client fetches `/api/messages` and drops `body` into `innerHTML`.

The rule that makes this tractable is that **escaping happens at the boundary, in one direction, with
one function per context.** `Page.index` escapes the author and the body on the way out, and nothing
else in the service escapes anything. `Store` holds the raw text. The JSON API holds the raw text and
escapes it for JSON. The HTML page holds the raw text and escapes it for HTML. Three contexts, three
escapers, zero "this value is trusted" branches — because a "trusted" branch is a value that stopped
being escaped the day somebody changed where it came from.

## Seam four: sessions, and what a cookie header actually is

@@auth@@

`Session.cookie` is twenty lines and it exists because parsing a cookie header is not `split("=")`.
The header is `a=1; sid=xyz; b=2`, which has semicolons, spaces, and other people's cookies in it; it
can be absent; and a naive `contains("sid")` would match `sidx=9`, which is how a session lookup
becomes a session *confusion*. The function returns `""` for "not present" rather than `null`, so the
caller cannot forget to check.

The response side is one line, and each attribute in it is doing a job:

- **`HttpOnly`** — the cookie is invisible to `document.cookie`, so a stored script cannot read the
  session id even if it runs. This is the single attribute that turns a stored XSS from "session
  theft" into "annoyance".
- **`SameSite=Lax`** — the cookie is not sent on cross-site subrequests, which is what stops a form on
  somebody else's page from riding your session.
- **`Path=/`** — one cookie for the whole site, rather than one per path, which is how you end up with
  four sessions for one user.

The ids come from `SecureRandom`, not from `Math.random()` and not from a counter. A session id that
can be guessed is not a session; Chapter 34's point was that a predictable id is a login waiting to
happen, and `SecureRandom` is the difference between "unguessable" and "un-guessed so far".

## Seam five: the pool behind the server

The server is created with an explicit pool rather than the default:

```java
this.workers = new ThreadPoolExecutor(
        config.number("threads"), config.number("threads"),
        0, TimeUnit.MILLISECONDS,
        new ArrayBlockingQueue<>(config.number("queue")),
        new ThreadPoolExecutor.AbortPolicy());
```

Four threads and a queue of eight means twelve requests in flight and the thirteenth refused. That is a
decision, and Chapter 30's argument was that a pool is a bound rather than an accelerator: what matters
is not how fast twelve requests are served but that the thirteenth gets a `503` in microseconds instead
of a timeout after ninety seconds. `Executors.newFixedThreadPool(4)` — the version everyone writes —
has an unbounded queue, so it never refuses anything and instead accumulates work it will never do
until the heap runs out.

`AbortPolicy` throws inside the server, which turns into a connection the server closes. In a real
service you would catch that at the edge and translate it into `503` with a `Retry-After`, because a
closed connection and a retryable error are not the same thing to a client — but even unhandled, it is
better than the alternative, because the process stays alive and the requests it *did* accept stay
fast.

## Seam six: the log, and the shutdown

@@graceful@@

Every request produces exactly one log line, written after the response is sent so the line can carry
the status code. The fields are the ones worth having: a sequence number, the method and path, and the
status. No timestamp, because a timestamp makes a transcript unreproducible and reproducibility is what
lets this chapter's transcript be checked rather than asserted. In a real service you would add one —
and a request id, which is the field that makes a log line joinable to the other service's log line
about the same request.

`stop()` is the other half. `server.stop(0)` stops accepting; `workers.shutdown()` lets what is queued
finish; `awaitTermination` waits; and **the return value is the point** — `true` means the workers
actually ended. Chapter 35's lesson was that a shutdown you do not verify is a shutdown you assume, and
the assumption fails in the one case that matters, which is a task that does not check
`isInterrupted()`.

## The acceptance test

@@accept@@

This is the artefact that matters most, and it is eight lines of assertions. Note what it checks and
what it does not.

It checks **behaviour through the real interface**: a socket, an HTTP request, a status code. Not
`Store.add` in isolation — the whole path, including the router, the session lookup, the escaper and
the pool. A test that calls `Page.escape` directly proves the escaper works; a test that posts a script
tag and then asserts the rendered page has no live `<script` in it proves the *service* works, and it
keeps working when somebody adds a second place that renders messages.

It checks the **negative cases**, which are the ones that regress silently: a read without a session is
refused, a wrong password is refused, an unknown path is a 404. Every one of those was a bug in some
version of this service, and every one of them is invisible in a happy-path test.

And it checks that **the process can stop**, which is the assertion nobody writes and everybody needs.

:::scenario The stored XSS that passed code review
The service stores messages and renders them. A user posts a message whose body is a script tag. It is
stored verbatim, which is correct — the store should hold what was said. It is then rendered into the
index page, and the browser executes it. The attacker now has your users' session ids, and because the
cookie was not `HttpOnly`, they got them with one line of JavaScript.

Every layer behaved correctly. The store stored. The JSON API escaped for JSON and returned valid JSON.
The page rendered what it was given. The bug is not in any layer; it is in the assumption that a value
which was valid JSON is safe to concatenate into HTML.

@@scenario@@

The second line of defence is in the last line of that transcript: `HttpOnly` means the payload runs
and reads nothing. Defence in depth is not a slogan here — it is the difference between "an attacker
can post a pop-up" and "an attacker can be you".

:::solution
Four things, and the first one is the only one that actually fixes it.

1. **Escape at the boundary, in the rendering context.** `Page.escape` on every value that arrives
   from a request, applied in `Page.index` and nowhere else. Not at input time — escaping on the way in
   corrupts the data, breaks the JSON API, and means every future rendering context inherits an
   escaping decision made for a different one.
2. **One escaper per context, and never the other one.** HTML for HTML, JSON for JSON, and no
   `String.replace("<", "&lt;")` in a handler, because a partial escaper is the same bug with extra
   confidence.
3. **`HttpOnly` on the session cookie.** This does not prevent the XSS; it prevents the XSS from
   mattering. Set it, and then check it, with a test that asserts the header contains it — because it
   is one word in one string and it will be deleted by someone tidying up.
4. **A Content-Security-Policy header.** `Content-Security-Policy: default-src 'self'; script-src
   'self'` tells the browser not to execute inline scripts at all, which stops this entire class even
   when one escaping call is missed. It is the cheapest control in web security and it is almost never
   set.

The general lesson, stated once: **a value that is valid in one context is not safe in another, and
"valid" is a property of the encoding, not of the data.** There is no such thing as a string that is
safe to concatenate.
:::

## Shipping it

@@package@@

The jar is nine classes and a manifest. `jdeps` reports the modules it needs — including
`jdk.httpserver`, which is the one you would have missed — and `jlink` builds an image with exactly
those, and the service runs from it. Chapter 38's rule applies unchanged: the module list is measured,
not remembered, and it is measured in CI on every build.

Notice what is *not* in the image: no `javac`, no debugger agent, no man pages. The thing you ship is
the thing that runs, and everything else is attack surface you are storing and patching for nothing.

## Milestone checklist

- [ ] **Config** — four layers with provenance, `printed()` that cannot leak the secret, `validate()` called before anything is bound, unknown keys rejected.
- [ ] **Model** — `synchronized` on every method that touches shared state, ids from an atomic counter, no lost updates under eight concurrent writers.
- [ ] **Pool** — explicit `ThreadPoolExecutor` with a bounded queue and a named rejection policy; never `newFixedThreadPool` with its unbounded queue.
- [ ] **Routing** — one table, a 404 for anything unknown, a 401 for anything unauthorised, and no route that returns a default.
- [ ] **Sessions** — ids from `SecureRandom`, cookie parsing that cannot be fooled by a lookalike name, `HttpOnly` and `SameSite` set.
- [ ] **Escaping** — one escaper per context, applied at the boundary, with no trusted branch.
- [ ] **Logging** — one JSON line per request, carrying method, path and status; a request id if there is more than one service.
- [ ] **Shutdown** — stop accepting, drain, wait, and return whether the workers actually ended.
- [ ] **Acceptance** — a test that drives the service over a socket and asserts the negative cases, not just the happy path.
- [ ] **Packaging** — the module list measured by `jdeps`, never typed; the image contains no compiler.

## Key takeaways

- A capstone is mostly seams: the router meeting the session store, the handler meeting the escaper, the server meeting the pool, the program meeting its configuration.
- Configuration with provenance answers the question you actually have in production, which is "what made it choose that".
- A secret is protected by making the safe path the only path — redact in `printed()`, not at each call site.
- Validate configuration at startup, where the cost of being wrong is a restart.
- `synchronized` buys mutual exclusion *and* the happens-before edge that makes a write visible; without the second, the code mostly works.
- Ids from an atomic counter, never from `size() + 1`, which loses messages under exactly the load you cannot reproduce.
- JSON escaping and HTML escaping are different functions, and each output is unsafe in the other's context.
- A bounded queue plus a named rejection policy means the thirteenth request gets refused in microseconds instead of timing out after ninety seconds.
- A shutdown you do not verify is a shutdown you assume; return whether the workers ended.
- An acceptance test that drives the service over a socket and asserts the negative cases is the artefact that keeps the service correct after you stop looking at it.

## What to do next

Three directions, in increasing order of ambition.

1. **Add a real database.** Chapters 32 and 33 built a small engine behind the JDBC interfaces;
   swapping `Store` for a JDBC-backed version is the natural next step, and it is the change that
   forces you to decide what happens when the database is slow.
2. **Add a second route that talks to something else.** A service that calls another service is where
   timeouts, retries and circuit breakers become real, and none of those can be learned from a service
   that only talks to itself.
3. **Put it in a container and run two of them.** Two instances behind a load balancer is the smallest
   deployment that forces the question of where sessions live — and the answer, a shared store, is why
   the session map in this chapter is the one piece you would replace first.
"""

gen.write(TEMPLATE, BLOCKS)
