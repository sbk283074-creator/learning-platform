---
chapter: 52
part: 9
title: Design Patterns That Earn Their Keep in Java
summary: A pattern earns its name only when there is a change it must absorb; strategy, decorator, builder, template method, visitor and singleton each carry one, and Java 21 shapes every one of them more tightly than the 1994 versions did -- a sealed hierarchy is a strategy the compiler can count, `FilterWriter` is the decorator to copy, a record with a builder refuses invalid state, `AbstractList` is the template method to extend, a sealed switch does a visitor's work without the plumbing, and an enum is the only singleton that survives serialization -- while a `default` arm in a sealed switch quietly throws that exhaustiveness away.
minutes: 75
tags: [patterns, strategy, decorator, builder, template-method, visitor, singleton, sealed, records, switch-expressions]
---

Part VIII looked *under* the code: the class file, the heap, the loaders. Part IX looks
*at* it, and the first question is the oldest one in the trade: which of the named
shapes -- the patterns -- are still worth their names in Java 21?

The honest answer starts with a test. A pattern is not a decoration and not a
vocabulary exercise; it is a shape that survives a *change*. A strategy earns its keep
when a new kind arrives and must be added without editing working code. A decorator
earns its keep when a behaviour must be layered on an operation that already works. A
builder earns its keep when a constructor's argument list stops fitting in a reader's
head. Six shapes pass that test often enough to be worth a chapter, and every one of
them exists in the JDK itself -- `Comparator`, `FilterWriter`, `AbstractList` -- which
is the strongest evidence a pattern can have: the standard library wrote one.

The second half of the answer is that the language has moved. The 1994 versions of
several of these patterns exist to work around what Java could not express; records,
sealed hierarchies and switch expressions retire the workaround while keeping the idea.
So each section here shows the pattern, the change it absorbs, and the shape Java 21
gives it -- including the one thing a sealed hierarchy still cannot do for you, which
is stop you from throwing its exhaustiveness away.

Six ideas, each of which will be run rather than asserted:

1. A strategy is one operation, many implementations -- and sealing the set turns
   "any class that happens to implement this" into "exactly these four, forever".
2. A decorator is the same interface, wrapped -- and `java.io` is where the JDK has
   been writing them for twenty-five years, including the two ways to write one wrong.
3. A builder names its arguments and refuses invalid state, which no constructor of
   six parameters can do.
4. A template method is a skeleton with hooks; `AbstractList` is two hooks and a
   working `List` around them.
5. A visitor and a sealed switch answer the same question in opposite directions:
   one is open to new operations, the other is open to new types.
6. A singleton is a property about *identity*, and serialization breaks it -- unless
   the singleton is an enum.

## The whole thing, running first

Eight files. `Runner` is the entry point and the only one with a `main`; every pattern
is a section that can be run on its own, in the order the chapter discusses them.

