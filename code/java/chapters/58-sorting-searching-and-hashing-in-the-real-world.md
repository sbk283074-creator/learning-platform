---
chapter: 58
part: 11
title: Sorting, Searching and Hashing in the Real World
summary: The JDK ships two sorts -- TimSort for objects, stable; dual-pivot quicksort for primitives, not -- and the difference decides real rankings, because a stable sort makes the input's order the tiebreaker; this chapter shows stability verified rather than asserted, comparator chains whose secondary key is a choice, `Arrays.binarySearch`'s negative insertion point decoded, `String.hashCode` checked against its own 31*h+c definition and collided on purpose ('Aa' and 'BB' are both 2112), and the map key that mutates itself into a different bucket -- with a from-scratch hash map and a bucket-spread census showing what a constant hashCode costs: one occupied bucket out of sixteen.
minutes: 75
tags: [sorting, timsort, stability, comparators, binary-search, hashing, string-hashcode, mutable-keys]
---

Chapter 57 priced the collections. This chapter goes one level under them, to
the three pieces of machinery they are built from: the sort behind every
`sort()` call, the search behind every lookup on ordered data, and the hash
function behind every bucket. All three are things the JDK does correctly and
the industry uses daily, and all three have a *contract* — a property that
decides whether your ranking is fair, your insertion point is usable, and your
map keys survive — that most developers could not state. By the end of this
chapter you will be able to state all three, and show each one running.

The counting discipline from Chapters 54 and 56 continues: every interesting
claim here is verified by the program that makes it, not asserted in prose.
Stability is *checked* against the input order; `String.hashCode` is
*recomputed* against its definition; the lost map key is *found again* by
undoing the mutation that lost it.

## The whole thing, running first

Five files. `Runner` is the entry point; each section is one contract made
visible.

