---
chapter: 53
part: 9
title: Architecture — Layers, Ports and the Shape of a Service
summary: Architecture is the set of dependencies you are willing to allow, enforced or not; this chapter makes it enforced -- a port names what the service needs in the service's own vocabulary, adapters implement it, a composition root does all the `new`, and the compiler holds the direction: web reaches down to service, service reaches down to the port, and a repository file that imports the web layer does not compile -- while the two violations the compiler cannot see, a checked exception from the storage layer and a leaked internal list, are shown failing in run time rather than in build time.
minutes: 80
tags: [architecture, layers, ports-and-adapters, dependency-inversion, composition-root, packages, compile-time-enforcement]
---

Chapter 52 gave the shapes of classes names. This chapter gives the shape of a
*system* a name, and the name is a list of dependencies: which code may call
which, drawn once, enforced or not. Every system has one. The question is whether
the list lives in a diagram that stopped matching the code two months ago, or in
the compiler.

Bulletin, the web service from Chapters 25–39, already had this shape -- handlers
that parsed requests, a service that held the rules, storage that did what it was
told. Nobody drew the list; the shape emerged from the order the chapters were
built in. This chapter rebuilds a small version of it deliberately, with three
moves that turn an emergent shape into an enforced one:

1. **Layers** -- code grouped so that dependencies point one way, and *compiled*
   one way, so an upward import is a compile error rather than a code-review
   comment.
2. **Ports** -- the service's needs written as interfaces in the service's own
   vocabulary, so the technology underneath is a detail that `main` decides.
3. **A composition root** -- one place, usually `main`, where concrete classes
   are chosen and wired, so "swap the database" is a one-line change in one file
   instead of an edit to every class that touched storage.

The chapter also shows the two violations the compiler *cannot* see coming up
from below -- a checked exception leaking out of storage, and a port handing out
a reference to its own internals -- because an architecture is only real once you
know which of its rules are enforced and which are habits.

## The whole thing, running first

Eight files. `Notes` is the port; `InMemoryNotes` and `SnapshotNotes` are the two
adapters behind it; `NotesService` holds the rules; `Cli` and `Web` are the two
front-ends; `Main` is the composition root, and the only file that mentions two
concrete classes in the same sentence.