```java run-files
// ===== Runner.java =====

/**
 * One entry point. The default run walks the patterns in the order the chapter
 * argues them, with the string-keyed legacy version right after the strategy --
 * because the contrast between those two is the chapter's whole opening move.
 */
public class Runner {
    public static void main(String[] args) throws Exception {
        if (args.length > 0) {
            section(args[0]);
            return;
        }

        System.out.println("--- a strategy as a closed set, and its legacy twin ---");
        Discount.run();
        Kinds.run();

        System.out.println("--- decorator, as java.io already does it ---");
        Chain.run();

        System.out.println("--- builder, on a record ---");
        Query.demo();

        System.out.println("--- template method, on AbstractList ---");
        Rows.demo();

        System.out.println("--- visitor, against the sealed switch ---");
        Faces.demo();

        System.out.println("--- singleton, and the serialization hole ---");
        Singles.run();
    }

    static void section(String name) throws Exception {
        switch (name) {
            case "strategy" -> Discount.run();
            case "legacy" -> Kinds.run();
            case "decorator" -> Chain.run();
            case "builder" -> Query.demo();
            case "template" -> Rows.demo();
            case "visitor" -> Faces.demo();
            case "singleton" -> Singles.run();
            case "scenario" -> Discount.scenario();
            default -> throw new IllegalArgumentException("unknown section: " + name);
        }
    }
}

// ===== Discount.java =====

import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import java.util.Locale;

/**
 * The strategy pattern, as a closed set the compiler can count.
 *
 * One operation -- `apply` -- with four implementations, chosen at run time. What
 * the seal adds is the other half of the contract: the set of implementations is
 * finished, named, and checkable, so a switch over it can be held to exhaustiveness.
 */
public sealed interface Discount permits Discount.None, Discount.Percent,
        Discount.TwoForOne, Discount.Threshold {

    record None() implements Discount {}

    record Percent(int percent) implements Discount {}

    record TwoForOne() implements Discount {}

    record Threshold(int minimum, int off) implements Discount {}

    static int apply(Discount d, int cents) {
        return switch (d) {
            case None n -> cents;
            case Percent p -> cents - cents * p.percent() / 100;
            case TwoForOne t -> cents - cents / 2;
            case Threshold th -> cents >= th.minimum() ? cents - th.off() : cents;
        };
    }

    static String label(Discount d) {
        return switch (d) {
            case None n -> "none";
            case Percent p -> p.percent() + "% off";
            case TwoForOne t -> "two for one";
            case Threshold th -> th.off() + " off over " + th.minimum();
        };
    }

    static void run() {
        int cents = 5000;
        for (Discount d : List.of(new None(), new Percent(10), new TwoForOne(),
                new Threshold(4000, 500))) {
            System.out.printf(Locale.ROOT, "%-18s %5d -> %5d%n", label(d), cents, apply(d, cents));
        }

        List<String> names = new ArrayList<>(List.of("delta", "alpha", "charlie", "bravo"));
        names.sort(Comparator.comparing(String::length).thenComparing(Comparator.naturalOrder()));
        System.out.println("Comparator as a strategy   : " + names);
        System.out.println("Comparator is sealed       : " + Comparator.class.isSealed());
        System.out.println("Discount is sealed         : " + Discount.class.isSealed());
        System.out.println("permitted subtypes         : "
                + Discount.class.getPermittedSubclasses().length);
    }

    static void scenario() {
        List<String> rows = List.of("PERCENT", "TWO_FOR_ONE", "THRESHOLD");
        List<String> ignored = rows.stream().filter(k -> Kinds.legacy(k, 5000) == 5000).toList();
        System.out.println("kinds the database can return : " + rows.size());
        System.out.println("kinds the legacy chain prices : " + (rows.size() - ignored.size()));
        System.out.println("kinds it silently ignores     : " + ignored);
        System.out.println("permitted subtypes, sealed    : "
                + Discount.class.getPermittedSubclasses().length);
        System.out.printf(Locale.ROOT, "the row that shipped at full price: legacy %d, sealed %d%n",
                Kinds.legacy("THRESHOLD", 5000), apply(new Threshold(4000, 500), 5000));
    }
}

// ===== Kinds.java =====

import java.util.List;
import java.util.Locale;

/**
 * The same rule as Discount, keyed by a String -- the version that cannot be
 * checked. There is no type named `kind`, so the compiler cannot count the kinds,
 * cannot notice a missing one, and cannot tell a typo from a new requirement.
 */
public class Kinds {

    static int legacy(String kind, int cents) {
        switch (kind) {
            case "PERCENT": return cents - cents / 10;
            case "TWO_FOR_ONE": return cents - cents / 2;
            default: return cents;
        }
    }

    static void run() {
        for (String kind : List.of("PERCENT", "TWO_FOR_ONE", "THRESHOLD", "TYPO")) {
            System.out.printf(Locale.ROOT, "%-12s -> %5d%n", kind, legacy(kind, 5000));
        }
        System.out.println("a new kind and a typo are indistinguishable : "
                + (legacy("THRESHOLD", 5000) == legacy("TYPO", 5000)));
    }
}

// ===== Chain.java =====

import java.io.BufferedWriter;
import java.io.FilterWriter;
import java.io.IOException;
import java.io.StringWriter;
import java.io.Writer;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Locale;

/**
 * The decorator pattern: java.io's own shape, and the two ways to write it wrong.
 *
 * Every class here wraps a Writer it was handed, keeps the Writer's type, and adds
 * one behaviour. The two wrong ways are both in here on purpose: a decorator that
 * forgets one path into the interface, and a decorator that forgets to delegate
 * `close()`.
 */
public class Chain {

    /** A decorator that counts the payload -- but only on the paths it overrode. */
    static final class Counting extends FilterWriter {
        private int chars;

        Counting(Writer out) { super(out); }

        int chars() { return chars; }

        @Override public void write(int c) throws IOException { chars++; out.write(c); }

        @Override public void write(char[] buf, int off, int len) throws IOException {
            chars += len;
            out.write(buf, off, len);
        }
    }

    /** Intercepts one path into the interface. The other one goes straight past. */
    static final class Upper extends FilterWriter {
        Upper(Writer out) { super(out); }

        @Override public void write(char[] buf, int off, int len) throws IOException {
            out.write(new String(buf, off, len).toUpperCase(Locale.ROOT));
        }
    }

    /** The same decorator, with every path into the interface intercepted. */
    static final class UpperFixed extends FilterWriter {
        UpperFixed(Writer out) { super(out); }

        @Override public void write(char[] buf, int off, int len) throws IOException {
            out.write(new String(buf, off, len).toUpperCase(Locale.ROOT));
        }

        @Override public void write(String str, int off, int len) throws IOException {
            out.write(str.substring(off, off + len).toUpperCase(Locale.ROOT));
        }
    }

    /** A decorator that decided close() had nothing to do. */
    static final class Dropped extends FilterWriter {
        Dropped(Writer out) { super(out); }

        @Override public void close() { }
    }

    /** The same decorator, delegating close() by inheritance. */
    static final class Pass extends FilterWriter {
        Pass(Writer out) { super(out); }
    }

    static void run() throws IOException {

        StringWriter sink = new StringWriter();
        Counting counting = new Counting(sink);
        try (Writer w = counting) {
            w.write("decorator");
            w.write('!');
        }
        System.out.println("the sink received      : " + sink);
        System.out.println("the counter saw        : " + counting.chars()
                + " of " + sink.toString().length());

        StringWriter viaChars = new StringWriter();
        try (Writer w = new Upper(viaChars)) {
            w.write("shout".toCharArray());
        }
        System.out.println("via write(char[])      : " + viaChars);

        StringWriter viaString = new StringWriter();
        try (Writer w = new Upper(viaString)) {
            w.write("shout");
        }
        System.out.println("via write(String)      : " + viaString);

        StringWriter fixed = new StringWriter();
        try (Writer w = new UpperFixed(fixed)) {
            w.write("shout");
        }
        System.out.println("via write(String), fix : " + fixed);

        Path dir = Files.createTempDirectory("decorator");
        Path dropped = dir.resolve("dropped.txt");
        try (Writer w = new Dropped(new BufferedWriter(Files.newBufferedWriter(dropped)))) {
            w.write("hello, world");
        }
        Path passed = dir.resolve("passed.txt");
        try (Writer w = new Pass(new BufferedWriter(Files.newBufferedWriter(passed)))) {
            w.write("hello, world");
        }
        System.out.println("close() not delegated  : " + Files.size(dropped) + " bytes");
        System.out.println("close() delegated      : " + Files.size(passed) + " bytes");
    }
}

// ===== Query.java =====

import java.util.List;

/**
 * A record that cannot exist in an invalid state, and a builder that names its
 * arguments. The compact constructor is the guard: no Query can be built without
 * a table, a positive limit and a non-negative offset, whoever builds it.
 */
public record Query(String table, List<String> columns, String where,
                    String order, int limit, int offset) {

    public Query {
        if (table == null || table.isBlank()) {
            throw new IllegalArgumentException("table is required");
        }
        if (limit <= 0) {
            throw new IllegalArgumentException("limit must be positive, got " + limit);
        }
        if (offset < 0) {
            throw new IllegalArgumentException("offset must not be negative, got " + offset);
        }
        columns = List.copyOf(columns);
    }

    static Builder builder() { return new Builder(); }

    static final class Builder {
        private String table;
        private List<String> columns = List.of("*");
        private String where;
        private String order;
        private int limit = 50;
        private int offset;

        Builder table(String t) { this.table = t; return this; }
        Builder columns(String... c) { this.columns = List.of(c); return this; }
        Builder where(String w) { this.where = w; return this; }
        Builder order(String o) { this.order = o; return this; }
        Builder limit(int n) { this.limit = n; return this; }
        Builder offset(int n) { this.offset = n; return this; }

        Query build() { return new Query(table, columns, where, order, limit, offset); }
    }

    static void demo() {
        Query defaults = builder().table("notes").build();
        Query explicit = builder().table("notes").columns("id", "title")
                .where("title like ?").order("created desc").limit(20).offset(40).build();
        System.out.println("defaults  : " + defaults);
        System.out.println("explicit  : " + explicit);

        int optional = 5;
        System.out.println("optional fields : " + optional
                + " -> constructors for every combination: " + (1 << optional));

        Query intended = builder().table("notes").limit(20).offset(40).build();
        Query swapped = new Query("notes", List.of("*"), null, null, 40, 20);
        System.out.println("intended  : " + intended);
        System.out.println("swapped   : " + swapped);
        System.out.println("the compiler accepted both : " + !intended.equals(swapped));
    }
}

// ===== Rows.java =====

import java.lang.reflect.Method;
import java.util.AbstractList;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;

/**
 * The template method: two hooks in, the rest of List out.
 *
 * AbstractList implements indexOf, contains, subList, iteration, equals and
 * hashCode in terms of the two methods a subclass writes -- get and size. The
 * skeleton is fixed; the hooks are the only thing a subclass supplies.
 */
public class Rows extends AbstractList<String> {

    private final String[] data;

    Rows(String... data) { this.data = data; }

    @Override public String get(int index) { return data[index]; }

    @Override public int size() { return data.length; }

    static void demo() {
        Rows rows = new Rows("b", "a", "c");
        List<String> plain = new ArrayList<>(List.of("b", "a", "c"));
        System.out.println("indexOf(\"a\")      : " + rows.indexOf("a"));
        System.out.println("contains(\"c\")     : " + rows.contains("c"));
        System.out.println("subList(1, 3)      : " + rows.subList(1, 3));
        System.out.println("iteration order    : " + String.join("-", rows));
        System.out.println("equals(ArrayList)  : " + rows.equals(plain));
        System.out.println("hashCode matches   : " + (rows.hashCode() == plain.hashCode()));

        List<String> written = Arrays.stream(Rows.class.getDeclaredMethods())
                .filter(m -> !m.isSynthetic() && !m.isBridge())
                .map(Method::getName).sorted().toList();
        long bridges = Arrays.stream(Rows.class.getDeclaredMethods())
                .filter(Method::isBridge).count();
        System.out.println("declared methods   : " + written);
        System.out.println("bridge methods     : " + bridges);
    }
}

// ===== Faces.java =====

import java.lang.reflect.Method;
import java.util.Arrays;
import java.util.List;
import java.util.Locale;

/**
 * The visitor against the sealed switch: the same answer, two places to edit.
 *
 * The hierarchy is sealed either way. The visitor carries its operation in an
 * object, so a new operation is a new class and a new type is an edit to every
 * visitor. The switch carries its operation in code, so a new type is one case in
 * every switch and a new operation is a new switch. Pick the direction your
 * changes actually come from.
 */
public class Faces {

    sealed interface Face permits Circle, Square, Triangle {
        <T> T accept(Visitor<T> visitor);
    }

    record Circle(double r) implements Face {
        @Override public <T> T accept(Visitor<T> visitor) { return visitor.circle(this); }
    }

    record Square(double s) implements Face {
        @Override public <T> T accept(Visitor<T> visitor) { return visitor.square(this); }
    }

    record Triangle(double b, double h) implements Face {
        @Override public <T> T accept(Visitor<T> visitor) { return visitor.triangle(this); }
    }

    interface Visitor<T> {
        T circle(Circle c);
        T square(Square s);
        T triangle(Triangle t);
    }

    static final class Area implements Visitor<Double> {
        @Override public Double circle(Circle c) { return Math.PI * c.r() * c.r(); }
        @Override public Double square(Square s) { return s.s() * s.s(); }
        @Override public Double triangle(Triangle t) { return 0.5 * t.b() * t.h(); }
    }

    static final class Label implements Visitor<String> {
        @Override public String circle(Circle c) { return "circle r=" + c.r(); }
        @Override public String square(Square s) { return "square s=" + s.s(); }
        @Override public String triangle(Triangle t) { return "triangle " + t.b() + "x" + t.h(); }
    }

    static double area(Face f) {
        return switch (f) {
            case Circle c -> Math.PI * c.r() * c.r();
            case Square s -> s.s() * s.s();
            case Triangle t -> 0.5 * t.b() * t.h();
        };
    }

    static String label(Face f) {
        return switch (f) {
            case Circle c -> "circle r=" + c.r();
            case Square s -> "square s=" + s.s();
            case Triangle t -> "triangle " + t.b() + "x" + t.h();
        };
    }

    static void demo() {
        List<Face> faces = List.of(new Circle(1), new Square(3), new Triangle(4, 5));
        Visitor<Double> area = new Area();
        Visitor<String> label = new Label();
        boolean agree = true;
        for (Face f : faces) {
            double viaVisitor = f.accept(area);
            double viaSwitch = area(f);
            agree &= viaVisitor == viaSwitch;
            System.out.printf(Locale.ROOT, "%-16s visitor %8.4f  switch %8.4f%n",
                    label(f), viaVisitor, viaSwitch);
        }
        System.out.println("the two designs agree      : " + agree);
        System.out.println("a second operation, one class : " + faces.get(2).accept(label));
        System.out.println("permitted subtypes         : "
                + Face.class.getPermittedSubclasses().length);
        System.out.println("methods every visitor owes : "
                + Visitor.class.getDeclaredMethods().length);
        System.out.println("their names                : "
                + Arrays.stream(Visitor.class.getDeclaredMethods())
                        .map(Method::getName).sorted().toList());
    }
}

// ===== Singles.java =====

import java.io.ByteArrayInputStream;
import java.io.ByteArrayOutputStream;
import java.io.ObjectInputStream;
import java.io.ObjectOutputStream;
import java.io.Serializable;

/**
 * Three ways to write a singleton, and the one property that tells them apart.
 *
 * Serialization is the hole: it produces a second instance of any serializable
 * class it is handed. The enum survives because the JVM serializes an enum as its
 * name and reads it back as the existing constant; a plain class needs
 * `readResolve` to say "one instance" itself; and the holder idiom -- the lazy,
 * thread-safe one -- is only safe because it is not Serializable at all.
 */
public class Singles {

    enum Config {
        INSTANCE;
        private int limit = 10;
        int limit() { return limit; }
        void limit(int n) { this.limit = n; }
    }

    static final class Plain implements Serializable {
        private static final long serialVersionUID = 1L;
        static final Plain INSTANCE = new Plain();
        private int limit = 10;
        int limit() { return limit; }
        void limit(int n) { this.limit = n; }
    }

    static final class Guarded implements Serializable {
        private static final long serialVersionUID = 1L;
        static final Guarded INSTANCE = new Guarded();
        private int limit = 10;
        int limit() { return limit; }
        void limit(int n) { this.limit = n; }
        private Object readResolve() { return INSTANCE; }
    }

    static final class Holder {
        private static final Holder INSTANCE = new Holder();
        private int limit = 10;
        int limit() { return limit; }
    }

    static Object roundTrip(Object value) throws Exception {
        ByteArrayOutputStream bytes = new ByteArrayOutputStream();
        try (ObjectOutputStream out = new ObjectOutputStream(bytes)) {
            out.writeObject(value);
        }
        try (ObjectInputStream in =
                     new ObjectInputStream(new ByteArrayInputStream(bytes.toByteArray()))) {
            return in.readObject();
        }
    }

    static void run() throws Exception {
        System.out.println("enum         survives a round trip : "
                + (roundTrip(Config.INSTANCE) == Config.INSTANCE));
        System.out.println("plain class  survives a round trip : "
                + (roundTrip(Plain.INSTANCE) == Plain.INSTANCE));
        System.out.println("readResolve  survives a round trip : "
                + (roundTrip(Guarded.INSTANCE) == Guarded.INSTANCE));

        Config enumCopy = (Config) roundTrip(Config.INSTANCE);
        Plain plainCopy = (Plain) roundTrip(Plain.INSTANCE);
        Config.INSTANCE.limit(99);
        Plain.INSTANCE.limit(99);
        System.out.println("the enum's copy carries the change  : " + enumCopy.limit());
        System.out.println("the class's copy has its own state  : " + plainCopy.limit());
        System.out.println("the holder is still one object      : "
                + (Holder.INSTANCE == Holder.INSTANCE));
    }
}
```