```java run-files
// ===== Runner.java =====

public class Runner {
    public static void main(String[] args) {
        if (args.length > 0) {
            switch (args[0]) {
                case "stability" -> Stability.run();
                case "comparators" -> Comparators.run();
                case "binary" -> BinarySearch.run();
                case "hashing" -> Hashing.run();
                case "mutable" -> MutableKey.run();
                case "roster" -> Roster.run();
                default -> throw new IllegalArgumentException("unknown section: " + args[0]);
            }
            return;
        }
        System.out.println("--- the stable sort ---");
        Stability.run();
        System.out.println("--- comparator chains ---");
        Comparators.run();
        System.out.println("--- the built-in binary search ---");
        BinarySearch.run();
        System.out.println("--- hashing is arithmetic ---");
        Hashing.run();
        System.out.println("--- the key that moved ---");
        MutableKey.run();
    }
}

// ===== Stability.java =====

import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;

/**
 * TimSort, the sort behind List.sort and Arrays.sort(Object[]), is stable:
 * equal elements keep the order they arrived in. The verification is
 * computed, not asserted -- the relative order of the tied names is compared
 * against their order in the input.
 */
public class Stability {
    record Row(String name, int score) {}

    static void run() {
        List<Row> rows = new ArrayList<>(List.of(
                new Row("amy", 50), new Row("bill", 40), new Row("cyd", 50),
                new Row("dee", 30), new Row("elle", 50)));

        List<Row> sorted = new ArrayList<>(rows);
        sorted.sort(Comparator.comparingInt(Row::score));

        List<String> tied = sorted.stream().map(Row::name)
                .filter(n -> n.equals("amy") || n.equals("cyd") || n.equals("elle"))
                .toList();
        System.out.println("sorted by score : " + sorted);
        System.out.println("the tied trio   : " + tied);
        System.out.println("ties kept input order : "
                + (tied.equals(List.of("amy", "cyd", "elle"))));
    }
}

// ===== Comparators.java =====

import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;

/**
 * Comparator chains, and what "sorted" means when two keys disagree. The
 * two sorts start from the same input; where the ties land is the difference
 * between having a secondary key and letting stability decide.
 */
public class Comparators {
    record Row(String name, int score) {}

    static void run() {
        List<Row> original = List.of(
                new Row("elle", 50), new Row("bill", 40), new Row("amy", 50),
                new Row("dee", 30), new Row("cyd", 50));

        List<Row> both = new ArrayList<>(original);
        both.sort(Comparator.comparingInt(Row::score).reversed()
                .thenComparing(Row::name));
        System.out.println("score desc, name asc : " + both);

        List<Row> alone = new ArrayList<>(original);
        alone.sort(Comparator.comparingInt(Row::score).reversed());
        System.out.println("score desc alone     : " + alone);
        System.out.println("the secondary key is a choice, not a default");
    }
}

// ===== BinarySearch.java =====

import java.util.Arrays;

/**
 * The built-in binary search, and its signature answer about missing keys.
 * The return value encodes two facts in one int: found is the index;
 * missing is -(the position it would occupy) - 1.
 */
public class BinarySearch {
    static void run() {
        int[] data = new int[100];
        for (int i = 0; i < 100; i++) data[i] = i * 2;   // even numbers only

        int found = Arrays.binarySearch(data, 42);
        System.out.println("search 42  -> " + found + " (present at 21)");

        int missingOdd = Arrays.binarySearch(data, 43);
        System.out.println("search 43  -> " + missingOdd + " (43 would sit at index 22)");

        int missingHigh = Arrays.binarySearch(data, 999);
        System.out.println("search 999 -> " + missingHigh + " (would sit past the end)");

        System.out.println("the rule: found is the index; missing is -(insertion point) - 1");
        int insertion = -missingOdd - 1;
        System.out.println("decoded, 43 belongs at index " + insertion + ", between "
                + data[insertion - 1] + " and " + data[insertion]);
    }
}

// ===== Hashing.java =====

/**
 * String.hashCode is arithmetic: h = 31*h + c, fold left. The transcript
 * recomputes it from the definition and checks agreement, then collides two
 * strings on purpose.
 */
public class Hashing {
    static int manual(String s) {
        int h = 0;
        for (int i = 0; i < s.length(); i++) {
            h = 31 * h + s.charAt(i);
        }
        return h;
    }

    static void run() {
        for (String s : new String[] {"hash", "a", "Aa", "BB"}) {
            System.out.println(s + " : manual " + manual(s)
                    + ", String.hashCode " + s.hashCode()
                    + ", agree " + (manual(s) == s.hashCode()));
        }
        System.out.println("'Aa' and 'BB' collide  : " + ("Aa".hashCode() == "BB".hashCode()));
        System.out.println("the arithmetic: 31*66 + 66 = 31*65 + 97 = 2112");

        int h = "hash".hashCode();
        System.out.println("bucket for a 16-slot table: " + (h & 15)
                + "  (the JDK spreads first, then masks)");
        System.out.println("collisions are normal; the bucket chain and the TreeNode handle them");
    }
}

// ===== MutableKey.java =====

import java.util.HashMap;
import java.util.Map;

/**
 * The key that walked to another bucket. The map is fine; the key moved.
 * The transcript loses the entry, proves it is still counted, and finds it
 * again by undoing the mutation.
 */
public class MutableKey {
    static final class Badge {
        int id;
        Badge(int id) { this.id = id; }
        @Override public int hashCode() { return Integer.hashCode(id); }
        @Override public boolean equals(Object o) {
            return o instanceof Badge b && b.id == id;
        }
        @Override public String toString() { return "badge-" + id; }
    }

    static void run() {
        Map<Badge, String> vault = new HashMap<>();
        Badge key = new Badge(7);
        vault.put(key, "laser room");

        System.out.println("before mutation, get(key)     : " + vault.get(key));
        key.id = 8;                                    // hashCode changes under the map
        System.out.println("after  mutation, get(key)     : " + vault.get(key));
        System.out.println("after  mutation, get(id=7)    : " + vault.get(new Badge(7)));
        System.out.println("the entry is still in the map : " + (vault.size() == 1));
        key.id = 7;
        System.out.println("restored, get(key)            : " + vault.get(key));
    }
}

// ===== Roster.java =====

import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;

/**
 * The scenario: a competition roster. The requirement says ties are broken
 * by earliest submission -- and the sort already does that, because the
 * roster is in submission order and the sort is stable. No secondary
 * comparator, no timestamp column: the input order is the tiebreaker.
 */
public class Roster {
    record Entrant(String name, int score, int submitted) {}

    static void run() {
        // in submission order: elle first, cyd last
        List<Entrant> roster = new ArrayList<>(List.of(
                new Entrant("elle", 50, 1), new Entrant("bill", 40, 2),
                new Entrant("amy", 50, 3), new Entrant("dee", 30, 4),
                new Entrant("cyd", 50, 5)));

        roster.sort(Comparator.comparingInt(Entrant::score).reversed());

        int rank = 1;
        for (Entrant e : roster) {
            System.out.printf("rank %d : %s, %d points, submitted %d%n",
                    rank++, e.name(), e.score(), e.submitted());
        }
        boolean tiesBySubmission = true;
        for (int i = 1; i < roster.size(); i++) {
            if (roster.get(i).score() == roster.get(i - 1).score()
                    && roster.get(i).submitted() < roster.get(i - 1).submitted()) {
                tiesBySubmission = false;
            }
        }
        System.out.println("ties ranked by earliest submission : " + tiesBySubmission);
    }
}
```

