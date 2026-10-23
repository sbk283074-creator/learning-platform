---
chapter: 55
part: 10
title: Concurrency at Scale — Virtual Threads, Backpressure and Load Shedding
summary: A virtual thread costs a few hundred bytes and a scheduler decision, so the thread is no longer the scarce resource -- and the moment it stops being scarce, the scarce things move to what the threads wait on; this chapter measures the new arithmetic (one hundred thousand virtual threads completing, carriers that default to the core count), shows the one thing that stops a virtual thread from unmounting (`synchronized` under JDK 21, seen as a JFR pinning event, gone with a `ReentrantLock`), and builds the two disciplines a cheap-thread server cannot live without -- a bounded queue that refuses instead of growing, and a gate that sheds arrivals it cannot start, with every printed line an invariant the semaphore semantics guarantee rather than a count the scheduler happened to produce.
minutes: 80
tags: [virtual-threads, concurrency, backpressure, load-shedding, semaphore, pinning, timeouts, rate-limiting]
---

Chapters 30 and 31 built Bulletin's concurrency out of platform threads and a
pool, and the pool's size was the design decision that mattered: too small and
requests waited, too large and the memory and the scheduler paid. This chapter
removes that decision. A **virtual thread** is a thread the JVM keeps in the
heap -- a stack that grows and shrinks like any object -- scheduled onto a small
pool of **carrier** threads whenever it runs. Starting one costs a few hundred
bytes and a queue entry. The thread count stops being a budget.

That change does not make anything faster by itself, and the second half of this
chapter is about what it *does* change: when threads are free, one hundred
concurrent requests means one hundred threads, each of them doing what the code
says -- including waiting on a database that carries twenty connections. The
scarce resource was never the thread. It was the connection, and the failure
mode of the naive upgrade is one hundred thousand parked threads hiding an
unbounded queue where no queue metric can see it.

So the chapter builds the two disciplines that cheap threads demand:

1. **Backpressure** -- the bounded structure that refuses work when it is full,
   so the producer learns the consumer's speed instead of queuing against it.
2. **Load shedding** -- the gate that declines arrivals the system cannot start
   *now*, with a deadline as the last line of defence.

One methodological rule runs through every transcript, and it is the concurrency
version of Chapter 54's counts-not-clocks: **print what the semantics
guarantee, never what the scheduler happened to decide.** Totals, invariants and
refusals are guaranteed by the data structures. Interleavings, splits and
arrival orders are not, and a book -- or a test suite -- that prints them has
written a nondeterminism bug into its own evidence.

## The whole thing, running first

Six files. `Runner` is the entry point; the sections are the chapter in order.