```java run-files
// ===== Note.java =====

/**
 * The domain object. It knows nothing about storage, HTTP, or the console --
 * and that is the whole test for what belongs in the middle layer.
 */
public record Note(String title, String body) {
    public Note {
        if (title == null || title.isBlank()) {
            throw new IllegalArgumentException("title is required");
        }
        body = body == null ? "" : body;
    }
}

// ===== Notes.java =====

import java.util.List;
import java.util.Optional;

/**
 * The port. It is written in the service's vocabulary -- save, find, all -- and
 * it says nothing about how the words are kept. Whatever implements this can be
 * swapped underneath the service without the service knowing.
 */
public interface Notes {
    void save(Note note);

    Optional<Note> find(String title);

    List<Note> all();
}

// ===== InMemoryNotes.java =====

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;

/**
 * One adapter behind the port: a HashMap, newest wins. `all()` copies, so a
 * caller cannot reach past the port to mutate the store -- the port's promise
 * is kept by the adapter, not by hope.
 */
public final class InMemoryNotes implements Notes {
    private final Map<String, Note> notes = new HashMap<>();

    @Override public void save(Note note) { notes.put(note.title(), note); }

    @Override public Optional<Note> find(String title) {
        return Optional.ofNullable(notes.get(title));
    }

    @Override public List<Note> all() {
        return List.copyOf(new ArrayList<>(notes.values()));
    }
}

// ===== SnapshotNotes.java =====

import java.util.List;
import java.util.Optional;

/**
 * A second adapter behind the same port: a fixed snapshot, as if the notes had
 * been loaded from somewhere the service should not know about. The service
 * cannot tell this and InMemoryNotes apart -- which is the point of the port.
 */
public final class SnapshotNotes implements Notes {
    private final List<Note> snapshot;

    public SnapshotNotes(Note... notes) { this.snapshot = List.of(notes); }

    @Override public void save(Note note) {
        throw new UnsupportedOperationException("a snapshot cannot be written to");
    }

    @Override public Optional<Note> find(String title) {
        return snapshot.stream().filter(n -> n.title().equals(title)).findFirst();
    }

    @Override public List<Note> all() { return snapshot; }
}

// ===== NotesService.java =====

import java.util.List;

/**
 * The service. Its only dependency is the port -- never an adapter, never a
 * front-end. Every rule the product owns lives here, where it can be tested
 * without HTTP, without a console, and without any store at all.
 */
public final class NotesService {
    private final Notes notes;

    public NotesService(Notes notes) { this.notes = notes; }

    public void post(String title, String body) {
        if (notes.find(title).isPresent()) {
            throw new IllegalStateException("a note titled " + title + " already exists");
        }
        notes.save(new Note(title, body));
    }

    public List<String> headlines() {
        return notes.all().stream().map(Note::title).sorted().toList();
    }

    public int count() { return notes.all().size(); }
}

// ===== Cli.java =====

import java.util.List;

/**
 * One front-end. It depends on the service and on nothing below it.
 */
public final class Cli {
    private final NotesService service;

    public Cli(NotesService service) { this.service = service; }

    public void post(String title, String body) {
        service.post(title, body);
        System.out.println("cli  : posted " + title);
    }

    public void headlines() {
        List<String> titles = service.headlines();
        System.out.println("cli  : " + titles.size() + " headline(s) " + titles);
    }
}

// ===== Web.java =====

/**
 * The other front-end. This is Bulletin's HTTP layer with the sockets removed,
 * because the sockets are not what this chapter is about: a front-end is code
 * that turns the outside world's requests into calls on the service, and turns
 * the answers back. It reaches no further down than `NotesService`.
 */
public final class Web {
    private final NotesService service;

    public Web(NotesService service) { this.service = service; }

    public String get(String path) {
        if (path.equals("/headlines")) {
            return "200 " + service.headlines();
        }
        if (path.equals("/count")) {
            return "200 " + service.count() + " note(s)";
        }
        return "404";
    }
}

// ===== Main.java =====

/**
 * The composition root: the one place in the program where concrete classes are
 * chosen and wired. Everything above this sentence was written in terms of
 * interfaces; everything below it is `new`.
 */
public class Main {
    public static void main(String[] args) {
        NotesService service = new NotesService(new InMemoryNotes());
        Cli cli = new Cli(service);
        Web web = new Web(service);

        cli.post("first", "written through the cli");
        cli.post("second", "also through the cli");
        System.out.println("web  : " + web.get("/headlines"));
        System.out.println("web  : " + web.get("/count"));

        NotesService readOnly = new NotesService(
                new SnapshotNotes(new Note("loaded", "from somewhere else")));
        System.out.println("web  : " + new Web(readOnly).get("/headlines"));
        System.out.println("web  : " + new Web(readOnly).get("/count"));
    }
}
```

```text
cli  : posted first
cli  : posted second
web  : 200 [first, second]
web  : 200 2 note(s)
web  : 200 [loaded]
web  : 200 1 note(s)
```

Two front-ends, one service, two stores. Read the transcript as the architecture
running rather than as a program's output:

- The first four lines are one web of objects: notes posted through the console
  are visible to the web layer, because both hold the same service.
- The last two lines are the payoff: a second service built on a *different*
  adapter, and the web layer renders it without a single change -- because `Web`
  asks for a `NotesService`, and the service asks for a `Notes`, and neither
  knows which store answered.

## What a layer is, and how the compiler checks it

A layer is a group of classes that may depend on the layers below it and must be
ignorable to the layers above it. `Note` and `Notes` are the bottom layer: no
imports beyond `java.util`. `NotesService` is the middle: it imports the bottom
and nothing else. `Cli` and `Web` are the top: they import the middle. The arrow
points down, always, and -- the part this chapter enforces -- **nothing in the
bottom or middle imports up**.

Packages are how you draw the line in real code, and per-layer compilation is how
you make the line bite. The script below compiles the same program three times,
bottom first, handing each layer only the layers beneath it:

```sh run
echo "--- three packages, compiled one layer at a time ---"
rm -rf src out
mkdir -p src/notes src/service src/web

cat > src/notes/Note.java <<'EOF'
package notes;
public record Note(String title) {}
EOF

cat > src/notes/Notes.java <<'EOF'
package notes;
import java.util.List;
public interface Notes { List<Note> all(); }
EOF

cat > src/service/NotesService.java <<'EOF'
package service;
import notes.Note;
import notes.Notes;
import java.util.List;
public class NotesService {
    private final Notes notes;
    public NotesService(Notes notes) { this.notes = notes; }
    public List<String> headlines() {
        return notes.all().stream().map(Note::title).sorted().toList();
    }
}
EOF

cat > src/web/NotesWeb.java <<'EOF'
package web;
import service.NotesService;
public class NotesWeb {
    private final NotesService service;
    public NotesWeb(NotesService service) { this.service = service; }
    public String page() { return "headlines: " + service.headlines(); }
}
EOF

javac --release 21 -d out src/notes/*.java
javac --release 21 -cp out -d out src/service/*.java
javac --release 21 -cp out -d out src/web/*.java
echo "three layers compiled, one at a time"
```

