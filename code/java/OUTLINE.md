# Java Mastery — the chapter outline

> **64 chapters (ch00–63), all written and machine-verified.** ✅ = written and machine-verified · ★ = to write.
>
> Held to the same standard as `code/cpp/OUTLINE.md`. The written chapters keep their numbers, so
> nothing already published moves.
>
> **Two harnesses gate this track.** `tools/verify_examples.py` compiles every `java` and `sh`
> fence; `tools/verify_kotlin.py` compiles every `kotlin` fence in Part XII and skips the Java, while
> the Java harness skips the Kotlin. Each counts what it hands over, so neither language can hide
> behind the other. Every ★ chapter arrives with its own `tools/gen/<NN>/` generator, driven by the
> shared `tools/gen/javagen.py` for Java and `tools/gen/ktgen.py` for Kotlin. The harness is the
> arbiter: no output in a `text` fence was typed by hand.

## Part 0 · Start Here — 00–01 (2)

- ✅ 00 How to Use This Book
- ✅ 01 Your First Program

## Part I · Foundations — 02–10 (9)

- ✅ 02 Primitives and References
- ✅ 03 Strings
- ✅ 04 Operators, Casting and Integer Arithmetic — *overflow, integer division, `Math`, promotion*
- ✅ 05 Control Flow — *`if`, `switch` expressions, the three loops*
- ✅ 06 Methods, Overloading and the Call Stack
- ✅ 07 Arrays and the Enhanced `for`
- ✅ 08 Classes, Objects and Encapsulation
- ✅ 09 Inheritance, Interfaces and Polymorphism
- ✅ 10 `Object`: `equals`, `hashCode`, `toString` — *the contract every collection depends on*

## Part II · Leveling Up — 11–19 (9)

- ✅ 11 Generics and Type Erasure
- ✅ 12 The Collections Framework — *`List`, `Set`, `Map`, `Comparable`, `Comparator`*
- ✅ 13 Exceptions and `try`-with-resources
- ✅ 14 Lambdas, Functional Interfaces and Method References
- ✅ 15 Streams and `Optional`
- ✅ 16 Records, Enums and Sealed Types — *compact constructors, ordinal order, exhaustive switch*
- ✅ 17 I/O, NIO.2 and `Files` — *`Path` as a value, encodings, `walk` vs `list`, atomic writes*
- ✅ 18 Dates, Times, `BigDecimal` and Formatting — *`Period` vs `Duration`, zones, scale and rounding*
- ✅ 19 Testing with a Hand-Built Test Runner — *annotations, reflection, assertions, test doubles*

## Part III · Project 1 · Quill — 20–24 (5)

- ✅ 20 The Project — Quill, a Command-Line Vault — *exit codes as a contract, `Note` as a record, a
  sealed command hierarchy, an append-only vault, the CLI driven for real*
- ✅ 21 Reading and Parsing Input — *`readLine` vs `Scanner`, `null` vs `""`, `parseInt`'s real
  accept-set, CRLF, and `add` reading its body from standard input*
- ✅ 22 Persistence — Files, Serialization and a Real Format — *escaping and the backslash order,
  round-trip properties, why not `Serializable`, charsets, a file header, atomic replace*
- ✅ 23 A Command Layer and Argument Parsing — *parse into a value before executing anything, a sealed
  command hierarchy, `UsageException` and the retired exit code `3`, `--vault` and the `--` terminator*
- ✅ 24 Assembling Quill — *the six files and their one-way arrows, exit codes as the public interface,
  an end-to-end test table, why `main` cannot be tested, `jar --main-class`, a closed hierarchy*

## Part IV · Track A · Bulletin, a Java Web Service — 25–33 (9) ✅ complete

> The web service is built on `com.sun.net.httpserver` from the JDK, so **the whole track is
> verifiable offline with zero third-party jars** — no Maven Central, no Spring. That is the single
> biggest difference from a typical Java web tutorial, and it is what makes this track gate-able.