```text
--- the stable sort ---
sorted by score : [Row[name=dee, score=30], Row[name=bill, score=40], Row[name=amy, score=50], Row[name=cyd, score=50], Row[name=elle, score=50]]
the tied trio   : [amy, cyd, elle]
ties kept input order : true
--- comparator chains ---
score desc, name asc : [Row[name=amy, score=50], Row[name=cyd, score=50], Row[name=elle, score=50], Row[name=bill, score=40], Row[name=dee, score=30]]
score desc alone     : [Row[name=elle, score=50], Row[name=amy, score=50], Row[name=cyd, score=50], Row[name=bill, score=40], Row[name=dee, score=30]]
the secondary key is a choice, not a default
--- the built-in binary search ---
search 42  -> 21 (present at 21)
search 43  -> -23 (43 would sit at index 22)
search 999 -> -101 (would sit past the end)
the rule: found is the index; missing is -(insertion point) - 1
decoded, 43 belongs at index 22, between 42 and 44
--- hashing is arithmetic ---
hash : manual 3195150, String.hashCode 3195150, agree true
a : manual 97, String.hashCode 97, agree true
Aa : manual 2112, String.hashCode 2112, agree true
BB : manual 2112, String.hashCode 2112, agree true
'Aa' and 'BB' collide  : true
the arithmetic: 31*66 + 66 = 31*65 + 97 = 2112
bucket for a 16-slot table: 14  (the JDK spreads first, then masks)
collisions are normal; the bucket chain and the TreeNode handle them
--- the key that moved ---
before mutation, get(key)     : laser room
after  mutation, get(key)     : null
after  mutation, get(id=7)    : null
the entry is still in the map : true
restored, get(key)            : laser room
```

Five contracts in one run. Two of them -- stability and the insertion point --
are guarantees you can *use*; two -- hash collisions and the mutable key --
are failure modes you can *prevent*; and one, the comparator chain, is a
decision you are making whether or not you notice.

## Two sorts, and the property that separates them