```text
--- a strategy as a closed set, and its legacy twin ---
none                5000 ->  5000
10% off             5000 ->  4500
two for one         5000 ->  2500
500 off over 4000   5000 ->  4500
Comparator as a strategy   : [alpha, bravo, delta, charlie]
Comparator is sealed       : false
Discount is sealed         : true
permitted subtypes         : 4
PERCENT      ->  4500
TWO_FOR_ONE  ->  2500
THRESHOLD    ->  5000
TYPO         ->  5000
a new kind and a typo are indistinguishable : true
--- decorator, as java.io already does it ---
the sink received      : decorator!
the counter saw        : 1 of 10
via write(char[])      : SHOUT
via write(String)      : shout
via write(String), fix : SHOUT
close() not delegated  : 0 bytes
close() delegated      : 12 bytes
--- builder, on a record ---
defaults  : Query[table=notes, columns=[*], where=null, order=null, limit=50, offset=0]
explicit  : Query[table=notes, columns=[id, title], where=title like ?, order=created desc, limit=20, offset=40]
optional fields : 5 -> constructors for every combination: 32
intended  : Query[table=notes, columns=[*], where=null, order=null, limit=20, offset=40]
swapped   : Query[table=notes, columns=[*], where=null, order=null, limit=40, offset=20]
the compiler accepted both : true
--- template method, on AbstractList ---
indexOf("a")      : 1
contains("c")     : true
subList(1, 3)      : [a, c]
iteration order    : b-a-c
equals(ArrayList)  : true
hashCode matches   : true
declared methods   : [demo, get, size]
bridge methods     : 1
--- visitor, against the sealed switch ---
circle r=1.0     visitor   3.1416  switch   3.1416
square s=3.0     visitor   9.0000  switch   9.0000
triangle 4.0x5.0 visitor  10.0000  switch  10.0000
the two designs agree      : true
a second operation, one class : triangle 4.0x5.0
permitted subtypes         : 3
methods every visitor owes : 3
their names                : [circle, square, triangle]
--- singleton, and the serialization hole ---
enum         survives a round trip : true
plain class  survives a round trip : false
readResolve  survives a round trip : true
the enum's copy carries the change  : 99
the class's copy has its own state  : 10
the holder is still one object      : true
```