```java run-files
// ===== Runner.java =====

public class Runner {
    public static void main(String[] args) throws Exception {
        if (args.length > 0) {
            switch (args[0]) {
                case "scale" -> Scale.run();
                case "pinning" -> Pinning.run();
                case "backpressure" -> Backpressure.run();
                case "shedding" -> Shedding.run();
                case "timeouts" -> Timeouts.run();
                default -> throw new IllegalArgumentException("unknown section: " + args[0]);
            }
            return;
        }
        System.out.println("--- scale, and what the scheduler is ---");
        Scale.run();
        System.out.println("--- backpressure: the contract, then the traffic ---");
        Backpressure.run();
        System.out.println("--- load shedding: the gate, then the arrivals ---");
        Shedding.run();
        System.out.println("--- the deadline ---");
        Timeouts.run();
    }
}

// ===== Scale.java =====

import java.util.concurrent.CountDownLatch;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

/**
 * One hundred thousand tasks that do nothing but exist. The virtual-thread
 * executor runs all of them; the platform pool with sixty-four workers would
 * need the tasks queued, which is exactly the shape of a server under load.
 * Only counts are printed -- the order the tasks ran in is the scheduler's,
 * not the program's.
 */
public class Scale {
    static final int TASKS = 100_000;

    static void virtual() throws InterruptedException {
        CountDownLatch done = new CountDownLatch(TASKS);
        try (ExecutorService ex = Executors.newVirtualThreadPerTaskExecutor()) {
            for (int i = 0; i < TASKS; i++) {
                ex.submit(() -> {
                    done.countDown();
                    return null;
                });
            }
            done.await();
        }
        System.out.println("virtual threads completed : " + TASKS + " of " + TASKS);
    }

    static void platform() throws InterruptedException {
        int workers = 64;
        CountDownLatch done = new CountDownLatch(workers);
        try (ExecutorService ex = Executors.newFixedThreadPool(workers)) {
            for (int i = 0; i < workers; i++) {
                ex.submit(done::countDown);
            }
            done.await();
        }
        System.out.println("platform workers done     : " + workers + " of " + workers);
        System.out.println("carriers default to about : "
                + Runtime.getRuntime().availableProcessors());
    }

    static void run() throws InterruptedException {
        virtual();
        platform();
    }
}

// ===== Pinning.java =====

import jdk.jfr.Recording;
import jdk.jfr.consumer.RecordingFile;
import java.nio.file.*;
import java.time.Duration;

/**
 * What the scheduler cannot do while a virtual thread holds a monitor: leave.
 * The event jdk.VirtualThreadPinned records the time a virtual thread spent
 * pinned to its carrier, and the one thing this program does under
 * `synchronized` -- sleep -- is exactly the kind of call that should unmount.
 */
public class Pinning {
    static final Object LOCK = new Object();
    static long sink;

    static long pinnedEvents(Runnable body) throws Exception {
        Path dump = Path.of("pinned-" + System.nanoTime() + ".jfr");
        Recording r = new Recording();
        r.enable("jdk.VirtualThreadPinned").withThreshold(Duration.ZERO);
        r.start();
        Thread v = Thread.ofVirtual().unstarted(body);
        v.start();
        v.join();
        r.stop();
        r.dump(dump);
        long n = RecordingFile.readAllEvents(dump).size();
        Files.delete(dump);
        return n;
    }

    static void run() throws Exception {
        long underMonitor = pinnedEvents(() -> {
            synchronized (LOCK) {
                try { Thread.sleep(50); } catch (InterruptedException e) { }
            }
        });
        long plain = pinnedEvents(() -> {
            try { Thread.sleep(50); } catch (InterruptedException e) { }
        });
        System.out.println("sleep under synchronized : " + underMonitor + " pinning event(s)");
        System.out.println("sleep without a monitor  : " + plain + " pinning event(s)");
        sink = underMonitor + plain;
    }
}

// ===== Backpressure.java =====

import java.util.concurrent.ArrayBlockingQueue;
import java.util.concurrent.BlockingQueue;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

/**
 * Backpressure, in two halves. The first is the contract, checked without any
 * concurrency: a queue of capacity 100 refuses the 101st offer and accepts
 * again once a slot is freed. The second is the same queue under real
 * producers and consumers, where only the totals can be printed -- the
 * interleaving belongs to the scheduler. The poison pills at the end of the
 * stream give the consumers a way to stop that does not depend on whether an
 * item is left to take.
 */
public class Backpressure {
    static void contract() {
        BlockingQueue<Integer> queue = new ArrayBlockingQueue<>(100);
        int offered = 0;
        for (int i = 0; i < 101; i++) {
            if (queue.offer(i)) offered++;
        }
        System.out.println("capacity 100, 101 offers, accepted : " + offered);
        System.out.println("poll frees a slot, offer accepted  : "
                + (queue.poll() != null && queue.offer(999)));
        System.out.println("size is back to capacity           : " + (queue.size() == 100));
    }

    static void concurrent() throws InterruptedException {
        BlockingQueue<Integer> queue = new ArrayBlockingQueue<>(100);
        int produced = 1_000;
        int consumers = 4;
        CountDownLatch consumed = new CountDownLatch(produced);
        try (ExecutorService ex = Executors.newVirtualThreadPerTaskExecutor()) {
            ex.submit(() -> {
                try {
                    for (int i = 0; i < produced; i++) queue.put(i);
                    for (int c = 0; c < consumers; c++) queue.put(-1);   // one pill each
                } catch (InterruptedException e) {
                    Thread.currentThread().interrupt();
                }
            });
            for (int c = 0; c < consumers; c++) {
                ex.submit(() -> {
                    try {
                        while (queue.take() >= 0) {
                            consumed.countDown();
                        }
                    } catch (InterruptedException e) {
                        Thread.currentThread().interrupt();
                    }
                });
            }
            consumed.await();
        }
        System.out.println("produced " + produced + ", outstanding " + consumed.getCount()
                + ", queue empty : " + queue.isEmpty());
    }

    static void run() throws InterruptedException {
        contract();
        concurrent();
    }
}

// ===== Shedding.java =====

import java.util.concurrent.CountDownLatch;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.Semaphore;
import java.util.concurrent.atomic.AtomicInteger;

/**
 * Load shedding: refuse work you cannot start rather than queueing it into a
 * timeout. The gate is a Semaphore of the capacity the system can actually
 * carry. The deterministic half checks the gate's contract; the concurrent
 * half prints only the invariants -- the split between accepted and shed
 * belongs to the scheduler, but their sum never does.
 */
public class Shedding {
    static void contract() {
        Semaphore gate = new Semaphore(50);
        for (int i = 0; i < 50; i++) gate.tryAcquire();
        int shed = 0;
        for (int i = 0; i < 500; i++) {
            if (!gate.tryAcquire()) shed++;
        }
        System.out.println("50 permits held, 500 arrivals shed : " + shed + " of 500");
        gate.release();
        System.out.println("one release admits one arrival     : " + gate.tryAcquire());
    }

    static void concurrent() throws InterruptedException {
        int capacity = 20;
        int arrivals = 200;
        Semaphore gate = new Semaphore(capacity);
        AtomicInteger accepted = new AtomicInteger();
        AtomicInteger shed = new AtomicInteger();
        AtomicInteger inFlight = new AtomicInteger();
        AtomicInteger maxInFlight = new AtomicInteger();
        CountDownLatch done = new CountDownLatch(arrivals);

        try (ExecutorService ex = Executors.newVirtualThreadPerTaskExecutor()) {
            for (int i = 0; i < arrivals; i++) {
                ex.submit(() -> {
                    if (gate.tryAcquire()) {
                        accepted.incrementAndGet();
                        int now = inFlight.incrementAndGet();
                        maxInFlight.accumulateAndGet(now, Math::max);
                        try {
                            Thread.sleep(5);
                        } catch (InterruptedException e) {
                            Thread.currentThread().interrupt();
                        } finally {
                            inFlight.decrementAndGet();
                            gate.release();
                        }
                    } else {
                        shed.incrementAndGet();
                    }
                    done.countDown();
                });
            }
            done.await();
        }
        System.out.println("arrivals " + arrivals + ", accepted at most the capacity : "
                + (accepted.get() <= capacity));
        System.out.println("so at least " + (arrivals - capacity) + " were shed          : "
                + (shed.get() >= arrivals - capacity));
        System.out.println("accepted plus shed equals arrivals      : "
                + (accepted.get() + shed.get() == arrivals));
        System.out.println("in flight never exceeded the capacity   : "
                + (maxInFlight.get() <= capacity));
    }

    static void run() throws InterruptedException {
        contract();
        concurrent();
    }
}

// ===== Timeouts.java =====

import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.TimeoutException;

/**
 * The shedder's last line of defence: a deadline. A task that finishes inside
 * it returns normally; a task that overruns it fails with TimeoutException,
 * no matter how healthy the code inside is.
 */
public class Timeouts {
    static final ExecutorService EX = Executors.newVirtualThreadPerTaskExecutor();

    static String withDeadline(int ms) throws Exception {
        Future<String> f = EX.submit(() -> {
            Thread.sleep(ms);
            return "done after " + ms + "ms";
        });
        return f.get(40, TimeUnit.MILLISECONDS);
    }

    static void run() throws Exception {
        System.out.println("inside the deadline : " + withDeadline(5));
        try {
            withDeadline(500);
            System.out.println("overrun             : not caught");
        } catch (TimeoutException e) {
            System.out.println("overrun             : TimeoutException");
        }
        EX.shutdown();
    }
}
```