```text
--- three packages, compiled one layer at a time ---
three layers compiled, one at a time
```

The rule that makes this work is visibility through absence: when `notes` was
compiled, `service` and `web` did not exist yet, so `notes` *physically cannot*
name them. The bottom layer's ignorance is not a convention; there was nothing
there to be ignorant of. Build systems express exactly this order -- `compile`,
then the layers that depend on it -- and a CI that compiles per layer gets the
check for free.

Watch the same check catch the violation. A file lands in the `notes` package
that wants to talk to the web layer:

```sh run
echo "--- the bottom layer reaches upward ---"
rm -rf src out
mkdir -p src/notes src/service src/web

cat > src/notes/Notes.java <<'EOF'
package notes;
import java.util.List;
public interface Notes { List<String> all(); }
EOF

cat > src/service/NotesService.java <<'EOF'
package service;
import notes.Notes;
import java.util.List;
public class NotesService {
    private final Notes notes;
    public NotesService(Notes notes) { this.notes = notes; }
    public List<String> headlines() { return notes.all(); }
}
EOF

cat > src/notes/Leak.java <<'EOF'
package notes;
import service.NotesService;
public class Leak { static NotesService leak; }
EOF

javac --release 21 -d out src/notes/*.java 2>&1
echo "javac exited: $?"
```

```text
--- the bottom layer reaches upward ---
src/notes/Leak.java:2: error: package service does not exist
import service.NotesService;
              ^
src/notes/Leak.java:3: error: cannot find symbol
public class Leak { static NotesService leak; }
                           ^
  symbol:   class NotesService
  location: class Leak
2 errors
javac exited: 1
```

`package service does not exist` -- and it does not, from where `notes` is
standing. That message is the dependency rule with teeth.

One honest caveat, because it is exactly the trap this build can hide: compiling
*all* the files in one `javac` invocation hides the violation. Hand javac every
source at once and the upward import resolves happily, because the whole program
is in front of it. The enforcement is not a property of the packages; it is a
property of the *build order*. That is also why the platform modules in Chapter
37 and the `module-info.java` files of JPMS exist -- they turn the rule into
something the compiler checks on every invocation -- but a three-command build
script gets you the same guarantee with nothing new to learn.

## The port names the need

`Notes` is one interface and three methods, and it is the most important file in
the program. The reason is the *vocabulary*. It does not expose tables, sessions,
result sets, files or URLs; it exposes what the service needs, phrased as the
service would say it: save this, find by title, give me everything. The technology
that answers is a detail the port refuses to name.

That refusal is load-bearing, and the sharpest way to see it is to watch what
leaks when a port is written lazily. Here is a port that let the storage layer's
exception type slip into its signature:

```java bad
import java.sql.SQLException;
import java.util.List;

public class LeakyThrows {
    interface Notes {
        List<String> all() throws SQLException;
    }

    static class Service {
        private final Notes notes;

        Service(Notes notes) { this.notes = notes; }

        List<String> headlines() {
            return notes.all();
        }
    }

    public static void main(String[] args) {}
}
```

```text
LeakyThrows.java:15: error: unreported exception SQLException; must be caught or declared to be thrown
            return notes.all();
                            ^
```

The compiler is doing architecture enforcement here, and it is worth reading the
error as one: `SQLException` is now part of the *service's* contract, which means
every caller of the service -- including the front-ends, including code written
next year -- must either declare or handle the fact that a database exists. One
lazy signature, and the storage layer's vocabulary is in every signature above it.
The compiler refused to spread it further, which is exactly the help you want from
a compiler.

The repair is to keep the translation at the boundary, in the adapter, using an
exception the port owns:

```java run
import java.io.Serial;
import java.sql.SQLException;
import java.util.List;

/**
 * The repair. The port owns an exception in its own vocabulary, the adapter
 * translates on the way out, and the service's signature no longer knows that a
 * database exists anywhere in the program.
 */
public class Guarded {
    /** The port's own failure. Unchecked, because the caller cannot repair it. */
    static class StorageException extends RuntimeException {
        @Serial private static final long serialVersionUID = 1L;

        StorageException(String message, Throwable cause) {
            super(message, cause);
        }
    }

    interface Notes {
        List<String> all();

        static Notes overSql(FailingDb db) {
            return () -> {
                try {
                    return db.query();
                } catch (SQLException e) {
                    throw new StorageException("could not read notes", e);
                }
            };
        }
    }

    static class FailingDb {
        List<String> query() throws SQLException {
            throw new SQLException("connection refused");
        }
    }

    static class Service {
        private final Notes notes;
        Service(Notes notes) { this.notes = notes; }

        List<String> headlines() { return notes.all(); }
    }

    public static void main(String[] args) {
        Service service = new Service(Notes.overSql(new FailingDb()));
        try {
            service.headlines();
        } catch (StorageException e) {
            System.out.println("surfaced as : " + e.getClass().getName());
            System.out.println("message     : " + e.getMessage());
            System.out.println("the cause   : " + e.getCause());
        }
    }
}
```

```text
surfaced as : Guarded$StorageException
message     : could not read notes
the cause   : java.sql.SQLException: connection refused
```

Two decisions in that program deserve their sentence each. `StorageException` is
unchecked because it is *uninformative* to declare: a caller who sees it cannot
repair the storage layer, and a checked exception it cannot act on is a
`throws` clause that exists only to be swallowed -- Chapter 13's rule, applied to
architecture. And the `cause` chain is preserved all the way up, so the log for a
failed request still contains the real `SQLException` -- the translation changed
the vocabulary, not the evidence.

## Where the concrete happens

Everything above `Main` is interfaces and dependencies pointing down. `Main` is
where the interfaces get bodies, and it is the only file with opinions:

- It chooses `InMemoryNotes` over `SnapshotNotes` -- a storage decision.
- It builds `Cli` and `Web` -- a front-end decision.
- It hands each object the dependencies it declares, no more.

That is the whole of **dependency injection** without a framework: constructors
that declare what a class needs, and one root that supplies it. The framework
versions -- Spring's context, Jakarta's CDI -- do exactly this wiring, plus
lifetime management and configuration, by reflecting over annotations at start-up.
What they add is convenience at scale; what they do not change is the rule. If you
can wire eight objects in `main`, you understand the mechanism the framework
automates -- and when a framework's error says "no bean of type Notes", you will
recognise it as "the composition root did not run for this object".

The one-`new`-per-dependency style has a side effect worth naming: every
dependency is *visible in a constructor signature*. Nothing fetches its own
storage, nothing calls a singleton, nothing hides a `LocalDate.now()` inside a
method. Chapter 16's `Query` record enforced invariants in one place; this does
the same for dependencies -- if a class can reach something you did not hand it,
the constructor does not say so yet, and that is a bug the wiring will not catch.

## The shape of the service

Put the pieces in a line and the request path through every web service in this
book is visible:

```
request → front-end (parse, route) → service (rules) → port → adapter (storage)
                                   ←                 ←        ←
```

Three properties of that line are the whole chapter:

**Each box knows only its right-hand neighbour.** `Web` calls `NotesService`;
`NotesService` calls `Notes`; `InMemoryNotes` calls nothing. A change to one box
is a change to one box, and the compiler holds each seam that the build order and
the port have made real.

**The rules live in the middle.** "A note must have a title", "a title cannot be
posted twice" -- both in `NotesService` (and `Note`'s compact constructor). Not in
the front-end, where they would be enforced only for requests that happened to
arrive through it, and not in the adapter, where they would be enforced only in
whatever storage is plugged in this week. The middle layer is where the product
lives; the rest is machinery it should not care about.

**The middle is testable with nothing.** A `NotesService` over a map can be
tested in nanoseconds, with no socket, no files and no cleanup -- which is why the
web service chapters could test rules with a hand-built runner (Chapter 19) and
only smoke-test the HTTP edge (Chapter 36). A service whose rules live in the
front-end can only be tested through the front-end, and a test suite that needs a
port number to assert on a business rule is slow by construction and flaky by
accident.

That last property is worth the exercise it becomes: the same service, given a
clock instead of reading one, is testable at 9 a.m. and 11 p.m. -- see
Exercise 2.

:::pitfall The port that hands out its own internals

A port's promise is only as strong as the references it returns. Here is a
version of `Notes` whose `all()` returns the store's own list -- "it works",
passes every feature test, and the store is now writable by anyone:

```java run
import java.util.ArrayList;
import java.util.List;

/**
 * The port that leaks. `all()` hands out the store's own list, so the caller is
 * one alias away from editing the store without the port knowing.
 */
public class LeakyPort {
    interface Notes {
        List<String> all();
    }

    static class InMemory implements Notes {
        private final ArrayList<String> backing = new ArrayList<>();

        void seed(String s) { backing.add(s); }

        @Override public List<String> all() { return backing; }
    }

    static class Service {
        private final Notes notes;
        Service(Notes notes) { this.notes = notes; }

        List<String> headlines() { return notes.all(); }
    }

    public static void main(String[] args) {
        InMemory store = new InMemory();
        store.seed("a real note");
        Service service = new Service(store);

        List<String> leaked = service.headlines();
        System.out.println("headlines before : " + service.headlines());
        leaked.add("smuggled in through the leaked reference");
        System.out.println("headlines after  : " + service.headlines());
    }
}
```

```text
headlines before : [a real note]
headlines after  : [a real note, smuggled in through the leaked reference]
```

The caller called a read method and mutated the store. No cast, no reflection,
no -- just a reference that should never have left the boundary. The fix is one
method wide and you have seen it twice already: `List.copyOf(backing)` at the
return, the same move `InMemoryNotes` makes at the top of this chapter and
`Query`'s compact constructor makes for its columns. A port hands out copies of
mutable state, or immutable state, never the thing it is standing in front of.

:::

:::scenario The third front-end

Marketing wants the notes as a CSV file. The request lands as "add CSV export to
the system", and the estimate should be: one new class, zero changes to existing
ones. Here is the whole change, in a self-contained version of the program:

```java run
import java.util.List;

/**
 * The scenario: a third front-end. `Exporter` reads the service and writes CSV.
 * The service was not touched, the port was not touched, and neither
 * front-end knows the other exists.
 */
public class Export {
    record Note(String title, String body) {}

    interface Notes {
        void save(Note note);
        List<Note> all();
    }

    static final class InMemory implements Notes {
        private final List<Note> notes = new java.util.ArrayList<>();
        @Override public void save(Note note) { notes.add(note); }
        @Override public List<Note> all() { return List.copyOf(notes); }
    }

    static final class NotesService {
        private final Notes notes;
        NotesService(Notes notes) { this.notes = notes; }
        void post(String title, String body) { notes.save(new Note(title, body)); }
        List<Note> all() { return notes.all(); }
    }

    static final class Exporter {
        private final NotesService service;
        Exporter(NotesService service) { this.service = service; }

        String csv() {
            StringBuilder csv = new StringBuilder("title,body\n");
            for (Note n : service.all()) {
                csv.append(n.title()).append(',').append(n.body()).append('\n');
            }
            return csv.toString();
        }
    }

    public static void main(String[] args) {
        NotesService service = new NotesService(new InMemory());
        service.post("plan", "measure first");
        service.post("cost", "counts, not clocks");

        System.out.print(new Exporter(service).csv());
    }
}
```

```text
title,body
plan,measure first
cost,counts, not clocks
```

:::solution

1. **The new front-end sits at the top of the shape.** `Exporter` holds a
   `NotesService` and nothing else -- the same dependency the CLI and the web
   layer have. It is a third client of the same middle layer, not a feature
   threaded through the other two.
2. **Nothing existing was edited.** The service, the port and the store are
   byte-identical to the chapter's version. That is the architectural claim made
   concrete: the shape has a place for a new consumer, and the place was already
   wired.
3. **The escape hatch stayed shut.** `all()` hands back a copy, so the exporter
   reads a snapshot and cannot corrupt the store while it formats. A front-end
   that could mutate storage through its read path would have made this feature
   a liability -- see the pitfall above.
4. **Where the rule "CSV escapes commas" lives is the test of the shape.** It
   belongs in the exporter -- the front-end owns its output format, exactly as
   the web front-end owns HTML escaping (Chapter 29). If the *service* had to
   learn CSV because one client wanted it, every future client would inherit the
   concern, and the middle layer would start accreting output formats. The rule
   of thumb: a front-end may format, a service may not.
5. **The cost of this change is the ongoing payment for the architecture.** The
   interfaces, the copying, the root -- all of it bought the property that a new
   feature is a new file. When changes are this cheap, the structure has paid
   for itself; when they are not, the diagram and the code have diverged, and
   the diff of the *last* feature is the honest audit of where.

:::

## Key takeaways

- Architecture is a list of allowed dependencies. Make it enforced or admit it
  is a habit; the difference is whether a violation is a build failure or a
  rumour.
- Compile layers bottom-up, handing each layer only what is below it: an
  upward import then fails with `package ... does not exist`. Compiling all
  sources at once hides the violation, so the build order is the enforcement.
- A port is the service's need written in the service's vocabulary -- `save`,
  `find`, `all` -- never the storage technology's vocabulary.