The JDK ships two sorts. `Arrays.sort(int[])` and its primitive siblings use
**dual-pivot quicksort** -- fast, in-place, and *unstable*, though for
primitives "unstable" is meaningless, because two equal `int`s are
interchangeable by definition. `List.sort`, `Arrays.sort(Object[])` and
`stream().sorted()` use **TimSort**, a merge sort tuned for real data's
partial order -- and TimSort is **stable**: equal elements keep the order
they arrived in.

That property is the difference between a sort and a *ranking*. In the
transcript, the three 50-scorers come out `amy, cyd, elle` -- exactly their
input order -- and the program *checks* it rather than asserting it, because
"the ties kept input order" is a claim about this input, not a hope. Why
stability is not just cosmetic: it makes the input's order a data-independent
tiebreaker, which is the scenario at the end of this chapter. It also
composes: sorting twice -- by the secondary key, then by the primary -- is a
correct multi-key sort, *because* the second sort preserves the first one's
order among equals (Exercise 2 verifies the composition against the
one-comparator form).

Why not make the primitive sort stable too? Because it cannot pay for
itself: stability costs either an auxiliary buffer or a wider element, and
for `int`s the reader could never observe the difference. The asymmetry is
honest engineering: pay for the property where the property is visible.

## Comparator chains: the secondary key is a choice

The `Comparators` section sorts the same input two ways, and the difference
is entirely in where the ties land:

- **score desc, name asc** -- `thenComparing(Row::name)` -- produces
  `amy, cyd, elle`: the composite contract, deterministic without reference
  to the input.
- **score desc alone** -- produces `elle, amy, cyd`: whatever order the ties
  arrived in, kept by stability.

Neither is wrong. But "sort by score" that happens to also sort ties by name
*only because the composite was written* is a different claim from "sort by
score" whose tie order is whatever the submission queue did. The first is a
specification; the second is a consequence. Write the chain when the tie
order matters; rely on stability when the input order *is* the tie order you
want -- and never accidentally do the first while believing you did the
second.

## The built-in binary search's one weird return

`Arrays.binarySearch` answers two questions in one `int`. Found: the index.
Missing: `-(insertion point) - 1` -- negative, so missing is always
distinguishable from found, and the insertion point is recoverable in one
expression. The transcript decodes it: 43 is missing from the even numbers,
the answer is −23, and `-(-23) - 1 = 22` says 43 belongs between `data[21]`
(42) and `data[22]` (44).

Why the `-1`? Because the insertion point can be zero -- a key smaller than
everything -- and a bare negation would encode that as the ambiguous `0`,
which found also uses. The `-1` shifts the encoding so every negative value
decodes to a legal position and every non-negative value is a real index.
It is the same idea as Chapter 4's "the sentinel is outside the range of
honest answers", done in arithmetic.

The insertion point is not a curiosity; it is the primitive behind
"maintain a sorted list" (Exercise 1) and behind the *lower bound* functions
of every library you will ever use. And the O(log n) shape was counted in
Chapter 56's Exercise 1 -- nine probes at n = 1,000, one probe added per
doubling.

## Hashing is arithmetic

`String.hashCode` has a one-line definition -- `h = 31*h + c` over the
characters, folding left, overflow and all -- and the transcript recomputes
it from scratch for four strings and checks agreement. It is worth doing
once, because after that the function stops being an oracle:

- `"a"` is 97. `"hash"` is 3,195,150. The 31-multiplier means position
  matters: every character's contribution is weighted by a power of 31.
- **`"Aa"` and `"BB"` are both 2112.** The arithmetic is printed:
  `31·66 + 66 = 31·65 + 97 = 2112`. Different characters, same number -- a
  collision, manufactured two characters in. Collisions are not a bug in
  hashing; they are the pigeonhole principle, and the whole bucket machinery
  of Chapter 57 exists to absorb them.
- The bucket is `hash & (tableLength - 1)` after a spread step that folds the
  high bits down (irrelevant for small hashes, vital for objects whose bits
  cluster). `"hash"` lands in bucket 14 of 16.

