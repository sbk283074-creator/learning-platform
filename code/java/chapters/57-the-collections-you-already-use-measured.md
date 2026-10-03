---
chapter: 57
part: 11
title: The Collections You Already Use, Measured
summary: The JDK's collections are measured objects with contracts, and this chapter opens them up -- iteration order that is a contract for some structures and an accident for others, HashMap's hidden table watched resizing from 16 to 128 through reflection, a bucket that treeifies into a TreeNode when every key collides, the split-brain collection where `equals` without `hashCode` finds a key in a List and loses it in a Set, and the three mutability contracts (`ArrayList`, `Arrays.asList`, `List.of`) that differ by exactly which operation explodes -- with the cost story priced in the object model: a LinkedList node is seven times an ArrayList slot before either points at a String.
minutes: 75
tags: [collections, hashmap, treemap, linkedhashmap, arraydeque, iteration-order, equals-hashcode, immutability, lru]
---

Chapter 56 priced the algorithms. This chapter prices the data structures you
call by name every day -- `ArrayList`, `HashMap`, `TreeSet` -- and the first
thing pricing them reveals is that most of their behaviour is *contract*, not
implementation detail: what iterates in what order, what refuses to grow, what
happens when every key collides. These are things you can read in the Javadoc,
and things you should be able to *show* -- which is what this chapter does,
opening the JDK's own structures with reflection where the interesting part is
one you cannot see from the outside.

The methodological rule carries over unchanged: print what the specification
guarantees. Iteration order, resize points and treeification thresholds are
deterministic for a given JDK; this chapter states them as what they are --
observed facts about one JDK, with the specification's promise named alongside.

## The whole thing, running first

Three files in the default run; the reflection-based sections follow in their
own blocks, because they need a command-line flag the JDK rightly requires.

```java run-files
// ===== Runner.java =====

public class Runner {
    public static void main(String[] args) {
        if (args.length > 0) {
            switch (args[0]) {
                case "orders" -> Orders.run();
                case "contract" -> Contract.run();
                case "lru" -> Lru.run();
                default -> throw new IllegalArgumentException("unknown section: " + args[0]);
            }
            return;
        }
        System.out.println("--- four structures, four iteration contracts ---");
        Orders.run();
        System.out.println("--- equals without hashCode ---");
        Contract.run();
    }
}

// ===== Orders.java =====

import java.util.*;

/**
 * Four structures, the same five keys, four iteration contracts. HashSet's
 * order is not random -- it is the hash table's order, stable for these keys
 * on this JDK -- but the specification promises nothing about it, which is a
 * different thing from promising nothing at all.
 */
public class Orders {
    static void run() {
        List<String> keys = List.of("delta", "alpha", "echo", "charlie", "bravo");

        Set<String> hash = new HashSet<>(keys);
        Set<String> linked = new LinkedHashSet<>(keys);
        Set<String> tree = new TreeSet<>(keys);

        System.out.println("inserted           : " + keys);
        System.out.println("HashSet iterates   : " + hash);
        System.out.println("LinkedHashSet      : " + linked);
        System.out.println("TreeSet iterates   : " + tree);

        Map<String, Integer> hm = new HashMap<>();
        Map<String, Integer> lhm = new LinkedHashMap<>();
        for (String k : keys) {
            hm.put(k, k.length());
            lhm.put(k, k.length());
        }
        System.out.println("HashMap iterates   : " + hm.keySet());
        System.out.println("LinkedHashMap      : " + lhm.keySet());
        System.out.println("same five entries, four orders, three contracts");
    }
}

// ===== Contract.java =====

import java.util.*;

/**
 * equals without hashCode is a List key and not a Set key. The two Key
 * instances are equal by `equals`, so an ArrayList finds the second and a
 * HashSet does not: the set never compares them, because their identity
 * hashCodes put them in different buckets. GoodKey adds the hashCode the
 * contract owes, and both structures agree.
 */
public class Contract {
    @SuppressWarnings("overrides")   // the warning IS the lesson; see the warn block in this chapter
    static final class Key {
        final int id;
        Key(int id) { this.id = id; }
        @Override public boolean equals(Object o) {
            return o instanceof Key k && k.id == id;
        }
        @Override public String toString() { return "Key" + id; }
    }

    static final class GoodKey {
        final int id;
        GoodKey(int id) { this.id = id; }
        @Override public boolean equals(Object o) {
            return o instanceof GoodKey k && k.id == id;
        }
        @Override public int hashCode() { return Integer.hashCode(id); }
        @Override public String toString() { return "GoodKey" + id; }
    }

    static void run() {
        List<Key> list = new ArrayList<>(List.of(new Key(1)));
        Set<Key> set = new HashSet<>();
        set.add(new Key(1));

        System.out.println("list.contains(equal key) : " + list.contains(new Key(1)));
        System.out.println("set.contains(equal key)  : " + set.contains(new Key(1)));

        List<GoodKey> glist = new ArrayList<>(List.of(new GoodKey(1)));
        Set<GoodKey> gset = new HashSet<>();
        gset.add(new GoodKey(1));
        System.out.println("with hashCode, both      : "
                + glist.contains(new GoodKey(1)) + " and " + gset.contains(new GoodKey(1)));
    }
}

// ===== Lru.java =====

import java.util.LinkedHashMap;
import java.util.Map;

/**
 * An LRU cache in nine lines: a LinkedHashMap in access order, with
 * removeEldestEntry as the eviction policy. The prints happen inside the
 * policy, so the transcript shows exactly which key each eviction removed.
 */
public class Lru {
    static void run() {
        LinkedHashMap<String, Integer> cache = new LinkedHashMap<>(16, 0.75f, true) {
            @Override protected boolean removeEldestEntry(Map.Entry<String, Integer> eldest) {
                boolean evict = size() > 3;
                if (evict) System.out.println("  evicted : " + eldest.getKey());
                return evict;
            }
        };

        cache.put("a", 1);
        cache.put("b", 2);
        cache.put("c", 3);
        cache.get("a");               // a is refreshed; b is now the eldest
        cache.put("d", 4);            // evicts b
        cache.put("e", 5);            // evicts c
        System.out.println("resident : " + cache.keySet());
    }
}
```