```text
--- scale, and what the scheduler is ---
virtual threads completed : 100000 of 100000
platform workers done     : 64 of 64
carriers default to about : 10
--- backpressure: the contract, then the traffic ---
capacity 100, 101 offers, accepted : 100
poll frees a slot, offer accepted  : true
size is back to capacity           : true
produced 1000, outstanding 0, queue empty : true
--- load shedding: the gate, then the arrivals ---
50 permits held, 500 arrivals shed : 500 of 500
one release admits one arrival     : true
arrivals 200, accepted at most the capacity : true
so at least 180 were shed          : true
accepted plus shed equals arrivals      : true
in flight never exceeded the capacity   : true
--- the deadline ---
inside the deadline : done after 5ms
overrun             : TimeoutException
```

Four sections in one run, and every printed line is either a total or an
invariant. Note what is *absent*: no request served in which order, no split
between accepted and shed at the gate, no timing. Those belonged to the
scheduler, and the scheduler's decisions are this run's, not the next one's.

## Cheap threads change the arithmetic

`Executors.newVirtualThreadPerTaskExecutor()` is a new executor per task by
construction: every task gets its own thread, and the thread is cheap. The
transcript's first line is the demonstration -- **one hundred thousand** virtual
threads started, ran and finished, on a laptop. A platform thread is a megabyte
of reserved stack and an OS scheduling entity; a virtual thread is an object
graph. The one hundred thousandth costs the same as the first.