- ✅ 25 How the Web Works
- ✅ 26 The JDK HTTP Server
- ✅ 27 Requests, Responses and Routing
- ✅ 28 JSON — Parsing and Generating
- ✅ 29 HTML Templates and Escaping
- ✅ 30 Concurrency — Thread Pools and `ExecutorService`
- ✅ 31 Threads, Locks and the Java Memory Model
- ✅ 32 JDBC and a Real Database — *a small engine behind the JDBC interfaces, because the JDK ships
  no driver and this book takes no jars*
- ✅ 33 SQL, Transactions and Connection Pooling

## Part V · Track A · Sessions, Security and Hardening — 34–35 (2) ✅ complete

- ✅ 34 Sessions, Cookies and Authentication
- ✅ 35 Configuration, Logging and Graceful Shutdown — *`--print-config`, redaction, shutdown hooks*

## Part VI · Track A · Build, Test and the Capstone — 36–39 (4)

- ✅ 36 Testing the Service End to End — *unit, integration, and a real client*
- ✅ 37 Build Tools — `javac`, `jar`, Maven and Gradle — *the classpath, `jar` by hand, and what
  the two tools actually do for you*
- ✅ 38 Packaging and Deployment — `jlink`, `jpackage`, containers — *a runtime image, an app
  image, and what a container adds on top*
- ✅ 39 **CAPSTONE A — Bulletin, the Complete Web Service** — *the whole Track A service, from
  `main` to a client that talks to it*

## Part VII · Track B · Ironhold — 40–48 (9)

> Swing and AWT are present, and the track renders into a `BufferedImage` so that output is
> checkable as **pixels**. Per `STYLE.md`: never assert on a `JFrame`. Every chapter drives the game
> headless and asserts on pixel values, so the whole track is deterministic and offline.

- ✅ 40 The Game Loop and Rendering into a `BufferedImage` — *the loop, delta time, and a screen
  you can assert on pixel by pixel*
- ✅ 41 Sprites, Animation and Double Buffering — *frames, sheets, and why you never draw
  straight to the window*
- ✅ 42 Input, and the Swing Event Thread — *`KeyListener` vs key bindings, and input as state*
- ✅ 43 Collision Detection and Response — *AABB, overlap resolution, and the order that matters*
- ✅ 44 Vectors and Physics — *vectors, integration, gravity, restitution*
- ✅ 45 Scenes, Game State and the State Machine — *n booleans describe 2ⁿ combinations; the
  transition table is the design, and sealing is what keeps it honest*
- ✅ 46 Tilemaps, Entities and Level Loading — *a tile is an id, not a boolean; the level is a document
  and loading is parsing; spawns lifted out of the picture; the ragged row that invents a tile; the
  camera as a rectangle; parallax that never wraps because a remainder can be negative; culling*
- ✅ 47 Pathfinding and Enemy AI — *a grid is a graph and `neighbours` is the only
  place adjacency lives; breadth-first as the baseline and the counter that catches
  the mark-on-dequeue bug; A* as the same search with a priority queue; an exact
  heuristic is worth nothing on an open map because every cell ties; admissibility
  tested in one line; the comparator that is not a total order; re-planning only
  when the target or the map changes*
- ✅ 48 **CAPSTONE B — Ironhold, the Complete Game** — *nine files that are a real game, and the
  capstone is the seams: the clock against the frame (an accumulator that drains, and the cap is the
  only decision — the leftover is the number that tells you which one you chose); the plan against the
  body that has to execute it, because the graph belongs to the mover and not to the tiles; collision
  resolved on one axis at a time in that order; the sound the game decided on against the sound that
  came out, so the cue is a value and the speaker is a device at the edge nothing else imports; the
  level as a document whose loader's job is to refuse, naming the line or the coordinate, and a glyph
  listed twice is an invention rather than a preference; the cached route against a level that changed
  underneath it, ended by a dirty flag at each mutation site; and the acceptance test — two scripts,
  one of which must die, the exact cue list, pixels read back from the frame, one process, no window,
  no speaker, no clock, under a second*

> Chapters dropped from the earlier, longer game plan and where their material went: cameras and
> parallax fold into 46, audio into 48, profiling and the JIT into Part X where it belongs, and the
> deterministic-headless-testing chapter is not a chapter at all any more — *every* chapter in this
> part is headless and deterministic.

## Part VIII · Inside the JVM — How the Runtime Actually Works — 49–51 (3)