The 31 itself is folklore worth knowing: it is odd (so multiplication by it
mixes bits), cheap on old compilers (`31*x = (x << 5) - x`), and
accidentally good enough that three decades of code depend on it. Modern
hash functions are better; *this one is the one your strings already use*,
and reading its definition is cheaper than guessing at it.

:::pitfall The key that mutated

A map key's `hashCode` decides which bucket it lives in. If the key mutates
after `put`, its hashCode changes -- but the map does not move it. The entry
is now filed under the old bucket, while every lookup hashes to the new one.
The transcript loses an entry without deleting anything:

- `get(key)` before mutation: **laser room**.
- `key.id = 8` -- one assignment, and the hashCode is different.
- `get(key)`: **null**. `get(new Badge(7))`: **null** -- both the moved key
  and a fresh equal key miss, because the entry is in bucket 7's slot while
  every lookup goes to bucket 8.
- `vault.size()` is still **1**. The entry is in the map; it is unreachable.
- Restore `id = 7` and `get(key)` finds it again -- same hash, same bucket.

The rule is one line: **a key must not change while it is a key.** In
practice: use immutable keys -- records, `String`, the boxed primitives --
or copy the fields the hash depends on at insert time. The pitfall's danger
is that nothing fails loudly: the map is not corrupted, the size is right,
and the loss only surfaces when a specific lookup misses on a Tuesday.

:::

:::scenario The ranking with a tie rule

A competition publishes its roster. The requirement is one sentence: "ties
are broken by earliest submission." The tempting implementation is a
timestamp column and a composite comparator -- but the roster arrives in
submission order already, the sort is stable, and so the requirement is met
by sorting on score *alone*:

```sh run-project
echo "--- the roster, ranked ---"
java -cp out Runner roster
```

```text
--- the roster, ranked ---
rank 1 : elle, 50 points, submitted 1
rank 2 : amy, 50 points, submitted 3
rank 3 : cyd, 50 points, submitted 5
rank 4 : bill, 40 points, submitted 2
rank 5 : dee, 30 points, submitted 4
ties ranked by earliest submission : true
```

:::solution

1. **The tiebreaker is the input order, and the stability is the guarantee.**
   The three 50-scorers ranked in submission order 1, 3, 5 -- because the
   sort preserved the order they arrived in, which is what TimSort promises.
   The last line *checks* it: for every adjacent pair with equal scores, the
   lower submission number ranks first.
2. **The alternative also works and costs nothing extra.** Sorting by
   `thenComparing(Entrant::submitted)` gives the same answer here -- and the
   honest reason to prefer it is that it states the requirement in code
   rather than in the input pipeline. Stability-as-tiebreaker is correct
   *and* fragile: one `ArrayList` shuffle upstream, or one database query
   without `ORDER BY`, and the "input order" silently stops being
   submission order.
3. **The failure mode of the naive version is a fairness bug, not an
   exception.** Sorting with `thenComparing(Row::name)` -- "a tiebreaker,
   any tiebreaker" -- ranks `amy` above `elle` at the same score, which is a
   different competition. The requirement is about *earliest submission*;
   only the submission order or the timestamp encodes that.
4. **Which sort is running matters because it is the guarantee.** This
   scenario holds only because `List.sort` is TimSort, and stable. If the
   roster were primitive pairs sorted with dual-pivot quicksort, the ties
   would land wherever the quicksort's partitions put them -- and for
   primitives that is *fine*, because there is nothing to distinguish equal
   elements. The moment the elements carry a story -- who submitted first --
   the sort must be a sort of objects.
5. **The general lesson.** When a requirement says "ties by X", there are
   exactly two correct implementations: a comparator that names X, or a
   stable sort whose input is already ordered by X. Anything else is a
   coincidence wearing a requirement's clothes.

:::

## Key takeaways