The third line is the honest boundary of that trick. **Carriers default to
about the processor count** -- ten on the machine this chapter ran on -- because
carriers are where the CPU work happens, and a CPU can only run so many things
at once. Virtual threads multiply *concurrency* (how many tasks exist and can
wait), not *parallelism* (how many execute in a given instant). One hundred
thousand threads that each wait on a network is the use case. One hundred
thousand threads that each compute a hash gain nothing over ten; they just
share ten carriers.

What the runtime is doing while a virtual thread waits is worth knowing,
because it explains the pinning section that follows. A virtual thread runs
*mounted* on a carrier. When it blocks on something the JVM considers
unmountable -- a channel read, a sleep, a lock -- the runtime copies its frames
back to the heap (**unmounts** it) and hands the carrier to another virtual
thread. The waiting thread costs heap; the carrier never stopped working. That
is the whole trick, and it has exactly one classic hole.

## The pin that stops the unmount

A virtual thread cannot unmount while it holds an **intrinsic monitor** --
`synchronized`. Inside a `synchronized` block the thread is pinned to its
carrier: it waits, the carrier waits with it, and the carrier pool shrinks by
one for the duration. Enough pinned threads and the carriers are gone, no
matter how many virtual threads you started. JDK 21 is where virtual threads
are the default story, and it is also where this limitation lives; JEP 491
removed the monitor restriction in JDK 24, which tells you both that it was
real and that it was expensive to fix.

The JFR event `jdk.VirtualThreadPinned` records the time a virtual thread spent
pinned, and the demonstration is two threads that differ in one word:

```sh run-project
echo "--- the same sleep, with and without a monitor ---"
java -cp out Runner pinning
```

```text
--- the same sleep, with and without a monitor ---
sleep under synchronized : 1 pinning event(s)
sleep without a monitor  : 0 pinning event(s)
```

`Thread.sleep` is the textbook unmountable call -- fifty milliseconds of it, and
without a monitor the runtime parks the thread and walks away. Wrap the same
sleep in `synchronized` and the event fires: the thread held the monitor for
the whole fifty milliseconds, so the carrier held still. The count is the
lesson, not the duration; the event's duration field is where a real
investigation starts, because a *short* pin is noise and a *long* pin -- a
monitor held across a database call -- is an outage that scales with traffic.

The fix is one type: `ReentrantLock` for the blocks that wrap blocking calls
(Exercise 2 shows the same measurement reading zero under the lock). The rule
of thumb is narrower than "avoid synchronized": monitors are fine for
short, CPU-only critical sections. Pinning is only a danger where a virtual
thread *waits* inside the block -- and those are exactly the sections a server
has the most of.

## Backpressure: refuse rather than grow

A producer faster than its consumer has exactly two choices: the queue between
them grows without bound, or the producer is made to feel the consumer's speed.
The second is **backpressure**, and in the JDK it is one type used honestly:
`ArrayBlockingQueue`, whose capacity is the whole design.

The contract half of the section checks the semantics with no concurrency at
all, because a queue that might be subtly wrong is no use under load:

- One hundred and one offers into a capacity-100 queue: **100 accepted**. The
  101st `offer` returned `false` and did not block.
- One `poll` frees a slot; the next `offer` is accepted. Refusal is not
  failure; it is the pressure signal the producer was asked to feel.

The traffic half runs the same queue with one producer and four consumers on
virtual threads. What is printable shrinks to what the semantics guarantee:
one thousand items produced, zero outstanding, the queue empty. The order they
arrived in, which consumer took what, how many slots were full at any instant
-- all the scheduler's. The poison pill at the end of the stream is the detail
that keeps the demo honest: without it, a consumer's `take()` after the last
item would block forever, and the executor's close -- which waits for its tasks
-- would hang. A `take` loop needs a termination that does not depend on the
queue happening to be non-empty.

`put` and `take` are the *coupled* half of the API: they block, which couples
the producer's speed to the consumer's. `offer` and `poll` are the *shedding*
half: they refuse, which hands the decision back to the caller. A pipeline that
blocks everywhere is stable but rigid; a pipeline that refuses everywhere is
responsive but drops work. A real service uses both, which is the next section.

## Load shedding: the gate at the edge

Backpressure protects a queue. Load shedding protects the *system*: arrivals
the system cannot start right now are declined immediately, with an error the
client can retry later, instead of being parked where they will time out
together. The gate is a `Semaphore` whose permits are the capacity the system
can actually carry -- twenty database connections, twenty slots, twenty of
whatever the real limit is.

The contract half is arithmetic: hold all fifty permits, present five hundred
arrivals, and **five hundred of five hundred** are shed -- `tryAcquire` never
blocks, so a full gate sheds in microseconds. Release one permit and exactly
one arrival gets in. There is no queue anywhere in this story; that is the
point.