- An adapter's exceptions are its own; a port either wraps them into an
  exception it owns or does not leak them at all. One `throws SQLException` in a
  port signature puts the database into every signature above it.
- Port-owned failures are usually unchecked, because the caller cannot repair
  the storage layer; keep the `cause` chain so the evidence survives the
  translation.
- The composition root is the only place with `new` for concrete adapters and
  front-ends. Everything else takes what it needs in a constructor. A framework
  automates this wiring; it does not change the rule.
- The request path is front-end → service → port → adapter, and each box knows
  only the next one down. "Swap the store" and "add a front-end" are one-file
  changes because of that line, not because of a diagram.
- Business rules live in the service, where they hold for every front-end and
  every store; a rule enforced in a front-end holds only for requests that
  arrive through it.
- A service whose dependencies are all injected is testable with nothing --
  no socket, no files, no clock you do not control.
- A port hands out copies of mutable state, or immutable state. A reference to
  the store's own list is a write path in disguise.

## Practice

- [ ] Add a failover adapter: `FailoverNotes implements Notes` that wraps two
  other `Notes` and falls back to the second when the first's `save` throws.
  The service must not change, and the composition root must be the only place
  that knows the failover exists.
- [ ] Extract a port from a hidden dependency: write a `GreetingService` whose
  first version calls `LocalTime.now()` directly, then introduce a `Clock` port
  with a production adapter and a fixed test adapter. Show the test adapter
  making the greeting deterministic at two different times of day.
- [ ] Parameterise the composition root: make `main` choose the adapter from an
  argument (`memory` or `snapshot`) and run the whole application against both.
  Report which files changed and confirm the answer is one.
- [ ] Fix the leaky port from the pitfall by copying at the boundary, then
  demonstrate the difference: the same mutation attempt that silently corrupted
  the store must now fail loudly. Explain what `List.copyOf` returns and why the
  failure is an improvement.

## Solutions

:::solution Exercise 1

The failover adapter is the decorator from Chapter 52 applied to the port from
this chapter: same interface, wraps two implementations, adds one behaviour --
survival. The service is unchanged; the composition root is the only code that
knows the primary is a `Broken` store, and swapping the wiring back is deleting
one constructor argument.

Two details carry the weight. The fallback is per-operation: `save` falls back,
`find` merges, `all` merges by title -- because "the primary is down" means
different things for a write and a read, and one blanket try/catch would hide
the difference. And the primary's failure surfaces as the port's own
`StorageException`, caught here inside the adapter that caused it -- so the
service still sees only the port's vocabulary.

```java run
import java.io.Serial;
import java.util.ArrayList;
import java.util.List;
import java.util.Optional;

/**
 * Exercise 1. A failover adapter, written as a decorator of the port. The
 * types are nested so the program runs standalone; in the module they are the
 * files from the top of the chapter, and this is the one new class.
 */
public class Failover {
    record Note(String title, String body) {}

    interface Notes {
        void save(Note note);
        Optional<Note> find(String title);
        List<Note> all();
    }

    static final class InMemory implements Notes {
        private final List<Note> notes = new ArrayList<>();
        @Override public void save(Note note) { notes.add(note); }
        @Override public Optional<Note> find(String title) {
            return notes.stream().filter(n -> n.title().equals(title)).findFirst();
        }
        @Override public List<Note> all() { return List.copyOf(notes); }
    }

    static final class Broken implements Notes {
        @Override public void save(Note note) {
            throw new StorageException("the primary is down");
        }
        @Override public Optional<Note> find(String title) { return Optional.empty(); }
        @Override public List<Note> all() { return List.of(); }
    }

    static class StorageException extends RuntimeException {
        @Serial private static final long serialVersionUID = 1L;
        StorageException(String message) { super(message); }
    }

    static final class NotesService {
        private final Notes notes;
        NotesService(Notes notes) { this.notes = notes; }
        void post(String title, String body) { notes.save(new Note(title, body)); }
        List<String> headlines() {
            return notes.all().stream().map(Note::title).sorted().toList();
        }
    }

    /** The one new class: the port, decorated with a fallback. */
    static final class FailoverNotes implements Notes {
        private final Notes primary;
        private final Notes secondary;

        FailoverNotes(Notes primary, Notes secondary) {
            this.primary = primary;
            this.secondary = secondary;
        }

        @Override public void save(Note note) {
            try {
                primary.save(note);
            } catch (StorageException e) {
                System.out.println("  primary failed (" + e.getMessage() + "), falling back");
                secondary.save(note);
            }
        }

        @Override public Optional<Note> find(String title) {
            Optional<Note> hit = primary.find(title);
            return hit.isPresent() ? hit : secondary.find(title);
        }

        @Override public List<Note> all() {
            List<Note> merged = new ArrayList<>(primary.all());
            for (Note n : secondary.all()) {
                if (merged.stream().noneMatch(m -> m.title().equals(n.title()))) {
                    merged.add(n);
                }
            }
            return List.copyOf(merged);
        }
    }

    public static void main(String[] args) {
        NotesService service = new NotesService(
                new FailoverNotes(new Broken(), new InMemory()));
        service.post("kept", "written while the primary was down");
        service.post("kept-again", "still falling back");
        System.out.println("headlines : " + service.headlines());
    }
}
```