- ✅ 49 Bytecode, `javap` and the Toolchain Reference — *the source is a convenient fiction and
  the class file is the contract; a method is a stack machine and javac deliberately does not
  optimise it; parameter and local names are debug information that only `-g` writes, and a `long`
  occupies two slots; the header carries a major version (65 for 21, 61 for 17) and `--release`
  is what makes the promise true; a record's `toString`/`hashCode`/`equals` are three
  `invokedynamic` call sites into `ObjectMethods.bootstrap`, built from the component list at
  runtime; a switch over a sealed type is a runtime lookup by class with a compiled-in
  `MatchException` arm; a lambda is a synthetic `lambda$…$n` static method plus a call site and
  never a class file; a capture is an argument, which is why it must be effectively final; erasure
  leaves the type argument as a `Signature` attribute and a `checkcast`; bridges come from
  overriding a generic method and not from generics; concatenation is a recipe in the constant
  pool; a `static final int` is inlined into every caller so recompiling its own class changes
  nothing; and the toolchain reference — seventeen programs held together by what each one reads*
- ✅ 50 Garbage Collection and Memory in Practice — *`maxMemory` is a ceiling and it is
  stable, `freeMemory` and `totalMemory` describe a moment and are not; `-Xmx1g` is
  1073741824 bytes and the default ceiling is a quarter of the machine's RAM, so it is a
  property of the machine rather than of the program; `-XX:+PrintFlagsFinal` prints the
  collector's own table, and `G1HeapRegionSize` is *derived* from the heap (1 MiB at
  `-Xmx256m`, 2 MiB at `-Xmx4g`); reachability is a path from a root, not the presence of a
  variable, and a local that is never read again is not a root; a `WeakReference` reports
  the last collection rather than the present; a `ReferenceQueue` turns "it has been
  collected" into an event, which is what `Cleaner` is built on; `WeakHashMap` holds keys
  weakly and values strongly, so a value that reaches its own key is immortal; a mebibyte
  allocation is *humongous* — at or above half a region — so it is born in the old
  generation and a young collection never clears a weak reference to it, while
  `System.gc()` does; a weak reference is a statement about the object and never about the
  reference, so a boxed integer inside `Integer`'s -128..127 cache is immortal; the stack
  is a second memory sized by `-Xss` and per thread, its trace is capped by
  `MaxJavaStackTraceDepth` so its length is not the depth of the recursion; `finalize` is
  deprecated for removal because it runs when you cannot choose and swallows its own
  exceptions; and an `OutOfMemoryError` handler must release memory before it allocates
  any, or it throws a second one out of the catch block*
- ✅ 51 Class Loading, Reflection and the JIT — *loading, linking and initializing are
  three steps and only the third runs a static initializer, which is why `loadClass` stays
  silent and `Class.forName` fires the detector; `Boot.class` is not an active use and a
  `static final` constant is not either, so a class of constants may never be initialized;
  three loaders -- bootstrap, platform, app -- with the bootstrap one represented by `null`
  because it belongs to the VM; every loader delegates upward before looking at its own
  path, which is why a JDK class cannot be shadowed from the class path; a class's identity
  is (name, loader), so the same file loaded twice is two types, `instanceof` refuses one
  where it wants the other, and the static state is not shared; `getMethod` walks the
  superclass chain and `getDeclaredMethod` does not; the order of `getDeclaredMethods` is
  specified by nothing, so sort before comparing; `setAccessible` reaches a private member
  because `private` is a compiler rule, while strong encapsulation is a rule about
  *packages* that only `--add-opens` from the command line can lift; `Method.invoke` wraps
  the method's own exception but does not wrap a wrong receiver; `Class.newInstance` is
  deprecated because it propagates the constructor's checked exceptions unwrapped; a class
  whose initializer throws is broken for the life of the loader and reports it differently
  the second time; and an interpreted frame is six times the size of a compiled one, so how
  deep a stack goes is a measurement of the JIT -- 20590 frames under `-Xint` against
  123558 under `-Xcomp`, with the default mode left out of the transcript because its
  answer is not reproducible*

## Part IX · Architecture, Patterns and Design — 52–53 (2) ✅ complete