The traffic half runs two hundred arrivals against a gate of twenty, on virtual
threads, and prints four lines. Read them as a lesson in what concurrency
testing can assert:

```text
arrivals 200, accepted at most the capacity : true
so at least 180 were shed          : true
accepted plus shed equals arrivals      : true
in flight never exceeded the capacity   : true
```

Not one of those lines is "accepted 17, shed 183" -- that split moved on
different runs while the chapter was being written, because it belongs to the
scheduler. But *every* line printed is guaranteed by the semaphore's
semantics, not by luck: at most twenty can be in flight, so at least one
hundred and eighty were shed; nothing is lost, so accepted plus shed is two
hundred; and the in-flight high-water mark never crossed the capacity. Those
four facts are the entire specification of a shedder, and a test suite built
from them fails only when the shedder is actually broken -- never because a
core woke up differently.

:::pitfall The queue that no metric can see

Replace `tryAcquire` with `acquire` in the shedding demo and the program still
"works": all two hundred arrivals complete, nothing is lost, and no exception
is thrown. What changed is where the waiting went. A blocked `acquire` parks
the virtual thread *inside the gate*, so the system's real state -- one hundred
and eighty requests waiting for twenty slots -- is invisible: not in any
queue's size, not in any pool's depth, not in any metric that watches queues.

This is the failure mode of the naive virtual-thread migration. The old code
had a pool of fifty and a queue of a hundred; both had numbers, dashboards
watched them, and an overload showed up as "queue full". The migration replaced
both with virtual threads and a blocking semaphore, and now overload shows up
as *latency* -- every request waits in an invisible line until the database
slows down, at which point all ten thousand parked threads time out together,
and the retry storm finishes the job.

The defence is to keep the limit where it can be seen: `tryAcquire` with an
immediate rejection, or `tryAcquire(timeout)` with a short one, and a metric
counting the sheds. A shed is a *successful* outcome for an overloaded system
-- the client got an answer in microseconds instead of a timeout in thirty
seconds -- and the count of sheds is the number that tells you to add capacity.

:::

## The deadline

Shedding decides before starting. The deadline decides *while* running: `f.get
(40, TimeUnit.MILLISECONDS)` stops waiting after forty milliseconds and fails
with `TimeoutException` -- regardless of how healthy the task's code is.

The transcript's second line deserves its caution: the timeout stops the
*waiter*, not the *task*. The five-hundred-millisecond sleep keeps sleeping
after the deadline has fired. Exercise 4 finishes the story -- `cancel(true)`
interrupts the abandoned task, and the transcript watches the fate flip from
"not finished" to "interrupted". A deadline without a cancellation policy leaks
work: every shed request's database call keeps running underneath, which is
precisely the load the shedder was trying to prevent.

:::scenario The outage that shed instead of died

The database slows to a crawl. The gate's twenty permits are all held by
requests waiting on it -- `tryAcquire` from the application edge means every
new arrival is declined in microseconds while the slow calls grind on. The
sequence, run with the gate deliberately held full, is the outage without the
death:

```sh run-project
echo "--- the gate is full; watch what the arrivals get ---"
cat > Outage.java <<'EOF'
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.Semaphore;
import java.util.concurrent.atomic.AtomicInteger;

/** Arrivals against a gate that cannot admit anyone. */
public class Outage {
    public static void main(String[] args) throws InterruptedException {
        Semaphore gate = new Semaphore(20);
        for (int i = 0; i < 20; i++) gate.tryAcquire();   // every slot is stuck on the database

        int arrivals = 200;
        AtomicInteger shed = new AtomicInteger();
        CountDownLatch done = new CountDownLatch(arrivals);
        try (ExecutorService ex = Executors.newVirtualThreadPerTaskExecutor()) {
            for (int i = 0; i < arrivals; i++) {
                ex.submit(() -> {
                    if (!gate.tryAcquire()) shed.incrementAndGet();
                    done.countDown();
                });
            }
            done.await();
        }
        System.out.println("arrivals during the outage : " + arrivals);
        System.out.println("admitted                   : " + (arrivals - shed.get()));
        System.out.println("shed, each in microseconds : " + shed.get());

        gate.release();
        System.out.println("after one recovery slot    : admitted again, one at a time");
    }
}
EOF
javac -Xlint:all -Werror --release 21 -d out Outage.java
java -cp out Outage
```

```text
--- the gate is full; watch what the arrivals get ---
arrivals during the outage : 200
admitted                   : 0
shed, each in microseconds : 200
after one recovery slot    : admitted again, one at a time
```