```text
  primary failed (the primary is down), falling back
  primary failed (the primary is down), falling back
headlines : [kept, kept-again]
```

:::

:::solution Exercise 2

The first version's defect is invisible in its own file: `LocalTime.now()` is a
static call, so the constructor says nothing and no test can intercept it. The
port fixes the *visibility* first -- the constructor now declares a dependency
on `Clock` -- and the vocabulary second: the service asks "which part of the
day is it", not "what does `java.time` say", because the service's need is
three-valued and the library's answer is a nanosecond-precision instant.

The production adapter does the translation once, in one class. The test
adapter is a lambda, because a port of one method *is* a functional interface
and the whole adapter is the answer. That asymmetry -- heavy production
adapter, one-line test adapter -- is the normal shape, and it is the sign the
port is sized to the need rather than to the library.

```java run
/**
 * Exercise 2. The dependency that hides inside a static call. The first version
 * of this service called `LocalTime.now()` directly, and no test could make it
 * say anything but what the wall clock said. The port names what the service
 * actually needs -- which part of the day it is -- and the adapters supply it.
 */
public class ClockPort {
    interface Clock {
        String partOfDay();
    }

    static final class GreetingService {
        private final Clock clock;

        GreetingService(Clock clock) { this.clock = clock; }

        String greeting(String name) {
            return switch (clock.partOfDay()) {
                case "morning" -> "Good morning, " + name;
                case "afternoon" -> "Good afternoon, " + name;
                default -> "Good evening, " + name;
            };
        }
    }

    /** The production adapter: it really asks the machine. */
    static final class SystemClock implements Clock {
        @Override public String partOfDay() {
            int hour = java.time.LocalTime.now().getHour();
            if (hour < 12) return "morning";
            if (hour < 18) return "afternoon";
            return "evening";
        }
    }

    /** The test adapter: it says what the test needs it to say. */
    static Clock fixed(String part) {
        return () -> part;
    }

    public static void main(String[] args) {
        GreetingService morning = new GreetingService(fixed("morning"));
        GreetingService evening = new GreetingService(fixed("evening"));
        System.out.println(morning.greeting("Sam"));
        System.out.println(evening.greeting("Sam"));

        GreetingService production = new GreetingService(new SystemClock());
        String real = production.greeting("Sam");
        System.out.println("the real clock answers with one of the three: "
                + (real.startsWith("Good ") && (real.contains("morning")
                    || real.contains("afternoon") || real.contains("evening"))));
    }
}
```

```text
Good morning, Sam
Good evening, Sam
the real clock answers with one of the three: true
```

Note what the last line does and does not claim. The production adapter is
exercised, and the assertion is the *shape* of its answer -- one of the three
values the service switches on -- because which one it returns depends on when
the chapter was run, and a transcript that printed the wall clock's current
answer would not be reproducible on your machine. The deterministic claims
belong to the fixed adapters; the production adapter's contract is checked, not
its current value.

:::

:::solution Exercise 3

One file changed: the composition root gained a `switch` over the store
argument, and everything below it is the chapter's code untouched. That is the
dependency-inversion payoff measured in diffs -- the decision that used to be
baked into every class that said `new InMemoryNotes()` now exists in exactly
one place, and the argument parser in `runWith` refuses anything else loudly
rather than defaulting silently.

The two runs also show why the snapshot adapter refuses `save` instead of
pretending: the memory run posts through the CLI first; the snapshot run has no
CLI post because writing to a snapshot is a programmer error, and the adapter
makes that error an exception at the boundary rather than a silent no-op.