```text
--- four structures, four iteration contracts ---
inserted           : [delta, alpha, echo, charlie, bravo]
HashSet iterates   : [bravo, alpha, delta, echo, charlie]
LinkedHashSet      : [delta, alpha, echo, charlie, bravo]
TreeSet iterates   : [alpha, bravo, charlie, delta, echo]
HashMap iterates   : [bravo, alpha, delta, echo, charlie]
LinkedHashMap      : [delta, alpha, echo, charlie, bravo]
same five entries, four orders, three contracts
--- equals without hashCode ---
list.contains(equal key) : true
set.contains(equal key)  : false
with hashCode, both      : true and true
```

Same five keys everywhere; four different answers to "in what order will I
meet them?", and one broken lookup. Every line of that transcript is a
contract decision somebody made -- or declined to make -- and the sections
below take them in order.

## Four iteration contracts

The three contracts behind the four orders:

- **Unspecified** -- `HashSet` and `HashMap`. The Javadoc promises *nothing*
  about order, and that is different from promising randomness: the order you
  see is the hash table's, deterministic for these keys on this JDK (`bravo,
  alpha, delta, echo, charlie` here, and the same tomorrow), but a JDK
  upgrade, a different capacity, or a different key set changes it without
  breaking any specification. Chapter 51 made this point about
  `getDeclaredMethods`: *unspecified* is worse than random, because code that
  leans on today's order passes every test and fails after a recompile.
- **Insertion** -- `LinkedHashSet` and `LinkedHashMap`. The structure is a
  hash table *plus* a linked list threaded through the entries, so iteration
  walks the list: the order things arrived. With the `accessOrder` flag set,
  it walks the order things were *last touched* instead -- which is the LRU
  cache at the end of this chapter.
- **Sorted** -- `TreeSet` and `TreeMap`. A red-black tree under the
  `Comparable`/`Comparator` contract; iteration is in comparison order,
  O(log n) per operation, and the price of the order is paid on every
  mutation.

The practical rule is not "don't rely on HashSet order" -- it is *know which
promise you are standing on when you do*. A debug print's order does not
matter; a cache eviction policy does, and the eviction policy in this chapter
is built on the one structure whose order contract is exactly "least recently
used first".

## The table you cannot see

`HashMap`'s real structure is an array of buckets -- the `table` field -- and
the array's length is the thing that decides everything: which bucket a key
lands in (`(n - 1) & hash`), how many keys share a bucket, and when the
resize happens. It is private, and Chapter 51's module system guards it, so
the transcript needs the flag that opens it:

```sh run
echo "--- HashMap's table, opened with reflection ---"
cat > Probe.java <<'EOF'
import java.lang.reflect.Field;
import java.util.HashMap;