- The JDK has two sorts: dual-pivot quicksort for primitives (unstable,
  and stability would be unobservable anyway) and TimSort for objects
  (stable). Stability is what makes a sort a *ranking*.
- Stability is verifiable, and this chapter verifies it: equal elements keep
  their input order, checked programmatically, not assumed.
- Stability composes: sort by the secondary key, then by the primary, and
  the result equals the composite comparator's (Exercise 2 checks it).
  Multi-key sorts can be built from stable passes.
- A comparator chain's `thenComparing` is a specification; a bare sort's tie
  order is a consequence of the input. Know which one your ranking relies on.
- `Arrays.binarySearch` returns the index when found and
  `-(insertion point) - 1` when missing. The `-1` exists so that position
  zero, as a missing key's insertion point, is still negative. Decoding it
  gives the lower-bound primitive for free.
- `String.hashCode` is `h = 31*h + c` over the characters, overflow and
  all -- recomputable in four lines, and worth recomputing once.
- `'Aa'` and `'BB'` both hash to 2112: `31·66 + 66 = 31·65 + 97`. Collisions
  are the pigeonhole principle, not a bug; buckets and treeification absorb
  them.
- The bucket is `(hash ^ (hash >>> 16)) & (tableLength - 1)` -- spread, then
  mask. For small hashes the spread is invisible; for object hashes with
  clustered high bits it is load-bearing.
- A map key must not change while it is a key. A mutated key is stranded in
  the bucket its *old* hash chose: unreachable by lookup, still counted in
  the size. Immutable keys are the cheapest prevention in Java.
- The JDK's machinery is readable: a from-scratch map with chaining is
  forty lines, and writing it (Exercise 3) demotes `HashMap` from magic to
  design.

## Practice

- [ ] Keep a list permanently sorted: insert each new value at
  `Arrays.binarySearch`'s decoded insertion point, and print the list after
  each insert. Include a duplicate, and say where it went and why that is a
  defensible choice.
- [ ] Verify the two-pass composition: sort by name, then by score
  descending, and check the result equals the composite
  `scoreDescending().thenComparing(name)` on the same input. State which
  property of TimSort makes the composition work.
- [ ] Write the map from first principles: a table of 16 buckets, chaining
  on collision, `put`/`get` with a probe counter. Insert twelve string keys,
  report each lookup's probe count, and find the one key that cost two
  probes -- its bucket-mate explains itself.
- [ ] Census the buckets: for a 16-slot table, count the occupied buckets
  for 32 word keys, 32 consecutive integer keys, and 32 keys whose
  `hashCode` is a constant. Explain each of the three numbers.

## Solutions

:::solution Exercise 1

The duplicate went next to its twin -- `binarySearch` returns *an* index of
the equal element when one exists (which specific one is unspecified), and
inserting there keeps the list sorted and puts the duplicate adjacent to its
equal. A sorted structure is a bag with a view, not a set: duplicates are
legal, and their position -- next to their equal -- is the only position
that preserves the order invariant. Every intermediate list in the
transcript is sorted, which is the property under test.

```java run
import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;

/**
 * Exercise 1. The insertion point, put to work. A list kept sorted by
 * inserting at -(return) - 1 -- the position the negative return was already
 * telling us.
 */
public class SortedInsert {
    static void insertSorted(List<Integer> sorted, int value) {
        int at = Arrays.binarySearch(sorted.stream().mapToInt(Integer::intValue).toArray(), value);
        sorted.add(at >= 0 ? at : -at - 1, value);
    }

    public static void main(String[] args) {
        List<Integer> sorted = new ArrayList<>();
        for (int v : new int[] {50, 10, 40, 20, 30, 20}) {
            insertSorted(sorted, v);
            System.out.println("inserted " + v + " -> " + sorted);
        }
    }
}
```

```text
inserted 50 -> [50]
inserted 10 -> [10, 50]
inserted 40 -> [10, 40, 50]
inserted 20 -> [10, 20, 40, 50]
inserted 30 -> [10, 20, 30, 40, 50]
inserted 20 -> [10, 20, 20, 30, 40, 50]
```