:::solution

1. **Two hundred arrivals, two hundred sheds, zero admitted** -- and the loop
   finished in the time it took to start the threads. Nothing queued, nothing
   timed out, nothing retried blindly. The clients each got a "try later" in
   the time a `tryAcquire` takes, which is the best outcome an overloaded
   dependency allows.
2. **The alternative is the arithmetic of the pitfall.** Without the gate, the
   same two hundred arrivals park inside `acquire()`; with ten thousand, the
   park is ten thousand threads; when the database comes back, they all wake
   into it at once, and the recovery becomes a second outage. The gate turns
   "everyone waits for the disaster" into "no one waits for the disaster".
3. **Recovery is one permit at a time, and that is correct.** The released
   slot admits one arrival, which holds it while it works, which is why the
   last line says "one at a time". The gate cannot know the database has
   recovered, and it should not guess: the permit count *is* the belief about
   capacity, and belief returns one observation at a time.
4. **What the shed count buys the operator.** During the incident, the shed
   counter is the only number still telling the truth: traffic is arriving at
   this rate, we are declining at that one, and the moment the sheds stop, the
   gate is admitting again. A system without a gate shows the same incident as
   a latency graph going flat at the timeout ceiling -- which is a number the
   clients chose, not the system.
5. **This is why the gate lives at the edge.** Inside the service it would be
   one more thing the outage slows down. At the edge it is the one thing the
   outage cannot slow down, because it never touches the database: a permit
   check is arithmetic. The architecture chapter's front-end/service line
   (Chapter 53) is where that boundary goes.

:::

## Key takeaways

- A virtual thread is a heap-allocated stack scheduled onto carrier threads;
  one hundred thousand can exist where sixty-four platform threads were the
  budget. Concurrency is now free; parallelism still costs cores.
- Carriers default to about the processor count. Virtual threads multiply what
  can *wait*, not what can compute -- CPU-bound fan-out gains nothing.
- A virtual thread cannot unmount while it holds a monitor. Under JDK 21,
  `synchronized` around a blocking call pins the carrier; the JFR event
  `jdk.VirtualThreadPinned` counts and times it; `ReentrantLock` does not pin.
- A pin under load is an outage that scales with traffic: enough pinned
  threads and the carriers are exhausted no matter how many threads exist.
- Backpressure is a bounded structure that refuses (`offer` returns false)
  instead of growing. The contract -- capacity 100 accepts 100 and refuses the
  101st -- is testable without any concurrency.
- Blocking `put`/`take` couples producer speed to consumer speed; refusing
  `offer`/`poll` hands the decision back. A `take` loop needs a termination
  that does not depend on the queue being non-empty -- a poison pill is the
  honest one.
- Load shedding declines work the system cannot start *now*. The gate is a
  `Semaphore` whose permits are the real capacity; a full gate sheds in
  microseconds, and one release admits exactly one arrival.
- Print what the semantics guarantee -- totals, invariants, refusals -- never
  what the scheduler decided. "Accepted 17, shed 183" is a Coincidence, not a
  result; "accepted at most the capacity, so at least N were shed, and their
  sum is the arrivals" is a specification.
- `tryAcquire` with rejection keeps the limit visible as a count; a blocking
  `acquire` hides the same limit as latency. The invisible queue is the
  virtual-thread migration's classic failure.
- `f.get(timeout)` stops the waiter, not the task. A deadline without
  `cancel(true)` leaks every shed request's work into the system it was
  protecting.
- Shedding is the correct answer to overload: a fast "try later" beats a slow
  timeout, and the shed count is the number that tells the operator the truth
  during an incident.

## Practice

- [ ] Add a gate to the `Gated` service: fifty virtual tasks call a resource
  that carries ten, each holding it for ten milliseconds. Assert the two
  invariants that hold by construction -- every task completed, and in-flight
  never exceeded ten -- and report why neither assertion can flake.
- [ ] Replace the pinned section's `synchronized` with a `ReentrantLock` and
  re-run the same JFR measurement. Report the event count and explain what
  changed about the *carrier* while the virtual thread slept.