Six sections in one run. Read them in order, because they are one argument: each
pattern carries a change, and each is smaller in Java 21 than the textbook version
because parts of it moved into the language:

- The first is the pair this chapter opens with -- a strategy as a sealed set, and
  the same rule keyed by a string, which cannot be checked by anything.
- The second is a decorator with two mistakes built in on purpose, both of which
  the transcript catches.
- The third is a builder on a record, and the two-argument swap that both compile.
- The fourth is a class that implements `List` in two methods.
- The fifth runs the same computation through a visitor and a sealed switch and
  prints both answers side by side.
- The sixth serializes three singletons and gets one identity back, three, and one.

## One operation, many implementations: strategy

A strategy is one operation with a hole in it where the implementation goes. The
classic Java form is an interface, an anonymous class per implementation, and a
`setStrategy` somewhere -- and every part of that is still right except the
ceremony, which the language has been absorbing one release at a time. A lambda
made single-method strategies weightless (Chapter 14); records made
multi-field strategies -- a percent, a threshold -- two lines each (Chapter 16);
and a sealed hierarchy finishes the job, because it turns "any class that
implements this" into a set with a fixed membership:

```sh run-project
echo "--- the strategy section, on its own ---"
java -cp out Runner strategy
```

```text
--- the strategy section, on its own ---
none                5000 ->  5000
10% off             5000 ->  4500
two for one         5000 ->  2500
500 off over 4000   5000 ->  4500
Comparator as a strategy   : [alpha, bravo, delta, charlie]
Comparator is sealed       : false
Discount is sealed         : true
permitted subtypes         : 4
```

The middle of that transcript is a different strategy, and a famous one:
`Comparator.comparing(String::length).thenComparing(Comparator.naturalOrder())` is
one operation -- ordering -- with the implementation injected at the call site.
`sort` is the strategy consumer; the comparator is the strategy. The JDK is full of
this shape: `Runnable` is a strategy for "what to run", `FilenameFilter` for "which
files", `Formatter` for "how to lay text out". `Comparator` is deliberately *not*
sealed -- anyone may write one, which is the point of an open set.

`Discount` is the other design, and the transcript prints the difference as three
lines of reflection. `Comparator is sealed: false`; `Discount is sealed: true`, with
exactly 4 permitted subtypes. A strategy is an open set when implementations come
from everywhere and nobody can name them all -- plugins, user code, libraries that
have not been written yet. It is a closed set when they come from your own domain
and you *can* name them all, and closing it buys the thing the open set can never
have: a switch over the type that the compiler holds to completeness.

The legacy twin shows what the same rule looks like with no type to check:

```sh run-project
echo "--- the string-keyed version, on its own ---"
java -cp out Runner legacy
```

```text
--- the string-keyed version, on its own ---
PERCENT      ->  4500
TWO_FOR_ONE  ->  2500
THRESHOLD    ->  5000
TYPO         ->  5000
a new kind and a typo are indistinguishable : true
```

`legacy` is a perfectly ordinary method, and two of its four inputs are wrong in
ways nothing can see. `THRESHOLD` is a kind the business invented and nobody
handled; `TYPO` is a key nobody meant at all. Both come back priced at full, and
the last line is the indictment: from inside this method, a new requirement and a
typo are the same event. This is not a strawman -- it is what "the kind lives in a
database column" looks like in every codebase that has not promoted the column to
a type. The scenario at the end of the chapter shows the version of this where the
rows are real and the loss is real.

The sealed version has its own failure mode, and it is a better failure mode: the
compiler refuses to let it happen. Drop one case from a switch expression over a
sealed type:

```java bad
sealed interface Discount permits None, Percent, TwoForOne, Threshold {}
record None() implements Discount {}
record Percent(int percent) implements Discount {}
record TwoForOne() implements Discount {}
record Threshold(int minimum, int off) implements Discount {}

public class Incomplete {
    static int price(Discount d) {
        return switch (d) {
            case None n -> 5000;
            case Percent p -> 5000 - 5000 * p.percent() / 100;
        };
    }

    public static void main(String[] args) {}
}
```

```text
Incomplete.java:9: error: the switch expression does not cover all possible input values
        return switch (d) {
               ^
```

That is the whole argument for sealing a strategy in one diagnostic. The same
omission in the string-keyed version is a row priced at full on a Tuesday, found by
an accountant. Here it is found by `javac`, at build time, with the file and line
named -- and the fix is one arm, after which the compiler re-checks the set
automatically every time the hierarchy changes.

## Same interface, wrapped: decorator

A decorator implements the interface of the thing it wraps, holds the thing it
wraps, and adds one behaviour around it. The JDK's stream and reader classes are
decorators all the way down -- `new BufferedReader(new FileReader(path))` is a
buffering decorator around a file-reading one -- and `FilterWriter` is the JDK's
own base class for writing one, which is why this section is written against it
rather than against a hand-rolled `Shape` interface. Extend `FilterWriter`, add one
behaviour, and your class is a `Writer` that any `Writer`-taking code accepts.

The transcript has four results, and the first two are the two ways to write a
decorator wrong:

- **The counting decorator saw 1 of 10.** It overrode `write(int)` and
  `write(char[], int, int)` -- and the payload went through `write(String)`.
  `FilterWriter`'s contract is that *every* path delegates straight to the wrapped
  writer: its own `write(String, int, int)` calls `out.write(str, off, len)`
  directly, never the `char[]` override. So the string sailed past the counter,
  which only saw the `'!'` that genuinely went through `write(int)`. Nine characters
  written, one counted, no error anywhere.
- **The uppercasing decorator worked through `char[]` and did nothing through
  `String`** -- `SHOUT` versus `shout`. Same disease, one level up: the decorator
  changed the behaviour on the path it overrode and silently passed the other
  path through unchanged. `UpperFixed` overrides every path that can carry text,
  and both routes now agree.

```sh run-project
echo "--- the decorator section, on its own ---"
java -cp out Runner decorator
```

```text
--- the decorator section, on its own ---
the sink received      : decorator!
the counter saw        : 1 of 10
via write(char[])      : SHOUT
via write(String)      : shout
via write(String), fix : SHOUT
close() not delegated  : 0 bytes
close() delegated      : 12 bytes
```