public class Probe {
    static int tableLength(HashMap<Integer, String> m) throws Exception {
        Field f = HashMap.class.getDeclaredField("table");
        f.setAccessible(true);
        Object[] t = (Object[]) f.get(m);
        return t == null ? 0 : t.length;
    }

    public static void main(String[] args) throws Exception {
        HashMap<Integer, String> m = new HashMap<>();
        int[] checkpoints = {12, 13, 24, 25, 48, 49};
        int cp = 0;
        for (int i = 0; i < 49; i++) {
            m.put(i, "v");
            if (cp < checkpoints.length && m.size() == checkpoints[cp]) {
                System.out.println("size " + m.size() + " -> table length " + tableLength(m));
                cp++;
            }
        }
    }
}
EOF
javac -Xlint:all -Werror --release 21 -d out Probe.java
java --add-opens java.base/java.util=ALL-UNNAMED -cp out Probe
```

```text
--- HashMap's table, opened with reflection ---
size 12 -> table length 16
size 13 -> table length 32
size 24 -> table length 32
size 25 -> table length 64
size 48 -> table length 64
size 49 -> table length 128
```

The pattern is the load factor made visible: capacity 16 holds up to
`16 × 0.75 = 12` entries comfortably, and the **thirteenth** insert resizes to
32; 32 holds 24, and the twenty-fifth resizes to 64; 64 holds 48, and the
forty-ninth resizes to 128. A default `new HashMap<>()` starts at 16 -- which
is also why the constructor that takes an expected size is worth calling: for
a known 1,000 entries, `new HashMap<>(2_000)` builds one table and never
resizes, while the default would resize seven times on the way up, copying
everything each time -- Chapter 56's amortised story, played again by a
structure that grows by doubling rather than 1.5×.

## When O(1) degrades

The "expected O(1)" in HashMap's Javadoc has a footnote the treeified bucket
makes concrete. Every key whose `hashCode` is the same lands in one bucket,
and a bucket that is a linked list degrades to O(k) -- k keys deep. The
defence is in the JDK itself: past eight entries in a bucket, the list becomes
a **red-black tree**, and lookups degrade only to O(log k):

```sh run
echo "--- twelve keys that all hash to 42 ---"
cat > Tree.java <<'EOF'
import java.lang.reflect.Field;
import java.util.HashMap;

public class Tree {
    static final class Bad {
        final int i;
        Bad(int i) { this.i = i; }
        @Override public int hashCode() { return 42; }
        @Override public boolean equals(Object o) { return o instanceof Bad b && b.i == i; }
    }