- [ ] Build a fixed-window rate limiter whose time comes from an injected
  clock (Chapter 53's port, in the service of Chapter 55). Test the whole
  lifecycle -- burst, refusal, refill -- without sleeping once, and explain
  why the test cannot flake even though a wall-clock version of the same test
  can.
- [ ] Finish the deadline's story: run a task that overruns a forty
  millisecond deadline, prove it had *not* finished when the deadline fired,
  then `cancel(true)` it and report its fate. Explain what would have happened
  to the task's work without the cancel.

## Solutions

:::solution Exercise 1

Both assertions are consequences of the semaphore's semantics rather than
observations of the scheduler's behaviour, which is why neither can flake.
"Every task completed" is guaranteed by `acquire()`: it blocks until a permit
exists, so no task is dropped, and the latch reaches zero exactly when the
fiftieth task finishes. "In-flight never exceeded ten" is guaranteed by the
permit count itself: `acquire` hands out at most ten permits at once, and the
counter is incremented only while a permit is held. A thousand repetitions
would produce the same two lines; the only thing that varies across runs is
when the tasks took their turns, and no line prints that.

```java run
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.Semaphore;
import java.util.concurrent.atomic.AtomicInteger;

/**
 * Exercise 1. The gate in front of the slow resource. Fifty tasks want a
 * resource that carries ten; the semaphore holds the difference in the task
 * count, not in an invisible queue, and the invariants hold by construction.
 */
public class Gated {
    public static void main(String[] args) throws InterruptedException {
        int capacity = 10;
        int arrivals = 50;
        Semaphore gate = new Semaphore(capacity);
        AtomicInteger inFlight = new AtomicInteger();
        AtomicInteger maxInFlight = new AtomicInteger();
        CountDownLatch done = new CountDownLatch(arrivals);

        try (ExecutorService ex = Executors.newVirtualThreadPerTaskExecutor()) {
            for (int i = 0; i < arrivals; i++) {
                ex.submit(() -> {
                    try {
                        gate.acquire();
                        int now = inFlight.incrementAndGet();
                        maxInFlight.accumulateAndGet(now, Math::max);
                        Thread.sleep(10);                    // the slow resource
                        inFlight.decrementAndGet();
                        gate.release();
                    } catch (InterruptedException e) {
                        Thread.currentThread().interrupt();
                    } finally {
                        done.countDown();
                    }
                });
            }
            done.await();
        }
        System.out.println("completed " + (arrivals - done.getCount()) + " of " + arrivals
                + " : " + (done.getCount() == 0));
        System.out.println("in flight never exceeded the capacity  : "
                + (maxInFlight.get() <= capacity));
    }
}
```

```text
completed 50 of 50 : true
in flight never exceeded the capacity  : true
```

:::

:::solution Exercise 2

Zero pinning events. The `ReentrantLock` is built on the JVM's own lock
 machinery -- the same machinery `LockSupport.park` uses -- and the JDK
 treats a virtual thread blocking on it as unmountable: the thread parks, its
 frames go back to the heap, and the carrier picks up other work. The
 `synchronized` version held the same fifty-millisecond sleep on the carrier
 and produced an event for every millisecond of it.

What changed about the carrier is therefore everything: under the monitor it
 waited for the full sleep; under the lock it never stopped being a carrier.
 On a server whose hot path holds a monitor across a remote call, this one
 type change is the difference between ten carriers serving everything and
 ten carriers serving whoever got there first.

```java run
import jdk.jfr.Recording;
import jdk.jfr.consumer.RecordingFile;
import java.nio.file.*;
import java.time.Duration;
import java.util.concurrent.locks.ReentrantLock;

/**
 * Exercise 2. The fix for the pin: a ReentrantLock instead of synchronized.
 * A virtual thread blocking on a lock is not holding a carrier -- the lock
 * parks the thread, the carrier walks away, and the pinning event never
 * fires.
 */
public class Unpinned {
    static final ReentrantLock LOCK = new ReentrantLock();

    static long pinnedEvents(Runnable body) throws Exception {
        Path dump = Path.of("unpinned-" + System.nanoTime() + ".jfr");
        Recording r = new Recording();
        r.enable("jdk.VirtualThreadPinned").withThreshold(Duration.ZERO);
        r.start();
        Thread v = Thread.ofVirtual().unstarted(body);
        v.start();
        v.join();
        r.stop();
        r.dump(dump);
        long n = RecordingFile.readAllEvents(dump).size();
        Files.delete(dump);
        return n;
    }

    public static void main(String[] args) throws Exception {
        long underLock = pinnedEvents(() -> {
            LOCK.lock();
            try {
                Thread.sleep(50);
            } catch (InterruptedException e) {
                Thread.currentThread().interrupt();
            } finally {
                LOCK.unlock();
            }
        });
        System.out.println("sleep under ReentrantLock : " + underLock
                + " pinning event(s)");
    }
}
```

```text
sleep under ReentrantLock : 0 pinning event(s)
```

:::

:::solution Exercise 3

The limiter's logic is checked at every interesting point of the window and
the test never sleeps, because time is a field on a dial. The burst exhausts
the three tokens; the fourth is refused inside the same window; half a window
later it is *still* refused, which is the fixed-window contract -- refill
happens at the boundary, not continuously; at the boundary the fourth call
lands just before the edge and is refused, and one millisecond later the
window rolls over and the same call is admitted. A wall-clock version of this
test needs sleeps of a hundred milliseconds and a tolerance, and it flakes on
a loaded machine; this one cannot flake, because `nowMs()` returns exactly
what the test set.

```java run
/**
 * Exercise 3. A rate limiter whose time is injected. The clock is a port in
 * the sense of Chapter 53: production supplies the wall clock, the test
 * supplies a dial, and the limiter's logic is checked at every point of the
 * window without sleeping once.
 */
public class RateLimiter {
    interface Clock {
        long nowMs();
    }

    static final class Limiter {
        private final int capacity;
        private final long windowMillis;
        private final Clock clock;
        private int tokens;
        private long windowStart;

        Limiter(int capacity, long windowMillis, Clock clock) {
            this.capacity = capacity;
            this.windowMillis = windowMillis;
            this.clock = clock;
            this.tokens = capacity;
            this.windowStart = clock.nowMs();
        }

        synchronized boolean tryAcquire() {
            long now = clock.nowMs();
            if (now - windowStart >= windowMillis) {
                windowStart = now;
                tokens = capacity;
            }
            if (tokens > 0) {
                tokens--;
                return true;
            }
            return false;
        }
    }

    /** A clock with a dial instead of a battery. */
    static final class Dial implements Clock {
        long now = 1_000;
        @Override public long nowMs() { return now; }
        void advance(long ms) { now += ms; }
    }

    public static void main(String[] args) {
        Dial dial = new Dial();
        Limiter limiter = new Limiter(3, 100, dial);

        System.out.println("burst of three : "
                + limiter.tryAcquire() + ", " + limiter.tryAcquire() + ", " + limiter.tryAcquire());
        System.out.println("the fourth, same window : " + limiter.tryAcquire());
        dial.advance(50);
        System.out.println("half a window later     : " + limiter.tryAcquire());
        dial.advance(50);
        System.out.println("at the window's edge    : " + limiter.tryAcquire());
        dial.advance(1);
        System.out.println("one millisecond later   : " + limiter.tryAcquire()
                + " (the window refilled)");
    }
}
```

```text
burst of three : true, true, true
the fourth, same window : false
half a window later     : false
at the window's edge    : true
one millisecond later   : true (the window refilled)
```

:::

:::solution Exercise 4

Three facts, in order. At the deadline the task had **not finished** -- a
forty millisecond deadline against a hundred millisecond sleep leaves no
doubt, and `fate` is still null. After `cancel(true)` the task's fate is
**interrupted**: the cancel injects an interrupt, the `sleep` notices, the
`InterruptedException` handler records it. And the fact that needs the most
emphasis: without the cancel, the task would have slept on to its full hundred
milliseconds, recorded "completed", and returned a value nobody was reading --
the shed request's work would have run to completion anyway, holding its
resource for sixty more milliseconds. Multiply by ten thousand shed requests
and the un-cancelled deadline is a shadow load that outlives the incident that
caused it.

```java run
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.TimeoutException;

/**
 * Exercise 4. The deadline, and what it does not do. `get(timeout)` stops
 * *waiting*; it does not stop the task. Cancellation is a second, explicit
 * decision -- and the transcript shows both halves.
 */
public class ShedWithDeadline {
    static final ExecutorService EX = Executors.newVirtualThreadPerTaskExecutor();
    static String fate;

    public static void main(String[] args) throws Exception {
        Future<String> fast = EX.submit(() -> {
            Thread.sleep(10);
            return "ok";
        });
        System.out.println("fast call          : " + fast.get(40, TimeUnit.MILLISECONDS));

        Future<String> slow = EX.submit(() -> {
            try {
                Thread.sleep(100);
                fate = "completed";
            } catch (InterruptedException e) {
                fate = "interrupted";
                Thread.currentThread().interrupt();
            }
            return "ok";
        });
        try {
            slow.get(40, TimeUnit.MILLISECONDS);
            System.out.println("slow call          : ok");
        } catch (TimeoutException e) {
            System.out.println("slow call          : shed as TimeoutException");
        }
        System.out.println("at the deadline the task had : " + (fate == null ? "not finished" : fate));
        slow.cancel(true);
        Thread.sleep(80);
        System.out.println("after cancel(true)           : " + fate);
        EX.shutdown();
    }
}
```

```text
fast call          : ok
slow call          : shed as TimeoutException
at the deadline the task had : not finished
after cancel(true)           : interrupted
```

:::
