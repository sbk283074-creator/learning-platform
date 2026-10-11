---
chapter: 66
part: 10
title: Measuring and Scaling a Real Service
summary: A service modelled as a queue, so that latency becomes a count — percentiles against the mean, what a bounded queue really trades away, Little's law run rather than quoted, the load generator that measures itself, when a second thread is worth having and when it is not, work stealing against a shared queue, why SO_REUSEPORT cannot spread one client, what an accept backlog costs, and how a profile taken at one request at a time describes a program that does not exist.
minutes: 125
tags: [load-testing, latency, percentiles, throughput, little's-law, queueing, back-pressure, thread-pool, work-stealing, reuseport, backlog, rate-limiting, coordinated-omission, profiling, capacity]
---

Chapter 65 measured one program. This chapter measures a service, which is a
different thing: a service's performance is not a property of its code, it is a
property of its code *under a load*, and the load is usually the part nobody
wrote down.

The rule from the last chapter still holds, and it is the reason this chapter is
built the way it is. A duration cannot go in a fence. Latency is a duration, so
the chapter never prints one. What it prints instead is the model that produces
latency -- a queue, in ticks this program chooses -- and every number that comes
out of it is a count: how many requests waited, how deep the queue got, how many
connections landed on each process, how many threads the design created.

That is not a dodge. It is the same trade a real capacity plan makes. You cannot
promise a latency on a machine you have not bought yet; you can promise that at
this arrival rate the queue is stable and at that one it is not.

## A service is a queue

Every request that arrives while the server is busy waits, and the waiting is
where the interesting numbers live. Here is the smallest model that has them: one
server, arrivals on a schedule, and a service time that is usually two ticks and
occasionally two hundred. That last part is not decoration. A real server is
almost always fast and occasionally not -- a cache miss, a page fault, a garbage
collection, a lock held by a thread that got descheduled -- and the tail is what
users complain about.

```cpp run-files
/* ===== queue.cpp ===== */
@@QUEUE@@
```

```text
@@QUEUE_OUT@@
```

Read the first table and then the second. The median wait is zero and the p90 is
zero: nine requests in ten are served the moment they arrive. The p99 is 154
ticks and the worst is 195. The mean, 4.7 ticks, is a number no user ever
experienced -- it is 33 times smaller than the p99 and it is larger than the wait
of the 90 per cent of requests that never waited at all.

That is the whole argument against reporting an average latency, and it is a
count rather than an opinion: 228 of 5000 requests waited more than 10 ticks, and
those 228 requests are the entire difference between this service looking fine
and this service looking broken. An average over a distribution with a tail is a
statement about the middle of a distribution nobody is in.

## A bound is a trade, not a fix

The obvious response to a deep queue is to cap it. A bounded queue refuses work
it cannot hold, which is back-pressure, and the reason to do it is that a refusal
is a fast, honest failure while a long wait is a slow, dishonest one.

The interesting part is what the bound actually buys, and it is not what people
expect:

```cpp run
@@BOUNDED@@
```

```text
@@BOUNDED_OUT@@
```

Every bounded row has the same worst wait as the unbounded one: 195 ticks. The
bound does not shorten the stall, because the stall is the server's, not the
queue's. What the bound changes is how many requests are behind it -- 178 waiting
more than 50 ticks with no bound, 20 with a bound of 4, 5 with a bound of 1 --
and what it costs is refusals, 0, then 141, then 156.

So the sentence a bound lets you write is not "requests are faster". It is "at
most this many requests are ever exposed to the slow path, and the rest fail
immediately". That is a much better sentence, and it is the one the table
supports.

## Little's law is arithmetic

The queue above has three quantities worth knowing: the arrival rate, the time a
request spends in the system, and how many requests are in the system at once.
They are related by an identity -- the average number in the system equals the
arrival rate times the average time in it -- and the identity is worth
understanding as an identity rather than as a finding, because it cannot fail.

```cpp run
@@LITTLE@@
```

```text
@@LITTLE_OUT@@
```

The check the program makes is the honest one. The sum, over every tick, of how
many requests were in the system equals the sum, over every request, of how many
ticks it was in the system -- both are counts of the same thing, and if they
disagreed one of the two counters would be wrong. The `lambda*W` column is the
identity applied, and it agrees with the measured mean to the second decimal
because it is the same arithmetic in a different order.

What makes it useful is the last three lines. The mean number in the system falls
by a factor of 18 as the load drops; the *peak* falls by a factor of 5. Sizing a
worker pool to the mean is the mistake this table exists to prevent, and the
reason is not that the mean is wrong. It is that the mean tracks the load and the
peak tracks the stall, and the stall is not something you can average away.

## The load generator is part of the measurement

Everything so far has been the server. A load test has a second program in it,
and it is the one you wrote.

The most common way to get a load test wrong is to have it wait for each response
before sending the next request. That is what a real user does, and it is exactly
what makes the measurement blind: a generator that is waiting cannot send a
request, so it cannot observe what happens to a request sent during a stall. The
name for the resulting error is coordinated omission, and the fix is to count how
many requests the generator *failed to issue*.

```cpp run
@@CLOSED@@
```

```text
@@CLOSED_OUT@@
```

Three generators, one server. The open loop issues on a schedule and reports a
p50 of 2 and a p99 of 180. The closed loop with one request in flight reports a
p99 of **2** and a worst case of 2: it never saw the stall at all, because during
every stall it had exactly one request outstanding and no way to send another.
The closed loop with eight in flight did better and still reported 0 requests
over 100 ticks, out of 4200 -- because its eight requests were the only ones it
could have.

The column that names the problem is `issued/stall`. The open loop put 99
requests on the wire during the three pauses. The closed loop put none, and no
amount of running it longer will make it put one there. A load test's latency
percentiles describe the requests the generator chose to send; the ones it did
not send are the ones you were trying to measure.

:::pitfall The load test that measured the laptop

A generator that is waiting for responses is not idle. It is running a client:
serialising the request, reading the response, parsing it, recording a sample.
That work competes with the server for the same cores if you run both on one
machine, and it is easy to build a generator that costs more per request than the
server does.

The tell is a throughput number that stops rising when you add connections. The
tempting reading is that the server has reached its capacity. The honest reading
is that you have reached yours, and the way to tell them apart is to count the
generator's own work per request and compare it with the server's. If the
generator's is larger, the number on your chart is a fact about your laptop.

:::

## When one thread is enough

Threads are usually discussed as a way to make things faster, which is the least
interesting thing about them. The question that matters for a service is when a
second worker is worth having at all, and the answer depends entirely on the
shape of the work rather than on its amount.

```cpp run
@@THREADS@@
```

```text
@@THREADS_OUT@@
```

Two workloads, four worker counts, one server. The uniform workload is answered
identically by one worker and by eight: 338 requests, no queue, no request ever
waiting. Adding threads there buys nothing, and it costs a lock, a wakeup, and a
class of bug that does not exist in the single-threaded version. The skewed
workload is the other case: with one worker, 152 of 335 requests waited more than
20 ticks and the worst waited 91; with two, the queue never forms at all.

There is a second lesson in the same table, and it is the one that trips people
up. Both workloads answer the same number of requests whether they have one
worker or eight. The run is long enough that the queue drains either way, so the
*throughput* is identical and what the second worker changes is *when* each
request was answered. Latency and throughput are not the same measurement, and a
table that only counts completions cannot see the difference.

## Handing out the work

Once there is more than one worker, something has to decide which one gets the
next task. There are three designs in common use, and they differ by a factor of
three in the number of ticks they waste:

```cpp run
@@MAKESPAN@@
```

```text
@@MAKESPAN_OUT@@
```

A thousand tasks on four workers, with a hundred consecutive expensive ones in
the middle. Round-robin hands every worker the same load -- 725 ticks each, zero
idle -- because the expensive tasks are spread across all four. Contiguous
partitions give one worker 2150 ticks and another 250, and waste 5700 worker-ticks
waiting: nearly twice the 2900 ticks of actual work in the whole problem.

The shared queue is the surprise. It is a single contended counter, the design
everyone reaches for a lock-free queue to avoid, and it is optimal here: 725
ticks, the same as the perfectly balanced partition. Work stealing, which is what
the sophisticated answer is, finishes in 730 -- five ticks worse, because the
steal has to be noticed before it can happen.

The lesson is not that one of these is right. It is that the amount of imbalance
is a count you can compute before you write the code, and that the difference
between a good design and a bad one here is 2150 ticks against 725 while the
difference between the good design and the clever one is five.

## A pool is a count of threads

The other thing a pool changes is countable in a single number, and it is the
number that shows up in `ps` rather than in a profile:

```cpp run
@@POOL@@
```

```text
@@POOL_OUT@@
```

Two thousand tasks. The pool creates four threads; the thread-per-task version
creates two thousand. Both produce the same checksum, and the block asserts that
by comparing against the same computation done on one thread -- a pool that
answers quickly and wrongly is not a faster pool.

The counter is worth looking at too. Two thousand tasks, two thousand claims on
the shared counter, one per task. That is the entire synchronisation cost of the
pool, and it is a count, so the question "how much does the shared counter cost"
has an answer that does not depend on which machine you ask: it costs one atomic
per task, and the alternative costs one thread per task.

## Spreading connections over processes

The way to use more than one core for a network service without writing any
concurrency at all is to run several processes and let the kernel choose between
them. On Linux that is `SO_REUSEPORT`, and it is not a load balancer:

```cpp run
@@REUSEPORT@@
```

```text
@@REUSEPORT_OUT@@
```

Twenty thousand connections over four listening sockets, in four client
populations. With twenty thousand distinct source ports the four listeners get
4853 to 5153 connections each -- a peak-to-peak spread of 300, which is 6 per
cent of the mean, and about as even as a hash gets. With 200 ports the busiest listener takes 1.10 times the mean. With 16
ports, 1.25 times.

And with one port, 20000 of the 20000 connections land on a single listener,
because the kernel hashes the connection's four-tuple and the four-tuple is the
same every time. That is the row to remember. `SO_REUSEPORT` spreads *clients*,
not connections, and a client behind a NAT, or a proxy that reuses its upstream
port, or a load generator with a fixed source port, is one client no matter how
many connections it opens.

## The backlog is a queue the kernel owns

Before your application sees a connection, the kernel has already accepted it and
put it in a queue. That queue has a length -- the backlog -- and when it is full
the kernel does not block the client. It drops the connection, and the client
finds out by timing out and trying again.

```cpp run
@@BACKLOG@@
```

```text
@@BACKLOG_OUT@@
```

A burst of 500 connections, then a quiet trickle, with the application accepting
one every four ticks. A backlog of 1 refuses 375 of the 1050 arrivals and its
worst queue wait is 3 ticks. A backlog of 64 refuses 312 and queues for 255. A
backlog of 1024 refuses nothing at all, and its worst wait is **1503 ticks** --
three times as long as the burst that filled the queue took to arrive.

That is the trade, and it is the same trade as the bounded queue earlier in the
chapter with one extra twist: a client that has already timed out is still
occupying a slot in your queue. A large backlog does not make the server faster.
It converts a refusal the client could act on into a wait the client cannot.

:::warning A bigger backlog is not a bigger server

The reflex when connections are refused is to raise the backlog, and the table
above is the reason that reflex is wrong more often than it is right. A backlog
does not create capacity; it creates somewhere for the overflow to sit while the
application fails to keep up. Every request in that queue is a client that has
already given up.

Raise the backlog when the bursts are short and the steady rate is comfortable --
that is what it is for. Raise it when the steady rate is already above what the
application can serve, and you have bought a longer timeout and a queue of
abandoned work.

:::

## What the profile sees under load

A profile taken at one request at a time describes a program that does not exist
in production, and the reason is countable.

```cpp run
@@MIX@@
```

```text
@@MIX_OUT@@
```

Two hundred and fifty-six requests in flight, each doing a hundred ticks of its
own work and ten ticks inside a lock. With one lock, the waiting is 12.8 times
the own work, and the own work is 7.2 per cent of the total. The program a
profiler sees here is a program about a lock.

The rest of the table is the fix, and it is the same fix in every row: shard the
lock, and give each request to a shard by its index. Two shards halve the worst
wait, four quarters it, and 256 removes the waiting entirely -- at which point the
own work is 90.9 per cent of the total again. The own work column never moves:
25,600 ticks in every row. Only the contention changes.

So the hot spot a profiler reports is not a property of the code. It is a
property of the code *and the load*, and a profile taken at a concurrency you do
not run at is a measurement of a different program.

## Measuring the generator

The pitfall above is worth a number, because it is the failure mode that wastes
the most time: a load test that reports a plateau and a conclusion drawn from it.

```cpp run
@@GENERATOR@@
```

```text
@@GENERATOR_OUT@@
```

One generator core shared by all the virtual users, one server core, eight
generator ticks per request and four server ticks per request. One user completes
181 requests and leaves the server 36 per cent busy. Two users complete 249 and
leave the server 50 per cent busy. Four users complete 249. Eight complete 249.
Sixteen complete 249.

You went from two users to sixteen -- eight times the load -- and the number did
not move. That is what a
generator bottleneck looks like from the outside, and the diagnosis is in the
second column: the generator is 100 per cent busy from two users onwards, and the
ratio of the two costs -- eight to four -- is exactly the number of users at which
it happens. The server can do 500 requests in the 2000 ticks; it is asked to do
249, because that is all the generator can build.

:::scenario The launch that was fine until the retry storm

A service is load-tested at 200 requests a second and passes with room to spare.
On launch day it falls over at 150. Nothing about the code changed, the load test
is re-run against the same build and passes again, and the incident review
concludes that the load test was not representative.

The load test was representative of one thing: 200 requests a second arriving
evenly. What production did was different in a way the load test could not
express. A dependency was slow for forty seconds, so every client that timed out
retried, so the arrival rate tripled at the exact moment the server was least able
to absorb it. The steady state was never the problem. The problem was the shape of
the arrival process during a stall, and an evenly-spaced load test cannot produce
that shape.

:::solution

Two things follow, and both are measurements rather than opinions.

The first is that the load test should include the shape, not just the rate. The
queue model in this chapter makes that easy to see: with arrivals every six ticks
the deepest queue is 33 and the worst wait is 195 ticks; add a second, slower
client population and the deepest queue grows without the average rate moving.
The number to put in the test plan is not "200 requests a second" but "200
requests a second, and 600 for forty seconds after any timeout".

The second is that a retry storm is a feedback loop, and a feedback loop has to
be bounded on the client side. A client that retries immediately converts a
forty-second stall into a forty-second overload, and it does it again on the next
retry. The defence is the same shape as the bounded queue earlier in the chapter:
cap what you will hold, refuse the rest fast, and make the client back off rather
than queue. The server-side count that tells you it is working is the refusal
rate -- it should spike during the stall and return to zero immediately after,
which is a shape a bounded queue produces and an unbounded one cannot.

:::

## Key takeaways

- **An average latency describes the middle of a distribution nobody is in.**
  With a median wait of 0 ticks and a p99 of 154, the mean of 4.7 is larger than
  the wait of the 90 per cent who never waited, and 33 times smaller than the
  p99.
- **A bound does not shorten the stall; it shortens the queue behind it.** The
  worst wait stayed at 195 ticks at every bound from 1 to unbounded, while the
  requests waiting over 50 ticks fell from 178 to 5 and the refusals rose from 0
  to 156.
- **Little's law is an identity, not a finding.** The sum over ticks of the number
  in the system equals the sum over requests of the time in it, and the identity
  is what lets you get the third number from the two you can measure.
- **The mean tracks the load and the peak tracks the stall.** Over a twenty-fold
  range of arrival rates the mean number in the system fell by 18 and the peak
  fell by 5, so a pool sized to the mean queues at every rate.
- **A generator that waits for a response cannot see a stall.** The open loop
  issued 99 requests during the three pauses and reported a p99 of 180 ticks; the
  closed loop issued none, and reported 2.
- **A second thread is worth having only when the work is uneven.** The uniform
  workload was answered identically by one worker and eight; the skewed one went
  from 152 requests waiting over 20 ticks to none.
- **The gap between a good scheduler and a bad one is bigger than the gap between
  a good one and a clever one.** Contiguous partitions wasted 5700 worker-ticks
  against round-robin's zero, while work stealing was 5 ticks behind the shared
  queue.
- **A pool is a count of threads.** Four threads for two thousand tasks against
  two thousand, at a cost of one atomic per task.
- **`SO_REUSEPORT` spreads clients, not connections.** Twenty thousand
  connections from one source port all land on one listener, because the
  four-tuple hash is the same every time.
- **A backlog converts refusals into waits.** A backlog of 1024 refused nothing
  and queued for 1503 ticks, longer than the burst that filled it took to arrive.
- **A profile taken at one request at a time describes a different program.**
  With 256 requests in flight the own work is 7.2 per cent of the total; sharded
  256 ways it is 90.9 per cent, and the own work column never changes.

## Practice

- [ ] Model a service as a queue and report its wait distribution as percentiles
      rather than as a mean, and count how many requests waited more than a
      threshold you chose.
- [ ] Add a bound to that queue and find the capacity at which the refusals and
      the long waits cross over.
- [ ] Run the same server under an open-loop and a closed-loop generator, and
      report the p99 each one produces together with the number of requests each
      one failed to issue.
- [ ] Hand a thousand unevenly-costed tasks to four workers three ways, and
      report the makespan and the idle time of each.

## Solutions

:::solution Exercise 1

Percentiles need a definition before they can be compared, and the definition
matters most at the ends. The one used here is nearest rank: the smallest value
at or above the p-th percentile. It is exact for every `p` and every `n`, which a
"interpolate between two samples" definition is not.

```cpp run
@@RATELIMIT@@
```

```text
@@RATELIMIT_OUT@@
```

Two limiters, both set to ten requests per hundred ticks. The token bucket has a
bucket of ten tokens refilled one every ten ticks; the fixed window counts
requests and resets the counter every hundred ticks. Both grant 40 requests over
the run and refuse 279, so they are the same limiter in the long run.

They are not the same limiter. The arrival pattern has a burst of ten at tick 99
and another at tick 100, and that is exactly where the two disagree: the token
bucket grants 10 and then 1, because it has just emptied and refills slowly, while
the fixed window grants 10 and then 10, because tick 100 starts a new window and
the counter is back to zero. Twenty grants in two ticks is twice the configured
limit.

The lesson generalises past rate limiting: a limit enforced on a quantity that is
reset is a limit on two quantities, and the boundary is where it is twice as
large as it says. The token bucket's largest burst is its capacity, and that is
the number to write in the documentation.

:::

:::solution Exercise 2

The reason the counts in this chapter can be evidence is that they do not move
when the machine does. That is a claim, so it is worth checking rather than
asserting: build the queue model twice, at two optimisation levels, and compare
the two transcripts byte for byte.

```sh run-project
@@SH_REPEAT@@
```

```text
@@REPEAT_OUT@@
```

Both comparisons pass. The `-O2` build of the model prints the same 195 ticks of
worst wait as the `-O0` build, and a second run of the same binary is identical
to the first. The optimiser is free to delete the loop that produced these
numbers, and it is free to reorder it; what it cannot do is change what the queue
did, because the queue is arithmetic on a schedule the program chose.

That is the property a duration does not have, and it is why this chapter's
tables are counts. A timing would have moved between those two builds -- that is
the point of building them -- and a chapter whose numbers move is a chapter that
is wrong on somebody else's machine.

:::

:::solution Exercise 3

Utilisation is the fraction of the time the server was busy, and it is the number
on every capacity dashboard. Sweeping it exactly shows why it is a bad one:

```cpp run
@@KNEE@@
```

```text
@@KNEE_OUT@@
```

Arrivals every eight ticks leave the server 27.4 per cent busy and the mean queue
at 0.39 requests. Arrivals every three ticks leave it 72.9 per cent busy and the
mean queue at 6.42. The utilisation moved by a factor of 2.7 and the queue moved
by a factor of 16.5.

The reason is that utilisation is a ratio and the queue is a residual. Doubling
the arrival rate does not double the waiting, because the waiting is what is left
over after the service -- and near the point where the arrival rate approaches
the service rate, the leftover is the whole thing. A dashboard that shows 73 per
cent busy looks like it has room, and the queue behind it is sixteen times the
one at 27 per cent. The number that would have told you is the queue depth, or
the fraction of requests that waited, and both are counts.

:::

:::solution Exercise 4

A server's work per request divides into calls made once per connection and calls
made once per request. Keeping connections open changes only the first, and the
arithmetic of that change is the whole argument for connection reuse:

```cpp run
@@KEEPALIVE@@
```

```text
@@KEEPALIVE_OUT@@
```

Ten thousand requests, four calls to set up and tear down a connection and two
per request. One connection per request costs 60,000 calls: 40,000 of them
connection setup, 20,000 of them the requests themselves. One connection for the
whole run costs 20,004.

The per-request column is the one to notice, because it is the same in every row:
20,000 calls, whatever the connection count. Connection reuse removes two thirds
of the total work here, and it removes exactly none of the per-request work. So
it is worth doing once, it is worth measuring once, and it will not make a slow
handler fast. The numbers say that in a way that "keep-alive is good practice"
does not.

:::