The last two lines are the wrong way that is not about data paths at all. `Dropped`
overrides `close()` with an empty body, so when try-with-resources closes the
decorator, the decorator closes nothing -- and the `BufferedWriter` beneath it
never flushes its buffer. Twelve characters written, **0 bytes on disk**. `Pass`
inherits `FilterWriter`'s `close()`, which delegates, and the same twelve
characters land. That is the decorator contract in its sharpest form: you wrapped a
thing whose caller expects it to behave like the thing, and *every* method you do
not delegate is a promise you broke -- including the one try-with-resources calls.

The behaviour-adding half of the pattern is exactly as advertised: `Counting` is
seven lines, `UpperFixed` is nine, and both make any `Writer` countable or
uppercasing without its knowledge. `java.io` ships dozens of these; `BufferedWriter`
itself is one. The pattern is not in doubt. The lesson is that a decorator has an
interface-shaped surface and you own *all* of it, not the parts you thought of.

:::pitfall The decorator with a silent gap

A decorator that misses a path produces no exception, no warning and no test
failure on the input the test happens to use. `Upper` was correct for every
caller that wrote `char[]` and silently wrong for every caller that wrote
`String` -- and both callers exist in real code, because an interface with N
entry points has N ways in.

The defense is mechanical, not attentive:

1. **Count the paths before you write the decorator.** `Writer` has five `write`
   overloads plus `close` and `flush`. Every one is a promise the decorator makes
   the moment it claims the type.
2. **Or do not override what you mean to pass through.** `Pass` overrides nothing
   and is correct, because `FilterWriter`'s defaults already delegate. The
   dangerous decorator is the one that overrides *some* data paths but inherits
   others from a class whose defaults do something else.
3. **Write the test for the entry point you did not use.** The transcript's
   `via write(String)` line exists because the `char[]` test passed while the
   `String` path was broken. A decorator's test suite is a list of the
   interface's methods, and the ones you did not think of are the ones that
   break in production.

:::

## Named arguments by other means: builder

The builder exists for two problems, and `Query` has both. The first is
readability: a constructor call with five optional parameters is a list of
positional values that only the declaration can explain. The second is
combinatorics: with 5 optional fields, supporting "constructor for every
combination" means 2⁵ = 32 overloads -- and the transcript prints that number
because it is the honest size of the alternative.

```sh run-project
echo "--- the builder section, on its own ---"
java -cp out Runner builder
```

```text
--- the builder section, on its own ---
defaults  : Query[table=notes, columns=[*], where=null, order=null, limit=50, offset=0]
explicit  : Query[table=notes, columns=[id, title], where=title like ?, order=created desc, limit=20, offset=40]
optional fields : 5 -> constructors for every combination: 32
intended  : Query[table=notes, columns=[*], where=null, order=null, limit=20, offset=40]
swapped   : Query[table=notes, columns=[*], where=null, order=null, limit=40, offset=20]
the compiler accepted both : true
```

The builder call reads the way the constructor call cannot: `.limit(20).offset(40)`
names its arguments, and `.build()` is the single place where defaults are filled
in. The last three lines are the part worth pausing on. `intended` and `swapped`
differ only in which of the two adjacent `int` values came first, and **the
compiler accepted both** -- `40, 20` and `20, 40` are both legal
`Query(...)` calls, they mean different things, and nothing in the language
distinguishes them. That is the positional-argument hazard the builder exists to
defuse: `limit` and `offset` are adjacent `int`s, and every adjacent pair of
same-typed parameters is one code review away from being swapped forever.

The other half of the pattern is the compact constructor, and it is the reason the
builder returns `Query` rather than `Builder` being trusted. Guard clauses run for
*every* construction -- builder, direct constructor, deserialization, whoever --
so `table is required`, `limit must be positive` and `offset must not be negative`
are invariants of the type, not conventions of one call site. `columns =
List.copyOf(columns)` is the same idea for mutability: the record stores a
defensively copied, immutable list, so a caller who later mutates the list they
passed in mutates only their own copy.

When *not* to write one: a record with two or three fields where every
combination is legal does not need a builder, and the constructor is shorter,
clearer and checked by the same compact constructor. The builder's cost is real --
a second class, six nearly identical methods -- and it is paid back only by the
two problems above. `StringBuilder` is the shape at its most successful: an
object whose whole job is to be assembled incrementally before the immutable
result is built.

## Two hooks and the rest follows: template method

The template method is a skeleton that calls hooks. The skeleton is fixed --
written once, in the base class -- and the hooks are the small, well-specified
methods a subclass supplies. `AbstractList` is the JDK's purest example, and
`Rows` extends it by writing two methods:

```sh run-project
echo "--- the template method section, on its own ---"
java -cp out Runner template
```

```text
--- the template method section, on its own ---
indexOf("a")      : 1
contains("c")     : true
subList(1, 3)      : [a, c]
iteration order    : b-a-c
equals(ArrayList)  : true
hashCode matches   : true
declared methods   : [demo, get, size]
bridge methods     : 1
```