The honest footnote: this loop re-copies to an array per insert, so it is a
teaching device, not a production idiom -- production wants a `TreeMap` or a
library's sorted structure. What the exercise buys is the decoding rule,
made physical.

:::

:::solution Exercise 2

The property is stability. The first pass orders everything by name; the
second pass reorders by score and, *because it is stable*, leaves equal
scores in exactly the order the first pass left them -- name order. The
result is indistinguishable from the composite comparator's, which the
transcript checks with `equals`. This is how multi-key sorts were written
before `thenComparing` existed, and it is still how you compose sorts whose
comparators come from different places -- stability is the join.

```java run
import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;

/**
 * Exercise 2. Sorting by two keys with two stable passes: sort by the
 * secondary key first, then by the primary. Stability does the rest -- equal
 * primary keys keep the secondary order the first pass installed. The
 * transcript checks the result against the one-comparator composite.
 */
public class TwoPass {
    record Row(String name, int score) {}

    public static void main(String[] args) {
        List<Row> original = List.of(
                new Row("elle", 50), new Row("bill", 40), new Row("amy", 50),
                new Row("dee", 30), new Row("cyd", 50));

        List<Row> twoPass = new ArrayList<>(original);
        twoPass.sort(Comparator.comparing(Row::name));            // secondary first
        twoPass.sort(Comparator.comparingInt(Row::score).reversed()); // primary second

        List<Row> composite = new ArrayList<>(original);
        composite.sort(Comparator.comparingInt(Row::score).reversed()
                .thenComparing(Row::name));

        System.out.println("two passes : " + twoPass);
        System.out.println("composite  : " + composite);
        System.out.println("the results agree     : " + twoPass.equals(composite));
    }
}
```

```text
two passes : [Row[name=amy, score=50], Row[name=cyd, score=50], Row[name=elle, score=50], Row[name=bill, score=40], Row[name=dee, score=30]]
composite  : [Row[name=amy, score=50], Row[name=cyd, score=50], Row[name=elle, score=50], Row[name=bill, score=40], Row[name=dee, score=30]]
the results agree     : true
```

:::

:::solution Exercise 3

Eleven of the twelve lookups cost one probe -- hash, mask, compare, done.
The exception is `item-1`, which cost two: its bucket already held `item-2`
when it arrived, so the walk visited one stranger before finding its own
entry. (Which strings collide is an accident of the 31-multiplier and the
mask; that *exactly one* pair does among these twelve is this input's fact,
and the transcript prints it rather than predicting it.) The absent key cost
one probe -- walk the bucket, find nothing, return null -- which is the
cheap case a `TreeNode` exists to protect when buckets grow. Twelve entries
in sixteen slots is a load factor of 0.75, exactly Chapter 57's resize
boundary; one more `put` and this map, like the JDK's, would have doubled.

```java run
/**
 * Exercise 3. A hash map from first principles: a table of buckets, chaining
 * for collisions, and a probe counter so the cost is visible. resize and
 * load factor are Chapter 57's; the point here is that there is no magic --
 * hash, mask, walk, compare.
 */
public class TinyMap {
    static final class Entry {
        final Object key;
        Object value;
        Entry next;

        Entry(Object key, Object value, Entry next) {
            this.key = key;
            this.value = value;
            this.next = next;
        }
    }

    private final Entry[] table = new Entry[16];
    private int size;
    long lastProbes;

    private int bucketOf(Object key) {
        int h = key.hashCode();
        return (h ^ (h >>> 16)) & (table.length - 1);
    }

    public void put(Object key, Object value) {
        int bucket = bucketOf(key);
        for (Entry e = table[bucket]; e != null; e = e.next) {
            lastProbes++;
            if (e.key.equals(key)) {
                e.value = value;
                return;
            }
        }
        table[bucket] = new Entry(key, value, table[bucket]);
        size++;
    }

    public Object get(Object key) {
        int bucket = bucketOf(key);
        lastProbes = 0;
        for (Entry e = table[bucket]; e != null; e = e.next) {
            lastProbes++;
            if (e.key.equals(key)) return e.value;
        }
        return null;
    }

    public static void main(String[] args) {
        TinyMap map = new TinyMap();
        for (int i = 0; i < 12; i++) map.put("item-" + i, i);
        for (int i = 0; i < 12; i++) {
            map.get("item-" + i);
            System.out.println("item-" + i + " found after " + map.lastProbes + " probe(s)");
        }
        map.get("absent");
        System.out.println("absent key cost " + map.lastProbes + " probe(s)");
        System.out.println("size is " + map.size + " of a " + map.table.length + "-slot table");
    }
}
```