- ✅ 52 Design Patterns That Earn Their Keep in Java -- *the test is a change a shape must
  absorb: a sealed strategy the compiler can count against its string-keyed twin, the
  decorator as FilterWriter writes it (1 of 10 characters counted, close() not delegated
  and the file at 0 bytes), a builder on a record with 2⁵ telescoping constructors, the
  template method as AbstractList's two hooks and one bridge method, visitor against the
  sealed switch with the edit-direction table, the singleton that serialization breaks and
  the enum it cannot, and the `default` arm that throws exhaustiveness away*
- ✅ 53 Architecture — Layers, Ports and the Shape of a Service -- *the dependency list made
  enforced: two front-ends over one service and two adapters behind one port, the
  composition root as the only `new`, per-layer compilation catching `package service does
  not exist`, the port's own `StorageException` instead of a leaked `SQLException` quoted
  by javac, the leaked internal list and the `List.copyOf` fix, and the third front-end
  that costs one file*

## Part X · Performance, Profiling and Scale — 54–55 (2) ✅ complete

- ✅ 54 Allocation, Escape Analysis and the Cost of Boxing -- *counts, not clocks: JFR
  outside-TLAB counts exact to the allocation with -XX:-UseTLAB and invisible with TLAB on,
  the boxed sum's 99,984 Longs explained by the sixteen triangular sums that fit the cache,
  escape analysis measured as 0 young collections against 129, a million boxed integers at
  19,998,216 bytes -- 5× the int[] -- and the two ways to measure nothing (the optimiser
  disabled, the result never read)*
- ✅ 55 Concurrency at Scale — Virtual Threads, Backpressure and Load Shedding -- *100,000
  virtual threads completing and carriers defaulting to the core count, the pin under
  `synchronized` seen as one JFR event and gone under a ReentrantLock, the bounded queue's
  contract checked without concurrency, the shedding gate printing only the invariants the
  semaphore semantics guarantee, the deadline that stops the waiter and not the task, and
  the outage that sheds 200 of 200 instead of dying*

## Part XI · Algorithms, Complexity and Data Structures — 56–59 (4) ✅ complete

- ✅ 56 Complexity as a Measurement, Not a Guess -- *bounds need cases: one find() at 1,
  1,000 and 1,000 comparisons, four growth shapes whose doubling ratios are arithmetic,
  ArrayList's 1.5× growth counted to 213,413 copies against the 3n bound, naive Fibonacci
  at 242,785 calls against 24 additions with the 2·F(n+1)−1 identity verified, the
  benchmark that measured the wrong case (1.0 against 314.0), and the quadratic hiding in
  a contains() loop*
- ✅ 57 The Collections You Already Use, Measured -- *four iteration contracts over the same
  five keys, HashMap's table opened through --add-opens and watched resizing 16→32→64→128,
  the treeified TreeNode under twelve colliding keys, equals without hashCode losing a key
  the List finds, the three mutability contracts and what each refuses, the LRU that is
  nine lines because access order is a contract, and a LinkedList node at seven times an
  ArrayList slot*
- ✅ 58 Sorting, Searching and Hashing in the Real World -- *TimSort's stability verified
  against the input order, the comparator chain whose secondary key is a choice shown in
  two different tie orders, binarySearch's negative insertion point decoded and used,
  String.hashCode recomputed from 31·h+c and collided on purpose ('Aa' and 'BB' are both
  2112), the map key that mutates itself out of reach and back, and the roster whose tie
  rule is the input order because the sort is stable*
- ✅ 59 Graphs, Priority Queues and Pathfinding as Data Structures -- *the adjacency list
  priced against the matrix (a trillion slots against 2.4 million at a million nodes), BFS
  counted to one dequeue per cell, the binary heap laid out with seven comparisons for six
  offers and six polls, iterating a PriorityQueue walking the heap array (1 3 2 5 9 8
  against poll order 1 2 3 5 8 9), Dijkstra counted to the relaxation with its stale polls
  counted too, and A* expanding 19 cells where Dijkstra expanded 100 for the same
  18-step path*

## Part XII · Kotlin, Measured — the JVM's Second Language — 60–62 (3) ✅ complete