Everything in that transcript except the last two lines came from `AbstractList`'s
skeleton, not from `Rows`. `indexOf` walks `get` until it finds a match;
`contains` delegates to `indexOf`; `subList` builds a view over `get` and `size`;
iteration and `equals` and `hashCode` are defined element-wise over the same two
hooks. Six operations implemented once, in the base class, correctly, for every
list that will ever exist -- and a subclass supplies the two methods that say
what *its* storage looks like. The class declares only `demo`, `get` and `size`
(the `demo` static method is this chapter's harness, not the pattern); everything
else it inherited working.

The last two lines measure the machinery under one override. `get` is
`public String get(int)` overriding `AbstractList<E>.get(int)` where `E` is
erased to `Object` -- Chapter 11's erasure, and Chapter 49's bridge methods, made
concrete: the compiler generated one extra method, the *bridge*, whose body
erases to `Object get(int)` and forwards to the `String` one. One bridge, for one
generic override, and every unqualified `List<String>` call site goes through it
at run time. That is the pattern's machinery made visible, and it is why the
reflection in the transcript filters `isBridge()` before listing what was
"written".

Template method sits opposite strategy on the reuse axis, and the pairing is the
exam question: **the template method reuses code through inheritance; the
strategy reuses behaviour through composition.** `Rows` *is* a `List` and
inherits six operations; a strategy *has* an operation injected and keeps its own
type unchanged. Inheritance is the right tool when the subclass is genuinely the
same kind of thing with different storage; composition is the right tool when the
variation is a behaviour that could outlive or outgrow the host. `ArrayList` and
`Rows` are both lists with different backing stores -- inheritance. `sort` taking
a `Comparator` is a sort that works for any ordering ever written -- composition.
When both would work, composition degrades better, because an injected strategy
can be swapped at run time and a base class cannot be un-inherited.

## The same answer, two places to edit: visitor

A closed hierarchy with operations scattered across it is the oldest
double-dispatch problem in the trade, and Java has two answers whose trade-off is
exact. `Faces` runs both on the same hierarchy and prints both answers side by
side:

```sh run-project
echo "--- the visitor section, on its own ---"
java -cp out Runner visitor
```

```text
--- the visitor section, on its own ---
circle r=1.0     visitor   3.1416  switch   3.1416
square s=3.0     visitor   9.0000  switch   9.0000
triangle 4.0x5.0 visitor  10.0000  switch  10.0000
the two designs agree      : true
a second operation, one class : triangle 4.0x5.0
permitted subtypes         : 3
methods every visitor owes : 3
their names                : [circle, square, triangle]
```

The two designs agree, which is the point: they are the same computation with the
operation stored in different places. The visitor stores it in an object
implementing three methods -- the transcript prints the interface's three method
names, which is the tax every visitor pays: one method per type, in every
operation, forever. The sealed switch stores it in code, and needs no `accept`
plumbing at all.

Which one to choose is a question about *where your changes come from*, and the
answer is a table:

| Your changes arrive as... | Choose | Why |
| --- | --- | --- |
| New operations on a fixed set of types | visitor | A new operation is one new class; no existing code is touched |
| New types in a growing hierarchy | sealed switch | The compiler lists every switch that needs the new case |
| Both, unpredictably | sealed switch, and accept it | The switch failure mode (a compile error) is cheaper than the visitor's (an interface change) |

The asymmetry in the last row is the modern verdict, and it is the reason this
book has used sealed switches since Chapter 16. The visitor's cost for a new type
is "edit every visitor" -- a compile error too, *if* every visitor is an
interface implementation the compiler can see, and a silent gap if any
"visitor" is actually a concrete class somebody subclassed. The sealed switch's
cost for a new operation is "find all the switches" -- unassisted, but a switch
expression without a default cannot be wrong silently; it either covers the type
or it does not compile. Both designs are closed hierarchies; the switch version
gets the compiler's help in both directions, the visitor only in one.

Keep the visitor in your vocabulary for the case where operations are genuinely
plugins -- supplied by other people, at run time, against a hierarchy you ship.
That is what `FileVisitor` in `java.nio` is: a hierarchy (a file tree) you walk
with an operation someone else wrote. When the operations are yours, the sealed
switch is the same idea with the plumbing deleted.

## One instance, three ways: singleton

A singleton is a promise about identity: every caller who asks gets the same
object. Most discussions stop at the two ways to enforce it lazily, and miss the
property that actually distinguishes the implementations -- what happens when the
instance crosses a boundary the language does not control. `Singles` tests the
sharpest one:

```sh run-project
echo "--- the singleton section, on its own ---"
java -cp out Runner singleton
```

```text
--- the singleton section, on its own ---
enum         survives a round trip : true
plain class  survives a round trip : false
readResolve  survives a round trip : true
the enum's copy carries the change  : 99
the class's copy has its own state  : 10
the holder is still one object      : true
```

Serialization produced a *second instance* of `Plain`: `roundTrip` wrote the
singleton out and read back a new object with the same field values, and `==` said
`false`. That is not a bug in serialization; it is what it is specified to do --
construct a fresh object from the field data. The singleton promise held inside
one JVM and broke the moment the object left it, and the two state lines show the
practical damage: the original's `limit` is 99, the deserialized copy's is 10,
and any code holding the copy is now looking at a different singleton than the
rest of the process.

The two repairs are in the same transcript. `readResolve` is the class saying "on
the way back in, replace whatever you built with the one true instance" -- one
private method, and identity survives. The enum gets the same result with no
code at all, because an enum is serialized as its *name* and deserialized by
looking the name up among the constants that already exist: there is no step at
which a second instance could be constructed, which is why `Effective Java`
states the enum-singleton rule as flatly as it does. And the enum's copy carries
the change -- 99 -- for the reason the first line implies: the "copy" *is* the
original, because deserialization resolved to the existing constant.

The holder idiom is the lazy one, and it is correct for a reason worth connecting
to Chapter 51: `Holder.INSTANCE` is a class initialization, and the JVM
specification guarantees class initialization happens once per loader, under a
lock, however many threads race to trigger it. No `synchronized`, no
double-checked locking, no `volatile` -- the language already had the guarantee,
and the holder idiom is just the shape that hands it your lazy construction for
free. Its one gap is deliberate: the transcript does not round-trip `Holder`
because it is not `Serializable` -- and for a singleton, *not being serializable
is a feature*. The one hole it does have is the one from Chapter 51: two class
loaders produce two `Holder` classes, and therefore two instances. A singleton is
one instance *per loader*, and the containers and application servers of the
world are built on exactly that boundary.

:::scenario The kind that shipped at full price

A store's discounts live in a database column called `kind`. The pricing code is
`Kinds.legacy` from the top of this chapter -- a `switch` on the string with a
`default`. The business launches a new promotion: 500 off orders over 4000. The
column is populated with `THRESHOLD`, the code is deployed, and nothing fails.

```sh run-project
echo "--- the scenario: three rows go through the legacy chain ---"
java -cp out Runner scenario
```

```text
--- the scenario: three rows go through the legacy chain ---
kinds the database can return : 3
kinds the legacy chain prices : 2
kinds it silently ignores     : [THRESHOLD]
permitted subtypes, sealed    : 4
the row that shipped at full price: legacy 5000, sealed 4500
```

:::solution

1. **The new kind is not an error anywhere.** Three kinds in the database, two
   priced, one ignored -- and `legacy` returns a perfectly good number for all
   three. The `default` arm was written as a safety net and it is a price
   printer: it prints 5000, which is a legal total, on a kind that should have
   printed 4500.
2. **The loss is exact and invisible.** The last line puts the two prices side by
   side: 5000 through the legacy chain, 4500 through the sealed `Discount`. Every
   qualifying row in the database is 500 cents too expensive until a human
   notices -- and no stack trace, log line or test will say why.
3. **The sealed version makes the same launch a compile error.** Add
   `record Threshold` to the hierarchy and every switch over `Discount` stops
   compiling until it names the new kind. The compiler cannot know what the
   business means by `THRESHOLD` -- no system can -- but it can refuse to guess.
4. **The promotion step is the lesson.** A string column becomes a type the day
   the code needs to *reason* about it rather than only *store* it. Reasoning
   means exhaustiveness, and exhaustiveness needs a closed set with named
   members. The `kind` column stays in the database; the code gains
   `Discount.valueOf`-style parsing at the edge and the sealed hierarchy
   everywhere else, so exactly one line of code deals with strings and it can
   throw on everything it does not recognize.
5. **This is also the honest limit of patterns.** Nothing here is clever. The
   sealed hierarchy is four records and two switches; the whole repair is
   Chapter 16 applied to a column. The pattern earned its keep not by adding
   structure but by making one specific change -- a new kind -- loud instead of
   quiet.

:::

## The default that throws the exhaustiveness away

The scenario's `default` was load-bearing for the wrong team. Here is the same
trap inside code that already has the sealed hierarchy -- where the help is
available and declined:

```java run
import java.util.List;

/**
 * The same sealed hierarchy, priced through a switch that carries a `default`.
 * The compiler is satisfied and says nothing -- and the one kind the `default`
 * catches is priced at full, with no diagnostic anywhere to say so.
 */
public class Quiet {
    sealed interface Discount permits None, Percent, Threshold {}
    record None() implements Discount {}
    record Percent(int percent) implements Discount {}
    record Threshold(int minimum, int off) implements Discount {}

    /** Two kinds named, and a default "just in case". Threshold falls into it. */
    static int pricedQuietly(Discount d) {
        return switch (d) {
            case None n -> 5000;
            case Percent p -> 5000 - 5000 * p.percent() / 100;
            default -> 5000;
        };
    }

    static int pricedExhaustively(Discount d) {
        return switch (d) {
            case None n -> 5000;
            case Percent p -> 5000 - 5000 * p.percent() / 100;
            case Threshold th -> th.minimum() <= 5000 ? 5000 - th.off() : 5000;
        };
    }

    public static void main(String[] args) {
        List<Discount> kinds =
                List.of(new None(), new Percent(10), new Threshold(4000, 500));
        for (Discount d : kinds) {
            System.out.printf("%-24s quietly %5d   exhaustively %5d%n",
                    d.getClass().getSimpleName(), pricedQuietly(d), pricedExhaustively(d));
        }
    }
}
```

```text
None                     quietly  5000   exhaustively  5000
Percent                  quietly  4500   exhaustively  4500
Threshold                quietly  5000   exhaustively  4500
```

`pricedQuietly` is *finished* code -- every kind that existed when it was written
is handled, and the `default` looks like prudence. It is the opposite: the
`default` tells the compiler "I own every kind you do not know about", which is a
promise about code that has not been written yet. The day `Threshold` arrives,
the compiler has been instructed to stay silent about it, and it does -- the third
line is a discount priced at full by a switch whose author believed it complete.

The rule this implies is narrow: **a `default` in a switch over a sealed type is
a decision, not a habit.** Write it when "anything else" is a real case with real
behaviour -- parsing input, rejecting an unknown command. Do not write it as
insurance in a switch whose type is closed, because the insurance pays out in
silence. If you want the compile-time safety net and a defensive arm, they
coexist badly: throw in the default, and even that only helps when the bad value
arrives at run time -- the exhaustive version catches it at build time, which is
the earlier of the two by any measure that matters.

A `switch` *statement* over a sealed type has the same hole with a different
face: no `default`, but also no result value, so a forgotten case is not a
missing arm -- it is an arm that does nothing. The exhaustive check applies to
switch *expressions* and to pattern-matching statements that must be total; an
ordinary statement switch on a sealed type is checked too (it must be
exhaustive), but code that "handles" a case by not acting on it has written the
scenario's bug in the compiler's blind spot. When the hierarchy is sealed and the
consequence matters, prefer the expression form: its totality is enforced, not
assumed.

## Key takeaways

- A pattern earns its keep when there is a *change* it absorbs; name the change
  before you name the pattern.
- A strategy is one operation with the implementation injected. It is an open
  set (`Comparator`, `Runnable`) when implementations come from everywhere, and a
  closed set (a sealed `Discount`) when you can name them all.
- Sealing a strategy buys switch exhaustiveness: omit a case from a switch
  expression over a sealed type and it does not compile, with the file and line
  named.
- A string-keyed `switch` with a `default` prices a new kind and a typo
  identically: at whatever the default says. Nothing can check it.
- A decorator claims an interface it must then honour *on every path*.
  `FilterWriter`'s `write(String)` bypasses a `write(char[])` override, which is
  how a decorator sees 1 of 10 characters.
- A decorator that overrides `close()` without delegating breaks
  try-with-resources: the wrapped `BufferedWriter` never flushes, and the file is
  0 bytes.
- A builder pays for itself when a constructor has many optional parameters (2ⁿ
  overloads) or adjacent same-typed ones (`limit`/`offset` both compile either
  way round), and the compact constructor is what turns "the builder validates"
  into "the type validates".
- The template method is a skeleton plus hooks; `AbstractList` implements six
  `List` operations over the two hooks `get` and `size`, and `equals` and
  `hashCode` come out consistent with `ArrayList` for free.
- Overriding a generic method generates a bridge method (Chapter 49's machinery,
  here measured at one bridge for one override).
- Template method reuses through inheritance; strategy reuses through
  composition. Choose inheritance when the subclass is the same kind of thing
  with different storage, composition when the variation is a swappable
  behaviour.
- Visitor and sealed switch are the same computation with the operation stored in
  different places: a new operation is one class under visitor and one new switch
  under sealed; a new type is an edit to every visitor and one case per switch.
- The enum-singleton rule exists because serialization constructs a second
  instance of any serializable class: `readResolve` repairs a class, an enum
  cannot be broken that way, and the holder idiom's laziness is thread-safe by
  the once-per-loader initialization guarantee from Chapter 51.
- A `default` arm in a switch over a sealed type is a promise that you own every
  future kind. Write it deliberately; never as insurance.

## Practice

- [ ] Add a fifth kind to `Discount` -- `record Bulk(int every, int off)`, a
  fixed amount off for each complete `every` cents -- and let the compiler tell
  you every place that must change. Report which methods it named, then make the
  case that this is the sealed strategy paying for itself.
- [ ] Write a `Logged` decorator around any `List<String>` that prints each
  write (`add`, `remove`) while delegating every read. Extend `AbstractList` and
  explain why `equals` against a plain `ArrayList` with the same contents is
  `true` -- and which two methods you had to write to get that for free.
- [ ] Build a `ServerConfig` builder with three required fields (`host`, `port`,
  `appName`) and three optional ones (`backlog`, `tls`, `timeoutMs`). Make
  `build()` refuse to return a config with required fields missing, and make the
  failure name every missing field at once rather than one at a time.
- [ ] Take the holder idiom from this chapter and instrument it the way Chapter
  51 did: a static initializer that prints. Run two virtual threads against
  `getInstance` and report (a) how many times the initializer ran, (b) whether
  the two threads saw one object, and (c) what the guarantee is that makes (a)
  and (b) hold without any `synchronized` in your code.

## Solutions

:::solution Exercise 1

The compiler named both switches -- `apply` and `label` -- with
`the switch expression does not cover all possible input values`, one error per
switch, before any of my code was changed. That is the sealed set doing exactly
what it is for: the change I came to make (a new kind) is enumerated by the
compiler into the list of places that must hear about it, and the build cannot
go green until the answer is complete. Nothing else in the codebase needed to
change, because nothing else switches over `Discount` in this program -- in a
real codebase, the list would be longer, and it would be *the compiler's* list,
not a grep.

`Bulk`'s arithmetic is `cents - cents / every * off`: integer division computes
how many complete `every`-blocks the total contains, and each contributes `off`.
An order of 5000 with `every = 1000, off = 150` has five complete blocks and
pays 4250. The record is state, the switch is policy, and adding both was one
line of data and two lines of behaviour.

```java run
import java.util.List;

/**
 * Exercise 1. The fifth kind. Adding `Bulk` to the sealed hierarchy turned the
 * two switches into compile errors until they named it -- the compiler listed
 * the exact methods, and the fix is one arm each.
 */
public class BulkAdded {
    sealed interface Discount permits None, Percent, TwoForOne, Threshold, Bulk {}
    record None() implements Discount {}
    record Percent(int percent) implements Discount {}
    record TwoForOne() implements Discount {}
    record Threshold(int minimum, int off) implements Discount {}
    record Bulk(int every, int off) implements Discount {}

    static int apply(Discount d, int cents) {
        return switch (d) {
            case None n -> cents;
            case Percent p -> cents - cents * p.percent() / 100;
            case TwoForOne t -> cents - cents / 2;
            case Threshold th -> cents >= th.minimum() ? cents - th.off() : cents;
            case Bulk b -> cents - cents / b.every() * b.off();
        };
    }

    static String label(Discount d) {
        return switch (d) {
            case None n -> "none";
            case Percent p -> p.percent() + "% off";
            case TwoForOne t -> "two for one";
            case Threshold th -> th.off() + " off over " + th.minimum();
            case Bulk b -> b.off() + " off per " + b.every();
        };
    }

    public static void main(String[] args) {
        int cents = 5000;
        for (Discount d : List.of(new None(), new Percent(10), new TwoForOne(),
                new Threshold(4000, 500), new Bulk(1000, 150))) {
            System.out.printf("%-22s %5d -> %5d%n", label(d), cents, apply(d, cents));
        }
    }
}
```

```text
none                    5000 ->  5000
10% off                 5000 ->  4500
two for one             5000 ->  2500
500 off over 4000       5000 ->  4500
150 off per 1000        5000 ->  4250
```

:::

:::solution Exercise 2

`Logged` extends `AbstractList<String>`, which is the template method from the
middle of this chapter applied to the decorator problem: the two hooks are
`get` and `size`, and `equals`, `hashCode`, `iterator`, `indexOf`, `contains`
and `subList` arrive implemented element-wise in terms of them. `equals` in
particular is specified by `AbstractCollection`/`AbstractList` to compare
element-by-element regardless of class, so a decorator and a plain
`ArrayList` with the same contents are equal even though their classes differ.

The two writes are overridden to log and delegate; every read is inherited. That
is the decorator surface, deliberately small *and deliberately audited*: this
class is immutable-valued (no writes other than the two it logs), so the read
paths are safe to inherit, and the transcript exercises `get`, `remove`,
iteration order and `equals` across both.

```java run
import java.util.AbstractList;
import java.util.ArrayList;
import java.util.List;

/**
 * Exercise 2. A decorator around any List that logs the writes. It extends
 * AbstractList, so `equals`, `hashCode` and iteration arrive element-wise and
 * class-blind -- which is why the wrapped list and a plain copy of it stay
 * equal after the same writes.
 */
public class Logged extends AbstractList<String> {
    private final List<String> backing;
    private final String label;

    public Logged(List<String> backing, String label) {
        this.backing = backing;
        this.label = label;
    }

    @Override public String get(int index) { return backing.get(index); }
    @Override public int size() { return backing.size(); }

    @Override public void add(int index, String element) {
        System.out.println("  " + label + ".add(" + index + ", " + element + ")");
        backing.add(index, element);
    }

    @Override public String remove(int index) {
        System.out.println("  " + label + ".remove(" + index + ")");
        return backing.remove(index);
    }

    public static void main(String[] args) {
        Logged logged = new Logged(new ArrayList<>(), "logged");
        List<String> plain = new ArrayList<>();

        logged.add("a");
        logged.add("b");
        logged.add("c");
        plain.add("a");
        plain.add("b");
        plain.add("c");

        System.out.println("logged equals plain : " + logged.equals(plain));
        System.out.println("hashCodes match     : " + (logged.hashCode() == plain.hashCode()));
        System.out.println("get(1) through it   : " + logged.get(1));
        System.out.println("remove(2) through it:");
        logged.remove(2);
        plain.remove(2);
        System.out.println("after the same remove: equal = " + logged.equals(plain)
                + ", sizes " + logged.size() + " and " + plain.size());
    }
}
```

```text
  logged.add(0, a)
  logged.add(1, b)
  logged.add(2, c)
logged equals plain : true
hashCodes match     : true
get(1) through it   : b
remove(2) through it:
  logged.remove(2)
after the same remove: equal = true, sizes 2 and 2
```

:::

:::solution Exercise 3

The builder accumulates, and `build()` decides. The three optional fields have
defaults in the builder, so the only question at `build()` is whether the
required three were set -- and the failure collects *all* of them before
throwing, because "host was missing" followed by a second failed build that
reports `port` is how a developer wastes three round trips learning that all
three were needed.

The required fields are nullable references (`String host`, `Integer port`)
with `null` meaning "not set"; the optional ones are primitives with defaults.
That split is the builder's real type structure: the setters for required
fields accept values the builder cannot yet validate, and the *decision* is
deferred to the one method whose job is to refuse. `port` is `Integer` rather
than `int` for exactly this reason -- a primitive `int` could not distinguish
"not set" from "set to 0".

```java run
import java.util.ArrayList;
import java.util.List;

/**
 * Exercise 3. A builder that names what is missing instead of throwing a bare
 * rejection. Three required fields, three optional, and a `build()` that
 * refuses to hand out a half-configured object.
 */
public record ServerConfig(String host, int port, String appName,
                           int backlog, boolean tls, int timeoutMs) {

    static Builder builder() { return new Builder(); }

    static final class Builder {
        private String host;
        private Integer port;
        private String appName;
        private int backlog = 128;
        private boolean tls;
        private int timeoutMs = 30_000;

        Builder host(String v) { this.host = v; return this; }
        Builder port(int v) { this.port = v; return this; }
        Builder appName(String v) { this.appName = v; return this; }
        Builder backlog(int v) { this.backlog = v; return this; }
        Builder tls(boolean v) { this.tls = v; return this; }
        Builder timeoutMs(int v) { this.timeoutMs = v; return this; }

        ServerConfig build() {
            List<String> missing = new ArrayList<>();
            if (host == null) missing.add("host");
            if (port == null) missing.add("port");
            if (appName == null) missing.add("appName");
            if (!missing.isEmpty()) {
                throw new IllegalStateException(
                        "required fields not set: " + String.join(", ", missing));
            }
            return new ServerConfig(host, port, appName, backlog, tls, timeoutMs);
        }
    }

    public static void main(String[] args) {
        ServerConfig full = builder().host("localhost").port(8080)
                .appName("bulletin").build();
        System.out.println("built : " + full);
        try {
            builder().host("localhost").build();
        } catch (IllegalStateException e) {
            System.out.println("miss  : " + e.getMessage());
        }
    }
}
```

```text
built : ServerConfig[host=localhost, port=8080, appName=bulletin, backlog=128, tls=false, timeoutMs=30000]
miss  : required fields not set: port, appName
```

:::

:::solution Exercise 4

The initializer ran once, before either thread's `getInstance` returned. The
detector print appears exactly once in the transcript, positioned before the
first measurement, and the second call is silent -- Chapter 51's
loading-versus-initializing distinction, seen from the caller's side.

The two threads saw one object, and the guarantee that makes both facts hold
without any `synchronized` in the application code is the class-initialization
rule from the JVM specification: a class is initialized once per loader, the
initialization runs under a lock the JVM holds, and every thread that triggers
initialization either performs it or blocks until it is done. `Held.INSTANCE` is
a constant static field of `Held`, so the first read of it initializes `Held`,
whoever reads it first; the second reader finds it initialized. The `sleep(10)`
in `main` makes the race *likely* rather than guaranteed -- but the result does
not depend on who wins, which is the point: both orders produce one
initializer run and one object.

```java run
/**
 * Exercise 4. The holder idiom, watched with the detector from Chapter 51: a
 * static initializer that prints. The print appears before the first
 * `getInstance` returns and never again -- and two virtual threads that call
 * `getInstance` together get one object, because the JVM initializes the class
 * exactly once, under a lock, whoever asks first.
 */
public class Holder {
    private static class Held {
        static final Held INSTANCE = new Held();
        static {
            System.out.println("    Held: static initializer ran");
        }
    }

    static Held getInstance() { return Held.INSTANCE; }

    static Held seenByA;
    static Held seenByB;

    public static void main(String[] args) throws Exception {
        System.out.println("  main is running; nothing has initialized yet");

        Thread a = Thread.ofVirtual().unstarted(() -> seenByA = getInstance());
        Thread b = Thread.ofVirtual().unstarted(() -> seenByB = getInstance());
        a.start();
        Thread.sleep(10);
        b.start();
        a.join();
        b.join();

        System.out.println("  a and b saw one object  : " + (seenByA == seenByB));
        System.out.println("  and it is the singleton : "
                + (seenByA == getInstance()));
    }
}
```

```text
  main is running; nothing has initialized yet
    Held: static initializer ran
  a and b saw one object  : true
  and it is the singleton : true
```

:::