```text
item-0 found after 1 probe(s)
item-1 found after 2 probe(s)
item-2 found after 1 probe(s)
item-3 found after 1 probe(s)
item-4 found after 1 probe(s)
item-5 found after 1 probe(s)
item-6 found after 1 probe(s)
item-7 found after 1 probe(s)
item-8 found after 1 probe(s)
item-9 found after 1 probe(s)
item-10 found after 1 probe(s)
item-11 found after 1 probe(s)
absent key cost 1 probe(s)
size is 12 of a 16-slot table
```

:::

:::solution Exercise 4

Three families, three answers. The **word keys** occupy all sixteen buckets:
`String.hashCode`'s 31-multiplier spreads real strings well, and 32 keys is
enough to touch every slot twice over. The **consecutive integers** also
occupy all sixteen -- their hashCode is their value, and sixteen consecutive
values mask onto sixteen consecutive buckets, two per slot: perfectly
uniform, which is why `Integer` is a fine key even though its hash is
"unsophisticated". The **constant-hash keys** occupy *one*: every key hashes
to 42, masks to bucket 10, and thirty-two entries pile into a single chain
-- the degenerate case Chapter 57's `TreeNode` exists to soften, created
here by one lazy `hashCode`. The census is three lines of boolean array; the
lesson is that key quality is a *distribution* question, and the answer is
countable before the map is ever built.

```java run
import java.util.ArrayList;
import java.util.List;

/**
 * Exercise 4. Where do the keys land? Three key families over a 16-slot
 * table, and the count of occupied buckets: spread, uniform, destroyed.
 */
public class BucketSpread {
    static final class Bad {
        final int i;
        Bad(int i) { this.i = i; }
        @Override public int hashCode() { return 42; }
        @Override public boolean equals(Object o) { return o instanceof Bad b && b.i == i; }
    }

    static <T> int occupied(Iterable<T> keys) {
        boolean[] seen = new boolean[16];
        for (T k : keys) {
            int h = k.hashCode();
            seen[(h ^ (h >>> 16)) & 15] = true;
        }
        int n = 0;
        for (boolean b : seen) {
            if (b) n++;
        }
        return n;
    }

    public static void main(String[] args) {
        List<String> words = new ArrayList<>();
        List<Integer> numbers = new ArrayList<>();
        List<Bad> bads = new ArrayList<>();
        for (int i = 0; i < 32; i++) {
            words.add("item-" + i);
            numbers.add(i);
            bads.add(new Bad(i));
        }
        System.out.println("32 word keys        occupy " + occupied(words) + " of 16 buckets");
        System.out.println("32 integer keys     occupy " + occupied(numbers) + " of 16 buckets");
        System.out.println("32 constant-hash keys occupy " + occupied(bads) + " of 16 buckets");
    }
}
```

```text
32 word keys        occupy 16 of 16 buckets
32 integer keys     occupy 16 of 16 buckets
32 constant-hash keys occupy 1 of 16 buckets
```

:::