```java run
import java.util.List;

/**
 * Exercise 3. The composition root choosing between adapters at launch. The
 * rest of the program is unchanged; the only `if` in the wiring is the one
 * that reads the command line. The types are nested so it runs standalone.
 */
public class RootByArg {
    record Note(String title, String body) {}

    interface Notes {
        void save(Note note);
        List<Note> all();
    }

    static final class InMemory implements Notes {
        private final List<Note> notes = new java.util.ArrayList<>();
        @Override public void save(Note note) { notes.add(note); }
        @Override public List<Note> all() { return List.copyOf(notes); }
    }

    static final class Snapshot implements Notes {
        private final List<Note> snapshot;
        Snapshot(Note... notes) { this.snapshot = List.of(notes); }
        @Override public void save(Note note) {
            throw new UnsupportedOperationException("a snapshot cannot be written to");
        }
        @Override public List<Note> all() { return snapshot; }
    }

    static final class NotesService {
        private final Notes notes;
        NotesService(Notes notes) { this.notes = notes; }
        void post(String title, String body) { notes.save(new Note(title, body)); }
        List<String> headlines() {
            return notes.all().stream().map(Note::title).sorted().toList();
        }
        int count() { return notes.all().size(); }
    }

    static final class Cli {
        private final NotesService service;
        Cli(NotesService service) { this.service = service; }
        void post(String title, String body) {
            service.post(title, body);
            System.out.println("cli  : posted " + title);
        }
    }

    static final class Web {
        private final NotesService service;
        Web(NotesService service) { this.service = service; }
        String get(String path) {
            if (path.equals("/headlines")) return "200 " + service.headlines();
            if (path.equals("/count")) return "200 " + service.count() + " note(s)";
            return "404";
        }
    }

    public static void main(String[] args) {
        runWith("memory");
        runWith("snapshot");
    }

    /** The whole root, parameterised by the one decision it owns. */
    static void runWith(String choice) {
        Notes store = switch (choice) {
            case "memory" -> new InMemory();
            case "snapshot" -> new Snapshot(new Note("seeded", "from the command line"));
            default -> throw new IllegalArgumentException("unknown store: " + choice);
        };

        NotesService service = new NotesService(store);
        Cli cli = new Cli(service);
        Web web = new Web(service);

        if (choice.equals("memory")) {
            cli.post("first", "into the memory store");
        }
        System.out.println(choice + " -> " + web.get("/headlines"));
        System.out.println(choice + " -> " + web.get("/count"));
    }
}
```

```text
cli  : posted first
memory -> 200 [first]
memory -> 200 1 note(s)
snapshot -> 200 [seeded]
snapshot -> 200 1 note(s)
```

:::

:::solution Exercise 4

`List.copyOf(backing)` returns an immutable copy -- a fresh list that shares no
structure with the store, whose `add` throws `UnsupportedOperationException`.
The caller's mutation attempt now dies *at the moment of the mistake, in the
code that made it*, with an exception that names the operation that is not
allowed -- instead of succeeding and corrupting a store that three other
front-ends are reading.

The failure is an improvement on every axis that matters: it is loud rather
than silent; it happens at the call site rather than later, in a read; and it
happens during the caller's test rather than in production, where the
corruption would have surfaced as data that should not exist. This is the same
judgement as `Query`'s `List.copyOf(columns)` in Chapter 52 and `InMemoryNotes`
at the top of this chapter -- and after this exercise it should look less like a
ritual and more like what it is: the boundary keeping its promise.

```java run
import java.util.ArrayList;
import java.util.List;

/**
 * Exercise 4. The same leaky port, fixed by copying at the boundary. The
 * caller's mutation now dies on the immutable copy the port hands back,
 * instead of corrupting the store.
 */
public class FixedLeak {
    interface Notes {
        List<String> all();
    }

    static class InMemory implements Notes {
        private final ArrayList<String> backing = new ArrayList<>();

        void seed(String s) { backing.add(s); }

        @Override public List<String> all() { return List.copyOf(backing); }
    }

    static class Service {
        private final Notes notes;
        Service(Notes notes) { this.notes = notes; }

        List<String> headlines() { return notes.all(); }
    }

    public static void main(String[] args) {
        InMemory store = new InMemory();
        store.seed("a real note");
        Service service = new Service(store);

        List<String> handed = service.headlines();
        System.out.println("headlines before : " + service.headlines());
        try {
            handed.add("smuggled in through the leaked reference");
        } catch (UnsupportedOperationException e) {
            System.out.println("the mutation      : refused, the list is a copy");
        }
        System.out.println("headlines after  : " + service.headlines());
    }
}
```

```text
headlines before : [a real note]
the mutation      : refused, the list is a copy
headlines after  : [a real note]
```

:::