    public static void main(String[] args) throws Exception {
        HashMap<Bad, String> m = new HashMap<>();
        for (int i = 0; i < 12; i++) m.put(new Bad(i), "v" + i);
        Field t = HashMap.class.getDeclaredField("table");
        t.setAccessible(true);
        Object[] tab = (Object[]) t.get(m);
        Object bucket = null;
        for (Object slot : tab) if (slot != null) bucket = slot;
        System.out.println("12 keys, one hashCode -> bucket node type : "
                + bucket.getClass().getSimpleName());
        System.out.println("lookups still correct  : " + "v7".equals(m.get(new Bad(7))));
    }
}
EOF
javac -Xlint:all -Werror --release 21 -d out Tree.java
java --add-opens java.base/java.util=ALL-UNNAMED -cp out Tree
```

```text
--- twelve keys that all hash to 42 ---
12 keys, one hashCode -> bucket node type : TreeNode
lookups still correct  : true
```

Twelve keys, one `hashCode`, and the bucket is a `TreeNode` -- the map kept
working by degrading *gracefully*. This is why hash spreading matters as a
design question: `String.hashCode` multiplies by 31 and folds every character
in, so real strings scatter; a key class that returns a constant -- or
forgets `hashCode` entirely, which for most classes is the same thing --
concentrates its own worst case. The treeified bucket is the JDK refusing to
let a bad hash function become O(n); it is a safety net, not an invitation.

## equals without hashCode

`Contract`'s transcript is the split-brain: the same two keys, equal by
`equals`, found by an `ArrayList` and invisible to a `HashSet`. The mechanism
is worth stating precisely. `ArrayList.contains` compares with `equals` --
one loop, done. `HashSet.contains` first computes `hashCode` to pick a
bucket, and only *then* asks `equals` inside that bucket. Two equal keys with
different (identity) hashCodes land in different buckets, `equals` is never
called between them, and the lookup returns false with nothing to observe.

The compiler sees the bug coming. This is the diagnostic for a class that
declares `equals` and not `hashCode`:

```java warn
import java.util.Set;

/**
 * The class the contract chapter of every textbook warns about: equals
 * without hashCode. javac sees it too, and the warning is the last free
 * review this class will ever get.
 */
public class Broken {
    static final class Key {
        final int id;
        Key(int id) { this.id = id; }
        @Override public boolean equals(Object o) {
            return o instanceof Key k && k.id == id;
        }
    }