- ✅ 60 Kotlin on the JVM — the Same Bytecode, a Second Spelling -- *the claim settled
  first, by reading the program's own class-file header: major 65, the same as `javac
  --release 21`; the `-jvm-target` default that silently gives Java 8; `greet$default`
  and the compiler machinery behind default arguments; `val` as a fixed reference; and
  the `==`/`===` inversion that makes hand-porting dangerous*
- ✅ 61 Null Safety and Data Classes — What the Compiler Refuses -- *`String` and
  `String?` as different types, the four moves (`?.`, `?:`, `!!`, smart cast), the
  diagnostic that declines to guess, and a data class's generated members read back off
  the JVM beside the record's, with both accessor conventions and the shared `equals`
  pitfall*
- ✅ 62 Extension Functions, the Interop Boundary, and Coroutines -- *extensions as static
  methods proven by reflection; a real two-compiler interop pair, Java to Kotlin; the
  `public/*package*/` visibility error that sends you back to edit the Java; platform
  types and the null-safety hole at the seam; and coroutines measured against Chapter 55's
  virtual threads*

## Part XIII · Where Next — 63 (1) ✅ complete

- ✅ 63 Where Next — What to Read Afterwards, and Three Briefs to Build -- *the reading
  list with a reason for every entry, the three briefs that each break a rule of the book
  on purpose, and a closing measurement that ends the book where it began: on a number the
  reader can check*

---

## Why this is the same standard as C++

- **Two capstones at Python's scale.** CAPSTONE A (39) and CAPSTONE B (48) are held to the ~100 KB
  bar set by `python/chapters/30-capstone-studyhub.md` and `36-polish-packaging-capstone.md`.
- **JVM depth that is specific to Java.** Type erasure (11), the memory model (31), bytecode and
  `javap` (49), garbage collection (50), class loading (51) and the JIT (51, 54) are the material
  that makes the rest debuggable rather than magic.
- **Engineering, not just language.** Build tools (37), packaging and `jlink`/`jpackage` (38),
  end-to-end testing (36), profiling and allocation (54), load shedding (55),
  architecture (52–53) and algorithms (56–59).

## Deliberate choices, and what is contested

1. **No Spring, and no Maven Central dependency in the web track.** The JDK's own
   `com.sun.net.httpserver` is used instead, so chapters 25–39 are gated exactly like the rest of
   the book. Spring is named in prose as the industry default, not taught as the foundation.
2. **Kotlin gets a module, not a chapter — and it is verified.** Chapters 60–62 teach the
   second language on the same runtime, and they are compiled: `kotlinc` is installed under
   `~/.workbuddy/binaries/kotlin/` (outside the repository, like the JDK), and
   `tools/verify_kotlin.py` gates every Kotlin fence. The earlier version of this outline
   promised the module and shipped one orientation chapter whose Kotlin was, by its own
   admission, never compiled — because the compiler was not on the machine. Installing the
   compiler removed the excuse rather than the promise, and the chapter that disclosed the
   gap is now the first chapter of the module that closes it.
3. **The database chapters build the engine.** There is no JDBC driver in the JDK, and this track
   takes no third-party jars, so chapters 32–33 implement a small in-memory engine behind the JDBC
   interfaces by hand. The lesson that matters most — that `?` placeholders are what prevent SQL
   injection — survives intact, and the whole thing stays verifiable offline.
4. **Parts are named so that the six layers in `TRACK-STANDARD.md` have a home.** The layer audit
   matches on the *part title*, not on chapter names, so `VIII · Inside the JVM — How the Runtime
   Actually Works` is internals, `XI · Algorithms, Complexity and Data Structures` is cost, and so
   on. Renaming a part silently re-scores the whole track, so part titles are load-bearing. The
   corollary bit twice: a part titled "Where Next" is graded as an *appendix*, exempt from Practice
   and scenario, so the Kotlin module needed a part title of its own before it could be graded as
   teaching material.

## Optional further additions if wanted later

A dedicated **Java modules (JPMS) in depth** chapter, and a **desktop UI with JavaFX** chapter if
JavaFX is ever installed on the build machine — it is not present today, so such a chapter could not
be machine-verified and would have to be labelled as such.