    public static void main(String[] args) {
        Set<Key> set = new java.util.HashSet<>();
        set.add(new Key(1));
        System.out.println(set.contains(new Key(1)));
    }
}
```

```text
warning: [overrides] Class Key overrides equals, but neither it nor any superclass overrides hashCode method
    static final class Key {
                 ^
```

`Contract`'s own `Key` carries `@SuppressWarnings("overrides")` because the
chapter needs the broken class to *exist* in order to demonstrate what it
does; in any other file, that warning is free and correct, and the fix is one
line -- `Objects.hash(id)`, or the record that derives both methods from its
components. Exercise 3 applies it and watches both structures agree.

## Mutability is a contract, not a vibe

Three list-shaped types, three different answers to "can I change this?" --
and the answers are enforced, not documented hopes. `Arrays.asList` wraps a
real array: `set` works (it writes through to the array), `add` does not --
the list is fixed-size:

```java throw
import java.util.Arrays;
import java.util.List;

public class FixedList {
    public static void main(String[] args) {
        List<String> fixed = Arrays.asList("alpha", "beta");
        System.out.println("set works: " + (fixed.set(0, "ALPHA").equals("alpha")));
        fixed.add("gamma");
        System.out.println(fixed);
    }
}
```

```text
java.lang.UnsupportedOperationException
```

`List.of` is a step stricter: immutable, and it refuses to even *hold* a null.
The rejection happens at creation, which is the best possible place -- the
bug dies at the line that wrote it, not three methods later where the null is
finally dereferenced:

```java throw
import java.util.List;

public class NullIn {
    public static void main(String[] args) {
        String user = null;
        List<String> tags = List.of("new", user);
        System.out.println(tags);
    }
}
```

```text
java.lang.NullPointerException
```

The design lesson runs deeper than "some lists are immutable". Each type
refuses a *different subset* of operations, and the refusal is the
documentation: `Arrays.asList` says "a view over my array, no resizing";
`List.of` says "a value, full stop". Choosing between them is choosing what
the next reader may assume -- and `List.of`'s eager null check is Chapter 13's
fail-fast rule applied to data: a contract violated at construction is a
stack trace pointing at the constructor, not a `NullPointerException` on
Tuesday pointing at nothing.

## What each structure is made of

The cost story closes with the object model, because the collections differ
in *shape* before they differ in algorithm. Chapter 54's 16-byte header and
4-byte compressed reference price the two list shapes:

```java run
/** What each structure is made of, in the object model of Chapter 54. */
public class MadeOf {
    public static void main(String[] args) {
        long slot = 4;
        long node = 16 + 3 * slot;   // header, item, next, prev
        System.out.println("ArrayList slot  : a " + slot + "-byte reference in an Object[]");
        System.out.println("LinkedList node : header + item + next + prev = "
                + node + " bytes before padding");
        System.out.println("the node is about " + node / slot + " times the slot, "
                + "before either points at a String");
        System.out.println("and the front-efficient queue is ArrayDeque: a circular array, not a list");
    }
}
```

```text
ArrayList slot  : a 4-byte reference in an Object[]
LinkedList node : header + item + next + prev = 28 bytes before padding
the node is about 7 times the slot, before either points at a String
and the front-efficient queue is ArrayDeque: a circular array, not a list
```

That ratio -- seven to one, before counting what the elements themselves cost
-- is the honest rebuttal to `LinkedList`'s apparent efficiency, and it joins
the documented per-operation costs into the decision table:

| Structure | Backed by | get by index | add at end | add/remove at front | contains |
| --- | --- | --- | --- | --- | --- |
| `ArrayList` | `Object[]` | O(1) | amortised O(1) | O(n) | O(n) |
| `ArrayDeque` | circular array | O(1) | O(1) | O(1) | O(n) |
| `LinkedList` | doubly-linked nodes | O(n) | O(1) | O(1) | O(n) |
| `HashMap` | bucket table | — | amortised O(1) | — | O(1) expected |
| `TreeMap` | red-black tree | O(log n) | O(log n) | — | O(log n) |

Read it for the decisions it forces. A queue needs both ends: `ArrayDeque`,
which is a *better* `LinkedList` at queueing because it has the front
operations *and* the array's density. A map: `HashMap` unless order is the
requirement, then `TreeMap` (sorted) or `LinkedHashMap` (insertion/access).
The Javadoc documents every row of that table; the object model prices the
one column it does not -- what a million entries weigh.

:::pitfall The removal that corrupts the loop

Removing from a list while a for-each iterates it is the classic, and the
failure is precise rather than random: the iterator notices. `ArrayList`'s
iterator checks the list's modification count on every `next()`, and a
`remove` that bypassed it bumps that count -- so the *second* removal in the
loop throws:

```java throw
import java.util.ArrayList;
import java.util.List;

public class Cme {
    public static void main(String[] args) {
        List<String> words = new ArrayList<>(List.of("alpha", "beta", "beta", "gamma"));
        for (String w : words) {
            if (w.startsWith("b")) {
                words.remove(w);
            }
        }
        System.out.println(words);
    }
}
```

```text
java.util.ConcurrentModificationException
```

Two details make this pitfall nastier than it looks. First, the exception is
*a feature* -- it is the fail-fast detection of a structural modification the
iterator did not make, and the alternative (silently skipping the element
after the removed one) is what older, unsupervised APIs did. Second, it
sometimes *doesn't* fire: remove the last element, or the second-to-last of
exactly the right shape, and the loop ends before the next `next()` checks
the count -- so code that corrupts the loop can pass a test suite forever and
throw in production on a different list length. Exercise 4 shows all three
routes: the iterator's own `remove`, `removeIf`, and the bare remove that
throws.

:::

:::scenario The eviction policy that was already written

A service caches the last few rendered pages. The requirements are three
lines: bounded size, least-recently-used eviction, and a count of hits and
misses. Chapter 53's ports mean the cache is behind an interface; this
scenario is the implementation, and the implementation is `LinkedHashMap`
with two decisions:

```sh run-project
echo "--- the LRU cache at work ---"
java -cp out Runner lru
```

```text
--- the LRU cache at work ---
  evicted : b
  evicted : c
resident : [a, d, e]
```

:::solution

1. **`a` was refreshed by the `get`, so `b` was eldest.** That single line --
   `cache.get("a")` -- is the difference between an LRU and a FIFO. With
   insertion order (`accessOrder = false`), the same sequence evicts `a`,
   the entry the program just asked for. The `true` in the constructor is
   the whole policy.
2. **The eviction hook is the policy, and it runs inside the structure.**
   `removeEldestEntry` is called by the map itself, after each `put`, with
   the eldest entry in hand -- so "evict when over capacity" is an override,
   not a background thread or a check scattered through the call sites.
3. **The order contract is load-bearing.** This cache is only correct because
   `LinkedHashMap` *guarantees* access-order iteration -- one of the three
   contracts from the first section. The same code over a `HashMap` compiles
   and evicts unpredictably; the contract is what makes nine lines enough.
4. **Thread safety is not included.** A cache under concurrent access needs
   the same discipline as any shared structure -- and the honest JDK answer
   for a concurrent cache is Caffeine or a `ConcurrentHashMap` with its own
   policy, mentioned here the way this book always mentions the industrial
   tool: know what it does before you need it, and know that the JDK's own
   nine-line version is how you learn what it is doing.
5. **Exercise 1 adds the counters.** Hits, misses and evictions are the
   numbers an operator asks for, and they are three fields and two
   increments -- the measurement habit of Part X, applied to a data
   structure.

:::

## Key takeaways

- Iteration order comes in three contracts: unspecified (`HashSet`/`HashMap`
  -- deterministic for fixed keys and JDK, promised to no one), insertion
  (`LinkedHash*`), and sorted (`Tree*`). Know which one you are standing on.
- *Unspecified* is worse than random: code that leans on today's hash-table
  order passes every test and breaks after an upgrade. Chapter 51's rule
  about unspecified method order, met again in the wild.
- HashMap's `table` resizes when size exceeds capacity × 0.75: 16 → 32 on
  the thirteenth insert, 32 → 64 on the twenty-fifth. The constructor with
  an expected size avoids every resize when the final size is known.
- A bucket with many same-hashed keys becomes a red-black tree (`TreeNode`)
  past eight entries: the map degrades to O(log k) instead of O(k). The
  defence is real, and the offence -- a constant `hashCode` -- is still a
  self-inflicted worst case.
- `equals` without `hashCode` produces a key that works in `ArrayList` and
  vanishes in `HashSet`: the set never calls `equals`, because the two equal
  keys live in different buckets. javac's `[overrides]` warning is the free
  review; `Objects.hash` is the fix.
- `Arrays.asList` is fixed-size (`set` yes, `add` no); `List.of` is immutable
  and rejects nulls at creation. Each refusal is the type's documentation.
- Fail-fast beats fail-later: `List.of`'s null check dies at the line that
  wrote the null, not at the dereference three methods away.
- A `LinkedList` node is 28 bytes before padding where an `ArrayList` slot is
  4 -- about seven to one -- and `ArrayDeque` gives you the front operations
  *without* the node tax. The queue should be a deque.
- The fail-fast iterator is a feature: `ConcurrentModificationException` is
  the detection of a structural modification the loop did not make -- and it
  fires only when the loop calls `next()` again, so absence of the exception
  is not absence of the bug.
- An LRU cache is `LinkedHashMap` with `accessOrder = true` and a
  `removeEldestEntry` override -- nine lines, correct because the access
  order is a contract, not an accident.

## Practice

- [ ] Wrap the LRU cache in a class with hit, miss and eviction counters and
  a `resident()` query. Drive it with a sequence that produces at least one
  of each, and explain why the counters can be plain fields on this class
  while the structures in Chapter 55 needed atomics.
- [ ] Watch the resize at scale: open the table with `--add-opens` and print
  its length after 13, 25, 49 and 97 entries. Confirm the sequence doubles
  each time the load factor is crossed, and state which constructor call
  would have avoided all four resizes.
- [ ] Fix the broken key: give `Contract`'s `Key` a `hashCode` built with
  `Objects.hash`, and show both structures agreeing. Then explain, in one
  sentence each, what `hashCode` promises *between* equal keys and what it
  does *not* promise between unequal ones.
- [ ] Remove while iterating, three ways: the iterator's own `remove`,
  `removeIf`, and the bare collection remove inside the for-each. Show the
  first two working and the third throwing, and explain why the exception
  depends on the loop calling `next()` after the modification.

## Solutions

:::solution Exercise 1

The counters are plain fields because this cache is a *single-threaded*
object: no structure inside it is shared between threads, so the Chapter 55
rules about `AtomicInteger` do not apply -- they were about counters that
multiple threads increment concurrently, and this class's thread safety is
its caller's concern, exactly as it is for `ArrayList` itself. The eviction
counter lives inside `removeEldestEntry` because that is where the eviction
*is*; the hit and miss counters live in `get` because that is the only door.

```java run
import java.util.LinkedHashMap;
import java.util.Map;

/**
 * Exercise 1. The LRU cache as a class, with the counts an operator would
 * ask for. Access order + removeEldestEntry is the whole mechanism; the
 * stats are the whole interface.
 */
public class Cache {
    static final class LruCache {
        private final LinkedHashMap<String, String> backing;
        int hits;
        int misses;
        int evictions;

        LruCache(int capacity) {
            this.backing = new LinkedHashMap<>(16, 0.75f, true) {
                @Override protected boolean removeEldestEntry(Map.Entry<String, String> eldest) {
                    boolean evict = size() > capacity;
                    if (evict) evictions++;
                    return evict;
                }
            };
        }

        String get(String key) {
            String value = backing.get(key);
            if (value != null) hits++; else misses++;
            return value;
        }

        void put(String key, String value) { backing.put(key, value); }

        int resident() { return backing.size(); }
    }

    public static void main(String[] args) {
        LruCache cache = new LruCache(3);
        cache.put("a", "1");
        cache.put("b", "2");
        cache.put("c", "3");
        cache.get("a");                    // hit; b becomes the eldest
        cache.put("d", "4");               // evicts b
        System.out.println("hit for a   : " + cache.get("a"));
        System.out.println("miss for b  : " + cache.get("b"));
        cache.put("e", "5");               // evicts c
        System.out.println("hits " + cache.hits + ", misses " + cache.misses
                + ", evictions " + cache.evictions
                + ", resident " + cache.resident());
    }
}
```

```text
hit for a   : 1
miss for b  : null
hits 2, misses 1, evictions 2, resident 3
```

:::

:::solution Exercise 2

The sequence doubles every time the load factor is crossed: 13 entries need a
32-slot table, 25 need 64, 49 need 128, 97 need 256 -- each doubling exactly
when `size` exceeds `capacity × 0.75`, and never before. A map built with
`new HashMap<>(200)` for a known 97 entries would hold all of them in one
256-slot table with no resizes at all; the default construction performed
four array replacements and copied every entry at each one. The flag, as in
the chapter, is `--add-opens java.base/java.util=ALL-UNNAMED` -- the
reflection is Chapter 51's strong encapsulation, deliberately lifted for one
measurement.

```sh run
echo "--- the table, watched across four resizes ---"
cat > Probe.java <<'EOF'
import java.lang.reflect.Field;
import java.util.HashMap;

public class Probe {
    static int tableLength(HashMap<Integer, String> m) throws Exception {
        Field f = HashMap.class.getDeclaredField("table");
        f.setAccessible(true);
        Object[] t = (Object[]) f.get(m);
        return t == null ? 0 : t.length;
    }

    public static void main(String[] args) throws Exception {
        HashMap<Integer, String> m = new HashMap<>();
        int[] checkpoints = {13, 25, 49, 97};
        int cp = 0;
        for (int i = 0; i < 97; i++) {
            m.put(i, "v");
            if (cp < checkpoints.length && m.size() == checkpoints[cp]) {
                System.out.println(m.size() + " entries -> table length " + tableLength(m));
                cp++;
            }
        }
    }
}
EOF
javac -Xlint:all -Werror --release 21 -d out Probe.java
java --add-opens java.base/java.util=ALL-UNNAMED -cp out Probe
```

```text
--- the table, watched across four resizes ---
13 entries -> table length 32
25 entries -> table length 64
49 entries -> table length 128
97 entries -> table length 256
```

:::

:::solution Exercise 3

The two promises, one sentence each. Between *equal* keys, `hashCode` must
return the same value -- that is what puts them in the same bucket, where
`equals` can be asked; break it and the set loses keys, as the broken `Key`
showed. Between *unequal* keys, `hashCode` promises nothing at all -- two
unequal keys may share a bucket freely, and the map handles it (that is what
buckets are *for*), at a cost measured in this chapter: the chain walk, and
the `TreeNode` when the chain grows. So the design goal is not correctness
but scattering -- spread unequal keys across buckets, and `Objects.hash(id)`
does for one field what `String.hashCode`'s 31-multiplier does for many
characters.

```java run
import java.util.HashSet;
import java.util.List;
import java.util.Objects;
import java.util.Set;

/**
 * Exercise 3. The same key with the contract honoured. Objects.hash(id) is
 * the one-line fix, and both structures now answer the same question the
 * same way -- because equal keys now land in the same bucket, where equals
 * can be asked.
 */
public class GoodHash {
    static final class GoodKey {
        final int id;
        GoodKey(int id) { this.id = id; }
        @Override public boolean equals(Object o) {
            return o instanceof GoodKey k && k.id == id;
        }
        @Override public int hashCode() {
            return Objects.hash(id);
        }
    }

    public static void main(String[] args) {
        List<GoodKey> list = new java.util.ArrayList<>(List.of(new GoodKey(1)));
        Set<GoodKey> set = new HashSet<>();
        set.add(new GoodKey(1));

        System.out.println("list.contains : " + list.contains(new GoodKey(1)));
        System.out.println("set.contains  : " + set.contains(new GoodKey(1)));
        System.out.println("hashCode stable across equal keys: "
                + (new GoodKey(1).hashCode() == new GoodKey(1).hashCode()));
    }
}
```

```text
list.contains : true
set.contains  : true
hashCode stable across equal keys: true
```

:::

:::solution Exercise 4

The iterator's `remove` works because it *is* the modification the iterator
knows about -- it updates the backing list and the iterator's own expected
count in the same step, so the next `next()` sees no contradiction.
`removeIf` works because it owns the loop: it iterates and removes through
the same machinery, and returns whether anything changed. The bare
collection remove throws -- here, on the second `next()` after the first
`remove` bumped the modification count; with `[alpha, beta, gamma]` and the
removal of the last element, the loop would end before the next `next()`
and *no exception would fire*, which is why the corrupting pattern survives
testing: the throw is a property of the list's length and the removal
position, not of the bug.

```java run
import java.util.ArrayList;
import java.util.Iterator;
import java.util.List;

/**
 * Exercise 4. Three ways to remove while iterating: the iterator's own
 * remove, which the list expects; removeIf, which does the loop; and the
 * bare collection remove inside the for-each, which throws -- caught here so
 * the transcript can show it.
 */
public class SafeRemoval {
    public static void main(String[] args) {
        List<String> words = new ArrayList<>(List.of("alpha", "beta", "beta", "gamma"));

        for (Iterator<String> it = words.iterator(); it.hasNext(); ) {
            if (it.next().startsWith("b")) {
                it.remove();
            }
        }
        System.out.println("iterator.remove : " + words);

        List<String> more = new ArrayList<>(List.of("alpha", "beta", "beta", "gamma"));
        boolean removed = more.removeIf(w -> w.startsWith("b"));
        System.out.println("removeIf        : " + more + " (removed " + removed + ")");

        List<String> third = new ArrayList<>(List.of("alpha", "beta", "beta", "gamma"));
        try {
            for (String w : third) {
                if (w.startsWith("b")) third.remove(w);
            }
            System.out.println("bare remove     : no exception");
        } catch (java.util.ConcurrentModificationException e) {
            System.out.println("bare remove     : ConcurrentModificationException");
        }
    }
}
```

```text
iterator.remove : [alpha, gamma]
removeIf        : [alpha, gamma] (removed true)
bare remove     : ConcurrentModificationException
```

:::
