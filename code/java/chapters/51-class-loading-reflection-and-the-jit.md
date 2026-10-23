---
chapter: 51
part: 8
title: Class Loading, Reflection and the JIT
summary: A class is found, loaded, linked and initialized, and those are four steps with different timing; `loadClass` loads and `Class.forName` initializes; three loaders delegate upward, so a JDK class always comes from the bootstrap one; reflection can read what the compiler would not let you write and the module system still decides what it may touch; the same class file loaded by two loaders is two types; a class whose initializer throws is broken for good and reports it differently the second time; and the JIT changes the size of a stack frame, so how deep a stack goes is a measurement of the compiler rather than of the stack.
minutes: 80
tags: [class-loading, classloader, reflection, modules, jit, stack, initialization]
---

Chapter 49 read the class file as a data structure, and Chapter 50 read the heap as a
graph. Between the file and the running program there are two more things this Part has
not looked at, and they are the last two.

The first is the loader. A `.class` file on a disk is not a class; something has to find
it, read it, check that it is well-formed, turn its constant pool into real references,
run its static initializers, and remember it under a name. Those are separate steps with
separate timing, and the difference between them is the reason a static block can run at a
moment that surprises you.

The second is the compiler. Java has two compilers: `javac` before the program runs, which
Chapter 49 covered, and the one *inside* the JVM that runs while the program does. That
second compiler is why a method's performance can change after it has been called ten
thousand times, and -- the part that is genuinely strange -- why the *size of a stack
frame* depends on what it decided. A measurement of how deep a stack can go is therefore
not a measurement of the stack.

Four ideas, each of which will be measured rather than asserted:

1. Loading and initializing are different steps. `loadClass` does the first; `Class.forName`
   does both.
2. There are three loaders, they form a chain, and every one of them delegates upward
   before it looks at its own path.
3. Reflection can reach code the compiler would have refused, and the module system still
   decides what it may touch -- which is a rule about *packages*, not about classes.
4. The JIT is why "warm up the benchmark" is a real instruction and not superstition.

## The whole thing, running first

Eight files. `Runner` is the entry point and the only one with a `main`; the others exist
so that each section can be run on its own. The sections that are *not* reproducible are
not in the default run, and the reason is at the end of this chapter.

```java run-files
// ===== Runner.java =====

/**
 * One entry point.
 *
 * The sections that are not reproducible are not in the default run. The depth
 * measurement depends on what the JIT decided to do, so it has to be asked for by name,
 * in a mode the caller chooses -- which is why the two depth commands in this chapter
 * pass `-Xint` and `-Xcomp` rather than trusting the default.
 */
public class Runner {
    public static void main(String[] args) throws Exception {
        if (args.length > 0) {
            section(args[0]);
            return;
        }

        System.out.println("--- loading a class is not initializing it ---");
        Loader.load();

        System.out.println("--- the loaders, and who delegates to whom ---");
        Loader.chain();
        Loader.delegation();

        System.out.println("--- what reflection can see ---");
        Reflect.report();

        System.out.println("--- and what the module system will not let it touch ---");
        Reflect.modules();
    }

    static void section(String name) throws Exception {
        switch (name) {
            case "load" -> Loader.load();
            case "chain" -> Loader.chain();
            case "delegate" -> Loader.delegation();
            case "reflect" -> Reflect.report();
            case "modules" -> Reflect.modules();
            case "twice" -> Twice.report();
            case "broken" -> broken();
            case "depth" -> Depth.report();
            case "warm" -> Depth.warm();
            default -> throw new IllegalArgumentException("unknown section: " + name);
        }
    }

    /** A class whose initializer failed is broken for good, and differently. */
    static void broken() {
        for (int attempt = 1; attempt <= 2; attempt++) {
            try {
                System.out.println("  attempt " + attempt + " : " + Broken.hello());
            } catch (Throwable t) {
                System.out.println("  attempt " + attempt + " : " + t.getClass().getName());
                if (t.getMessage() != null) {
                    System.out.println("    message : " + t.getMessage());
                }
                Throwable cause = t.getCause();
                System.out.println("    cause   : "
                        + (cause == null ? "none" : cause.getClass().getName()));
                if (cause != null && cause.getMessage() != null) {
                    System.out.println("    detail  : " + brief(cause.getMessage()));
                }
            }
        }
    }

    /** Keep one diagnostic on one line; the transcripts in this chapter are read. */
    static String brief(String s) {
        return s.length() <= 64 ? s : s.substring(0, 61) + "...";
    }
}

// ===== Boot.java =====

/**
 * A class whose only job is to announce that it has been initialized.
 *
 * Loading a class and initializing it are two different steps, and this is how to tell
 * them apart: nothing in here runs until the class is *initialized*, and a class is
 * initialized once in the life of a class loader.
 */
public class Boot {
    static {
        System.out.println("    Boot: static initializer ran");
    }
}

// ===== Loader.java =====

/**
 * The three things you can ask a class loader to do, and the difference between them.
 *
 * `loadClass` loads and does not initialize. `Class.forName` loads and initializes.
 * And every loader delegates upward before it looks at its own path, which is why a
 * JDK class always comes from the bootstrap loader however you ask for it.
 */
public class Loader {
    static String name(ClassLoader cl) {
        return cl == null ? "bootstrap" : cl.getName();
    }

    static void load() throws ClassNotFoundException {
        System.out.println("  before loadClass");
        Class<?> loaded = Boot.class.getClassLoader().loadClass("Boot");
        System.out.println("  after loadClass");
        System.out.println("  before forName");
        Class<?> initialized = Class.forName("Boot");
        System.out.println("  after forName");
        System.out.println("  both calls returned one Class : " + (loaded == initialized));
    }

    static void chain() {
        ClassLoader app = Boot.class.getClassLoader();
        System.out.println("  String            : " + name(String.class.getClassLoader()));
        System.out.println("  java.util.List    : " + name(java.util.List.class.getClassLoader()));
        System.out.println("  Boot              : " + name(app));
        System.out.println("  app's parent      : " + name(app.getParent()));
        System.out.println("  platform's parent : " + name(app.getParent().getParent()));
    }

    static void delegation() throws ClassNotFoundException {
        ClassLoader app = Boot.class.getClassLoader();
        Class<?> list = app.loadClass("java.util.List");
        System.out.println("  the app loader was asked for java.util.List");
        System.out.println("  and it came from  : " + name(list.getClassLoader()));
    }
}

// ===== Shape.java =====

/**
 * A small class to reflect on: two private final fields, one public method, one private
 * method that can fail, and a `toString` that calls the private one.
 */
public class Shape {
    private final int sides;
    private final String label;

    public Shape(int sides, String label) {
        this.sides = sides;
        this.label = label;
    }

    public int sides() {
        return sides;
    }

    private String describe() {
        if (sides < 0) {
            throw new IllegalStateException("sides cannot be negative");
        }
        return label + "/" + sides;
    }

    @Override
    public String toString() {
        return describe();
    }
}

// ===== Reflect.java =====

import java.lang.reflect.Field;
import java.lang.reflect.InaccessibleObjectException;
import java.lang.reflect.InvocationTargetException;
import java.lang.reflect.Method;
import java.util.Arrays;
import java.util.stream.Collectors;

/**
 * What reflection can see, and what it wraps.
 *
 * Two of the things here are specified and one is not. `getMethod` searches the
 * superclass chain and `getDeclaredMethod` does not. `invoke` wraps whatever the method
 * threw inside its own exception, so the real failure is one `getCause()` away. And the
 * order of `getDeclaredMethods` is not specified by anything at all -- which is why every
 * list printed here is sorted before it is printed.
 */
public class Reflect {
    static String fields(Class<?> c) {
        return Arrays.stream(c.getDeclaredFields())
                .map(f -> f.getType().getSimpleName() + " " + f.getName())
                .sorted()
                .collect(Collectors.joining(", ", "[", "]"));
    }

    static String methods(Class<?> c) {
        return Arrays.stream(c.getDeclaredMethods())
                .map(Method::getName)
                .sorted()
                .collect(Collectors.joining(", ", "[", "]"));
    }

    static void report() throws Exception {
        Class<?> c = Shape.class;
        System.out.println("  name             : " + c.getName());
        System.out.println("  simple name      : " + c.getSimpleName());
        System.out.println("  declared fields  : " + fields(c));
        System.out.println("  declared methods : " + methods(c));

        Method inherited = c.getMethod("hashCode");
        System.out.println("  getMethod finds hashCode on    : "
                + inherited.getDeclaringClass().getSimpleName());
        try {
            c.getDeclaredMethod("hashCode");
            System.out.println("  getDeclaredMethod found it");
        } catch (NoSuchMethodException e) {
            System.out.println("  getDeclaredMethod on hashCode  : NoSuchMethodException");
        }

        Shape s = new Shape(4, "square");
        Method describe = c.getDeclaredMethod("describe");
        describe.setAccessible(true);
        System.out.println("  a private method, invoked      : " + describe.invoke(s));
        System.out.println("  a public method, invoked       : " + c.getMethod("sides").invoke(s));

        try {
            describe.invoke(new Shape(-1, "bad"));
        } catch (InvocationTargetException e) {
            System.out.println("  the wrapper : " + e.getClass().getSimpleName());
            System.out.println("  the cause   : " + e.getCause());
        }
    }

    static void modules() throws Exception {
        Field f = String.class.getDeclaredField("value");
        System.out.println("  field      : " + f.getType().getSimpleName() + " "
                + f.getDeclaringClass().getName() + "." + f.getName());
        try {
            f.setAccessible(true);
            System.out.println("  accessible : " + (f.get("abc") != null));
        } catch (InaccessibleObjectException e) {
            String msg = e.getMessage();
            int at = msg.indexOf("module ");
            String tail = at < 0 ? msg : msg.substring(at);
            int hash = tail.indexOf(" @");
            System.out.println("  refused by : " + (hash < 0 ? tail : tail.substring(0, hash)));
        }
    }
}

// ===== Twice.java =====

import java.io.File;
import java.net.URL;
import java.net.URLClassLoader;

/**
 * The same class file, loaded twice, is two different types.
 *
 * Each loader is built with no parent at all, so neither can find `Boot` anywhere except
 * the directory on the command line -- and each loader keeps its own copy. The static
 * initializer runs once per loader, `==` is false across them, and yet both copies agree
 * about their superclass, because `Object` came from the bootstrap loader in both cases.
 *
 * The loads go through `Class.forName(name, true, loader)` rather than
 * `loader.loadClass(name)`, because only the first of those initializes -- and the
 * initializer running twice is half the point of the transcript.
 *
 * The path is read from `java.class.path` and is never printed: it is a temporary
 * directory, so a transcript containing it would not be reproducible.
 */
public class Twice {
    static void report() throws Exception {
        URL url = new File(System.getProperty("java.class.path")).toURI().toURL();
        ClassLoader first = new URLClassLoader(new URL[] {url}, null);
        ClassLoader second = new URLClassLoader(new URL[] {url}, null);

        System.out.println("  the first loader loads Boot  (watch the initializer)");
        Class<?> one = Class.forName("Boot", true, first);
        System.out.println("  the second loader loads Boot (watch it again)");
        Class<?> two = Class.forName("Boot", true, second);

        System.out.println("  one == two                       : " + (one == two));
        System.out.println("  one.equals(two)                  : " + one.equals(two));
        System.out.println("  their loaders differ             : "
                + (one.getClassLoader() != two.getClassLoader()));
        System.out.println("  but their superclass is one type : "
                + (one.getSuperclass() == two.getSuperclass()));
        System.out.println("  and that type is Object          : "
                + (one.getSuperclass() == Object.class));
    }
}

// ===== Broken.java =====

/**
 * A class whose initializer throws. The first attempt to use it fails with
 * `ExceptionInInitializerError`; every attempt after that fails with
 * `NoClassDefFoundError`, and the class is marked erroneous for the life of the loader.
 *
 * The two failures do not report the same thing. The first one's cause is the real
 * `NumberFormatException`, with a stack trace pointing at the line that threw. The
 * second one's message names the *class*, and its cause is an `ExceptionInInitializerError`
 * whose message is only a description of the original failure -- the text survives, the
 * exception does not. So the report you need was printed once, on the first use, and a
 * handler that logs the second one instead has logged a paraphrase.
 *
 * The failure is a real one rather than a contrived `throw`: a static field initialised
 * from a configuration value that was not there.
 */
public class Broken {
    static final int LIMIT = Integer.parseInt(System.getProperty("broken.limit", "none"));

    static String hello() {
        return "hello";
    }
}

// ===== Depth.java =====

/**
 * How deep a stack can go, which turns out to be a measurement of the JIT rather than of
 * the stack. An interpreted frame and a compiled frame are different sizes, so the same
 * method in the same thread reaches a different depth depending on what the runtime
 * decided to do with it.
 *
 * `report` is the single measurement, and it is only reproducible under `-Xint` or
 * `-Xcomp` -- the two modes where the compiler's decision is made before the program
 * starts. `warm` measures three times in one process and prints only the *relation*
 * between the measurements: whether the method was compiled at tier 3 or tier 4 changes
 * the frame size, that choice is made while the program runs, and so the numbers
 * themselves are not reproducible and are not printed.
 */
public class Depth {
    static int depth = 0;

    static void descend() {
        depth++;
        descend();
    }

    static int frames() {
        depth = 0;
        try {
            descend();
        } catch (StackOverflowError e) {
            return depth;
        }
        return depth;
    }

    static void report() {
        System.out.println("  frames : " + frames());
    }

    static void warm() {
        int cold = frames();
        int warm = frames();
        int warmer = frames();
        System.out.println("  the second and third descents agree    : " + (warm == warmer));
        System.out.println("  the first descent reached fewer frames : " + (cold < warm));
    }
}
```

```text
--- loading a class is not initializing it ---
  before loadClass
  after loadClass
  before forName
    Boot: static initializer ran
  after forName
  both calls returned one Class : true
--- the loaders, and who delegates to whom ---
  String            : bootstrap
  java.util.List    : bootstrap
  Boot              : app
  app's parent      : platform
  platform's parent : bootstrap
  the app loader was asked for java.util.List
  and it came from  : bootstrap
--- what reflection can see ---
  name             : Shape
  simple name      : Shape
  declared fields  : [String label, int sides]
  declared methods : [describe, sides, toString]
  getMethod finds hashCode on    : Object
  getDeclaredMethod on hashCode  : NoSuchMethodException
  a private method, invoked      : square/4
  a public method, invoked       : 4
  the wrapper : InvocationTargetException
  the cause   : java.lang.IllegalStateException: sides cannot be negative
--- and what the module system will not let it touch ---
  field      : byte[] java.lang.String.value
  refused by : module java.base does not "opens java.lang" to unnamed module
```

Five sections in one run. Read them in order, because they build:

- The first is the one that matters: the same class is asked for twice, once with
  `loadClass` and once with `Class.forName`, and the static initializer runs between the
  two prints that surround only the second call.
- The second names the three loaders and shows which one answers for which class.
- The third prints what reflection can see on a class with private fields and a private
  method, and what happens when a private method throws.
- The fourth shows the one thing reflection is *not* allowed to do to a JDK class.
- The fifth, `Boot: static initializer ran`, is the line to watch. It appears once, and
  the whole chapter is about the conditions under which it would appear twice.

## Loading a class is not initializing it

The first section on its own:

```sh run-project
echo "--- loading, which is not initializing ---"
java -cp out Runner load
```

```text
--- loading, which is not initializing ---
  before loadClass
  after loadClass
  before forName
    Boot: static initializer ran
  after forName
  both calls returned one Class : true
```

`Boot` has no methods and no fields. Its only content is a static initializer that prints,
which makes it a detector: the line appears if and only if the class has been initialized.

`Boot.class.getClassLoader().loadClass("Boot")` does not initialize it. The first three
lines of the transcript are printed and the detector stays silent, because `loadClass`
loads -- it reads the class file, verifies it, and produces a `Class` object -- and stops
there.

`Class.forName("Boot")` does both. The detector fires between `before forName` and
`after forName`, which is the only place in the transcript where it could fire and still
prove the point.

And the last line says the two calls returned the *same* object. They are not two classes;
they are two steps of one class. Loading is idempotent and initialization is idempotent,
and the order they happen in is the only thing that differs.

That gives the whole vocabulary in one place:

| Step | What happens | When |
| --- | --- | --- |
| Loading | The bytes are found and read; a `Class` object exists | First use, or eagerly via `loadClass` |
| Linking | Verification, preparation (static fields set to their default values), resolution | After loading, before initialization |
| Initialization | Static initializers and static field initializers run | First *active* use |

"Active use" is narrower than it sounds, and the exceptions are worth knowing because they
are the ones people get wrong. A class literal -- `Boot.class` -- loads and does not
initialize, which is why the loader section below can use it without disturbing this one.
Declaring a variable of the type does not initialize it. Creating an array of the type does
not initialize it. What does: `new`, a static method call, a non-constant static field
read, a non-constant static field write, `Class.forName` with one argument, and any
subclass's initialization.

The practical consequence is the "constant" in that list. A `static final` field
initialized with a *constant expression* is not an active use, because Chapter 49 showed
that its value was copied into the caller at compile time -- there is no field read left to
trigger anything. So a class whose only content is constants may never be initialized at
all, and its static block, if it has one, may never run. That is not a bug, and it is
surprising every time.

## Three loaders, and a delegation rule

A class loader has one job: given a binary name, produce a `Class`. There are three of
them, and they are chained.

```sh run-project
echo "--- the loaders, and who delegates to whom ---"
java -cp out Runner chain

echo "--- and a JDK class, asked for through the app loader ---"
java -cp out Runner delegate
```

```text
--- the loaders, and who delegates to whom ---
  String            : bootstrap
  java.util.List    : bootstrap
  Boot              : app
  app's parent      : platform
  platform's parent : bootstrap
--- and a JDK class, asked for through the app loader ---
  the app loader was asked for java.util.List
  and it came from  : bootstrap
```

`name` in that file is three lines long and is doing real work: a loader's `getName()` is
`"app"` or `"platform"`, and the bootstrap loader has no name at all -- it is represented
by `null`, because it is part of the virtual machine rather than a Java object. So
`null == bootstrap` is not a shortcut; it is the only way the API can express it.

The chain is: bootstrap, then platform, then app. Bootstrap has the core of the JDK --
`java.base`, which is where `String` and `java.util.List` live. Platform has the modules
that are not the core and not yours: XML, SQL, the JDK's own tooling. App has your class
path, which is where `Boot` lives.

The second half of the transcript is the rule that makes this a chain rather than three
unrelated loaders. The app loader was asked for `java.util.List`, and the class came from
the bootstrap loader.

That is delegation: **a loader asks its parent first, and only looks at its own path if
the parent cannot supply the class.** It is why you cannot shadow a JDK class by putting
your own `java.util.List` on the class path -- the app loader never gets to look, because
the bootstrap loader answers first. It is also why a library that must be loadable in
isolation is put in a loader whose parent is `null`, which is exactly what the scenario
below does.

## What reflection can see

`Class` is an object, and almost everything the compiler knows is on it.

```sh run-project
echo "--- what reflection can see ---"
java -cp out Runner reflect
```

```text
--- what reflection can see ---
  name             : Shape
  simple name      : Shape
  declared fields  : [String label, int sides]
  declared methods : [describe, sides, toString]
  getMethod finds hashCode on    : Object
  getDeclaredMethod on hashCode  : NoSuchMethodException
  a private method, invoked      : square/4
  a public method, invoked       : 4
  the wrapper : InvocationTargetException
  the cause   : java.lang.IllegalStateException: sides cannot be negative
```

Four things in that transcript are worth separating, because three of them are specified
and one is not.

**`getMethod` searches upward; `getDeclaredMethod` does not.** `Shape` declares three
methods and does not declare `hashCode`, so `getMethod("hashCode")` finds `Object`'s and
reports that it is declared by `Object`, while `getDeclaredMethod("hashCode")` throws
`NoSuchMethodException`. The naming is the rule: *declared* means "written in this class
file", and everything else means "visible from here".

**`setAccessible(true)` is what reaches a private member.** `describe` is private, and the
call succeeds and returns `square/4`. Note what that means: `private` is a rule the
*compiler* enforces and reflection can be asked to skip. It is not a security boundary in
a single-module program, which is why the next section exists.

**The lists are sorted, and that is not a style choice.** The order of `getDeclaredMethods`
is not specified by anything -- not by the source, not by the class file, not by the JVM
specification. It happens to be stable for a given class file on a given JVM, which is
worse than unstable, because a test written against the raw order passes locally and fails
after a recompile. Every list this chapter prints is sorted first, and so should every list
you compare.

**And the fourth is the one that costs people an afternoon.** `invoke` wraps whatever the
method threw:

:::pitfall The exception inside the reflection call

A reflective call has three failure modes, and only one of them is wrapped.

If the method itself threw, `invoke` catches it and throws `InvocationTargetException`
whose `getCause()` is the real one. So a stack trace from a reflective call has the
reflection machinery at the top and the actual failure buried below it, and the exception
you catch is not the exception you care about. Always `getCause()` before logging, or the
report will name `Method.invoke` as the site of the bug.

If the *lookup* failed -- the method does not exist, or the name or parameter types do not
match -- you get a `ReflectiveOperationException`, and there is no wrapper.

And if the receiver or the argument is the wrong type, you get a plain
`IllegalArgumentException`, because the call never reached the method. That one is not
wrapped, and it is not a `ReflectiveOperationException` either, so a handler that catches
only the latter will let it escape.

:::

## What reflection is not allowed to touch

`setAccessible` is a request, and the module system can refuse it.

```sh run-project
echo "--- reflecting into a JDK class, with nothing opened ---"
java -cp out Runner modules

echo "--- and with the module opened on the command line ---"
java --add-opens java.base/java.lang=ALL-UNNAMED -cp out Runner modules
```

```text
--- reflecting into a JDK class, with nothing opened ---
  field      : byte[] java.lang.String.value
  refused by : module java.base does not "opens java.lang" to unnamed module
--- and with the module opened on the command line ---
  field      : byte[] java.lang.String.value
  accessible : true
```

The first half fails, and the message is worth reading in full. The program trims it,
because the last word of the real message is an identity hash of the module object -- a
number that changes every run -- and a transcript containing it would not be reproducible.
What is left is the part that is a fact: the field is `byte[] java.lang.String.value`, and
the refusal is `module java.base does not "opens java.lang" to unnamed module`.

That message is precise about what went wrong, and it is not about `private`. Strong
encapsulation is a rule about *packages*: `java.base` does not open the package
`java.lang` to code in the unnamed module, so nothing in that package is reflectively
reachable regardless of its modifiers. This is why `setAccessible` on JDK internals stopped
working at Java 9 and why every framework that does it anyway ships with a list of
`--add-opens` flags in its documentation.

The second half is that flag, and the same program against the same field succeeds:

```sh
java --add-opens java.base/java.lang=ALL-UNNAMED -cp out Runner modules
```

`--add-opens java.base/java.lang` names a module and a package, and `ALL-UNNAMED` says who
is being granted access -- the class path, which is in the unnamed module because a class
path has no module descriptor. Nothing about the program changed. The permission is
supplied from outside, on the command line, which is the point: a library cannot grant
itself this, and that is deliberate.

## The compiler that runs while your program does

`javac` is not the only compiler in the picture. The JVM contains a second one, and it
looks at your code *while the program is running*.

A measurement first. This is the number of frames that fit on one thread's stack, for one
method that recurses with no base case:

```sh run-project
echo "--- interpreted only: the same number every time ---"
java -Xint -cp out Runner depth

echo "--- compiled ahead of time: a different number, also every time ---"
java -Xcomp -cp out Runner depth

echo "--- and the same method three times in one process ---"
java -cp out Runner warm
```

```text
--- interpreted only: the same number every time ---
  frames : 20590
--- compiled ahead of time: a different number, also every time ---
  frames : 123558
--- and the same method three times in one process ---
  the second and third descents agree    : true
  the first descent reached fewer frames : true
```

The first two numbers are the demonstration. Interpreted, the same method reaches
**20590** frames; compiled, it reaches **123558** -- six times as deep. Nothing about the
stack changed, and nothing about the method changed. An interpreted frame carries an
operand stack and a slot for every local; a compiled frame keeps most of that in machine
registers, so it is a fraction of the size. The stack limit is the same in both cases, and
the frames are not.

Those two modes are in the transcript, and the default mode is not, for a reason that is
itself the point. `-Xint` turns the JIT off entirely and `-Xcomp` compiles everything
before the program starts, so in both cases the compiler's decision is already made when
the measurement happens. With no flag at all, the decision is made *during* the run, and
the number moves: the runs this chapter was written against produced 46160, 46042, 46160
and 47117 frames. Four runs, four different answers, none of them wrong. A book cannot
print a number that changes, so the transcript shows the two modes where it does not.

The third group measures that variability honestly. The same method is run three times in
one process: the first descent happens before the compiler has looked at it, the second and
third after. Only the *relation* between them is printed, because only the relation is
reproducible -- whether the method is compiled at tier 3 or tier 4 changes the frame size,
and which tier it reaches is a decision the runtime makes while the program runs. The
first descent always reaches fewer frames, and the second and third always agree with each
other. That is what "the program has warmed up" means, and it is why a benchmark that
reports one number from one run is not a benchmark.

Tier 3 and tier 4 are the two levels of the optimising compiler: tier 3 is the fast,
lightly-optimising one that compiles almost immediately, and tier 4 is the slow one that
inlines, devirtualises and eliminates, and only runs on methods that have proved they are
worth it. A method is compiled by tier 3 first and recompiled by tier 4 later, if it is
still hot. And when tier 4 has made an assumption that turns out to be false -- a
subclass appeared, a branch was never taken and then was -- the compiled code is thrown
away and the method goes back to the interpreter. That is *deoptimisation*, and it is why
"it was fast in the benchmark" and "it is fast in production" are different claims.

:::scenario The class that is two types

A class is initialized once. The previous sections established that, and this one is about
the word that was doing the work in that sentence.

Two loaders are built, each with no parent at all, so neither can find `Boot` anywhere
except the directory on the command line. Each then loads `Boot` by name, with
initialization requested. Watch the initializer, and then watch the comparisons.

```sh run-project
echo "--- one class file, two loaders, and the initializer twice ---"
java -cp out Runner twice
```

```text
--- one class file, two loaders, and the initializer twice ---
  the first loader loads Boot  (watch the initializer)
    Boot: static initializer ran
  the second loader loads Boot (watch it again)
    Boot: static initializer ran
  one == two                       : false
  one.equals(two)                  : false
  their loaders differ             : true
  but their superclass is one type : true
  and that type is Object          : true
```

:::solution

1. **The initializer ran twice.** That is not a contradiction of the previous sections; it
   is the missing qualifier. A class is initialized once *per loader*, and there are two
   loaders here, so there are two classes.
2. **`one == two` is `false`, and `one.equals(two)` is `false` with it.** `Class` does not
   override `equals`, so identity is the comparison -- but the result would be the same
   either way, because these are genuinely two different runtime types that happen to have
   been built from the same bytes.
3. **So `instanceof` fails across them.** A `Boot` from the first loader is not a `Boot`
   from the second, in the only sense that matters to the JVM: an `instanceof` test, a cast,
   or a method parameter will all refuse it. This is the mechanism behind the error you get
   from a plugin system, a hot-reload, or two versions of a library on one class path --
   `ClassCastException: class Boot cannot be cast to class Boot`, which reads like a lie
   until you have seen this transcript.
4. **And the static state is not shared.** Two copies of a class means two copies of every
   static field. A singleton built under the first loader is not the singleton the second
   loader sees, so a "singleton" is only a singleton within one loader -- which is the
   precise reason a `ClassLoader` is the boundary that dependency-injection containers and
   application servers are built around.
5. **The superclass is one type in both, and that is the whole trick.** `one.getSuperclass()`
   and `two.getSuperclass()` are the same `Object`, because `Object` came from the bootstrap
   loader in both cases. A loader with a `null` parent can still find the JDK, because the
   bootstrap loader is consulted before any parent is. That is how you get two copies of
   your own classes and one copy of the language.
6. **The general rule, and the end of this Part.** A class's identity is (name, loader) --
   not the name, and not the file. Everything else follows: delegation, the refusal to
   shadow a JDK class, and the reason `Class.forName` takes a loader as an optional second
   argument. The class file is the contract, as Chapter 49 said; the loader is the
   namespace it is signed in.

:::

:::pitfall The initializer that failed once

A class that fails to initialize does not fail again the same way.

The first attempt throws `ExceptionInInitializerError`, whose cause is the real failure --
here a `NumberFormatException` from a static field initialized out of a configuration value
that was not there. The second attempt throws `NoClassDefFoundError`, whose message names
the *class* rather than the failure, and whose cause is an `ExceptionInInitializerError`
carrying only a description of the original. The text survives; the exception does not, and
neither does the stack trace that named the line.

```sh run-project
echo "--- a class whose initializer throws, used twice ---"
java -cp out Runner broken
```

```text
--- a class whose initializer throws, used twice ---
  attempt 1 : java.lang.ExceptionInInitializerError
    cause   : java.lang.NumberFormatException
    detail  : For input string: "none"
  attempt 2 : java.lang.NoClassDefFoundError
    message : Could not initialize class Broken
    cause   : java.lang.ExceptionInInitializerError
    detail  : Exception java.lang.NumberFormatException: For input string: ...
```

So the class is broken for the life of the loader, and the useful report was printed once,
on the first use. A handler that logs the second failure instead of the first has logged a
paraphrase -- and a retry loop around a class initializer is not a retry, because nothing
will be attempted a second time.

:::

## The name that is not there

`Class.forName` takes a string, so the compiler cannot check it, and the failure is a
runtime one.

```java throw
/**
 * A name that is not on the class path. `Class.forName` answers with a checked exception
 * rather than a null, because the caller is expected to have a plan for the case where
 * the class is not there -- a plugin directory that is empty, a driver that was not
 * installed, an optional dependency that was not declared.
 */
public class Missing {
    public static void main(String[] args) throws ClassNotFoundException {
        Class.forName("com.example.Absent");
    }
}
```

```text
Exception in thread "main" java.lang.ClassNotFoundException: com.example.Absent
```

It is a checked exception, and that is a design decision worth noticing: the method does not
return `null` and it does not throw an unchecked error. The caller is being told, in the
signature, that a name might not resolve -- which is the right shape for the four situations
this method exists for: a JDBC driver named in a configuration file, a plugin discovered at
runtime, an optional dependency, and a class named in an annotation.

The other shape is worse and more common: `Class.forName` inside a `try` whose `catch` is
empty, or whose handler logs and continues. A missing class is not a warning. If the code
was going to call a method on it, the next thing that happens is a
`NullPointerException` somewhere else, and the two are now unrelated in the report.

## The wildcard the compiler will not narrow

`Class.forName` returns `Class<?>`, and the wildcard is not something you can assign past.

```java bad
/**
 * `Class.forName` returns `Class<?>`, because the name is a string and the compiler has
 * nothing to check it against. Assigning it to a `Class<String>` is not a cast the
 * compiler will insert for you: the wildcard is a real unknown, and only a cast at the
 * call site acknowledges that.
 */
public class RawClass {
    public static void main(String[] args) throws Exception {
        Class<String> c = Class.forName("java.lang.String");
        System.out.println(c.getSimpleName());
    }
}
```

```text
error: incompatible types: Class<CAP#1> cannot be converted to Class<String>
        Class<String> c = Class.forName("java.lang.String");
                                       ^
  where CAP#1 is a fresh type-variable:
    CAP#1 extends Object from capture of ?
```

The error names a capture, `CAP#1`, which is the compiler's name for "the unknown type
argument of this particular wildcard" -- a fresh type variable invented to stand for
whatever the runtime will hand back. It cannot be converted to `Class<String>`, because
nothing in the source says the class named by that string is `String`; the string is a
runtime value.

`CAP#1` is stable for a given compilation, which is why it can appear in a transcript at
all, and it is one of the few identifiers in a Java diagnostic that is not a name you wrote.
The fix is a cast, and the cast is where the honesty goes: `(Class<String>) Class.forName(…)`
compiles and warns about an unchecked cast, which is the compiler saying that you have taken
responsibility for a fact it cannot check. That is exactly what `Class.cast` exists for when
you want the check to happen at run time instead.

## The constructor call that was replaced

`Class.newInstance()` is the oldest way to call a no-arg constructor reflectively. It is
deprecated, and the message says which method and which class:

```java warn
/**
 * `Class.newInstance()` is the old way to call a no-arg constructor reflectively. It is
 * deprecated because it propagates any exception the constructor threw, checked ones
 * included, without wrapping it -- so the caller cannot tell a constructor failure from a
 * reflection failure. `getDeclaredConstructor().newInstance()` wraps, and that is the
 * form to use.
 */
public class Legacy {
    static class Thing {
        Thing() {
        }
    }

    public static void main(String[] args) throws Exception {
        Thing t = Thing.class.newInstance();
        System.out.println(t != null);
    }
}
```

```text
warning: [deprecation] newInstance() in Class has been deprecated
        Thing t = Thing.class.newInstance();
                             ^
  where T is a type-variable:
    T extends Object declared in class Class
```

The reason is in the signature, not in the speed. `Class.newInstance()` declares that it
throws `InstantiationException` and `IllegalAccessException` -- and it also propagates
*anything the constructor threw*, checked exceptions included, without wrapping them. So
the caller cannot tell a constructor failure from a reflection failure, and a checked
exception that the constructor was never declared to throw appears at a call site that did
not declare it either.

`getDeclaredConstructor().newInstance()` is the replacement, and it is better for one
reason: it wraps whatever the constructor threw in `InvocationTargetException`, exactly as
`Method.invoke` does. The three failure modes are then distinguishable again, which is the
whole content of the pitfall earlier in this chapter -- and it is why the deprecation is
about correctness rather than about style.

## Key takeaways

- Loading, linking and initializing are three steps. `loadClass` does the first,
  `Class.forName` does all three, and only the third runs your static initializers.
- A class is initialized at most once *per loader*. Everywhere in this Part where that
  qualifier was implicit, this chapter makes it explicit.
- `Boot.class` loads and does not initialize. So does declaring a variable of the type, and
  so does creating an array of it.
- A `static final` field holding a constant expression is not an active use, because its
  value was inlined at compile time. A class that is only constants may never be
  initialized.
- There are three loaders -- bootstrap, platform, app -- and the bootstrap one is `null`,
  because it is part of the VM rather than a Java object.
- A loader asks its parent before its own path, which is why you cannot shadow a JDK class
  from the class path.
- A class's identity is (name, loader). The same file loaded twice is two types, and
  `instanceof` refuses one where it expects the other.
- Two copies of a class means two copies of its static state, which is why a `ClassLoader`
  is the boundary a container is built around.
- `getMethod` searches the superclass chain and `getDeclaredMethod` does not. *Declared*
  means written in this class file.
- The order of `getDeclaredMethods` is not specified by anything. Sort before you compare,
  or the test passes locally and fails after a recompile.
- `setAccessible(true)` reaches a private member, because `private` is a rule the compiler
  enforces rather than a boundary the runtime does.
- Strong encapsulation is a rule about packages, not about modifiers. `--add-opens` names a
  module and a package, and only the command line can grant it.
- `Method.invoke` wraps whatever the method threw in `InvocationTargetException`; the real
  failure is one `getCause()` away. A wrong receiver or argument is *not* wrapped, and is
  not a `ReflectiveOperationException` either.
- `Class.forName` throws a checked `ClassNotFoundException`, because a name might not
  resolve and the caller is expected to have a plan.
- A class whose initializer throws is broken for the life of the loader, and it reports the
  failure differently the second time. The useful trace was printed once.
- `Class.newInstance()` is deprecated because it propagates the constructor's own checked
  exceptions without wrapping them, so the three failure modes become indistinguishable.
- An interpreted frame and a compiled frame are different sizes, so how deep a stack goes
  is a measurement of the compiler. `-Xint` and `-Xcomp` are the two modes where that
  measurement is reproducible.
- With the JIT on, the same program reaches a different depth depending on what it has
  already done. That is what warming up a benchmark means, and it is why one number from
  one run is not a measurement.
- Tier 4's optimisations rest on assumptions, and a violated assumption throws the compiled
  code away. Fast in a benchmark and fast in production are different claims.

## Practice

- [ ] A class is initialized at most once per loader. Write a program that loads one class
  ten times -- five times without initialization and five times with -- and report how many
  times the initializer ran. Explain what the first five loads produced if not an
  initialized class.
- [ ] `getMethods` and `getDeclaredMethods` answer different questions. Write a program with
  a class that extends another and implements an interface, and report which members each
  method finds. Explain why every list must be sorted before it is compared.
- [ ] Reflection wraps the exception a method threw, and does not wrap a wrong receiver.
  Write a program that produces both, and say which handler catches each.
- [ ] An array is reflectively constructible. Write a program that builds an `int[]` with
  `Array.newInstance`, fills it, and reports the name of `int[]` and of `String[]`, and
  whether a `String[]` is also an `Object[]`.

## Solutions

:::solution Exercise 1

The initializer runs once, after the second group of loads and before the direct use. The
first five loads produced five `Class` objects -- the same `Class` object, five times --
for a class that had been read, verified and linked but not initialized. That is what makes
`Class.forName(name, false, loader)` useful: it lets you find out whether a class exists,
and what it is called, without running any of its code. The `false` is `initialize`.

The direct use at the end does not run the initializer a second time, because the second
group already did. The position of the output is the measurement: an initializer's print
appears once, and where it appears is the only evidence of which call triggered it.

```java run
/**
 * Exercise 1. A class is initialized at most once per loader, however many times you ask
 * for it. Ten loads, one initializer.
 *
 * The observable is the *position* of the initializer's output: it does not appear after
 * the first five loads, because `Class.forName(name, false, loader)` loads without
 * initializing, and it appears once after the second five, because the first of those
 * initializes and the other four find it already done.
 */
public class Once {
    static class Counter {
        static {
            System.out.println("    Counter: initializer ran");
        }

        static int value() {
            return 42;
        }
    }

    public static void main(String[] args) throws Exception {
        ClassLoader app = Once.class.getClassLoader();

        System.out.println("  five loads that do not initialize:");
        for (int i = 0; i < 5; i++) {
            Class.forName("Once$Counter", false, app);
        }

        System.out.println("  five loads that do:");
        for (int i = 0; i < 5; i++) {
            Class.forName("Once$Counter", true, app);
        }

        System.out.println("  and a direct use of the class:");
        System.out.println("    value() : " + Counter.value());
    }
}
```

```text
  five loads that do not initialize:
  five loads that do:
    Counter: initializer ran
  and a direct use of the class:
    value() : 42
```

:::

:::solution Exercise 2

`getDeclaredFields` returns one field and `getFields` returns two, because `getFields`
includes the public field inherited from `Base`. The same split appears in the methods:
`getDeclaredMethods` finds `name` and `own` and nothing else, while `getMethods` finds
`base` -- inherited and public -- and does not find `secret`, which is private and
therefore invisible from outside its own class whatever the search does.

`getMethods` also returns every public method of `Object`, which is why its count is
larger than the list of names you wrote. That is not noise; it is the same rule, applied to
the root of the hierarchy.

The sorting is required because the order of `getDeclaredMethods` is unspecified. A test
that compares the raw array against a literal list is asserting something the JVM never
promised, and it will pass until a recompile or a JDK upgrade changes the order -- at which
point it looks like a logic bug in your code rather than an assumption in your test.

```java run
import java.lang.reflect.Field;
import java.lang.reflect.Method;
import java.util.Arrays;
import java.util.stream.Collectors;

/**
 * Exercise 2. `getDeclaredX` answers for the class itself; `getX` answers for the class
 * and everything public that it inherits.
 *
 * The sorting is not a style choice. The order of `getDeclaredMethods` is not specified
 * by anything, so a test that compares the raw array against a literal list is a test
 * that can break on a new JDK -- and it will break in a way that looks like a logic bug.
 */
public class Members {
    interface Named {
        String name();
    }

    static class Base {
        public int baseField;

        public void base() {
        }

        private void secret() {
        }
    }

    static class Derived extends Base implements Named {
        public int derivedField;

        @Override
        public String name() {
            return "derived";
        }

        private void own() {
        }
    }

    static String fields(Field[] fields) {
        return Arrays.stream(fields).map(Field::getName)
                .sorted().collect(Collectors.joining(", ", "[", "]"));
    }

    static String methods(Method[] methods) {
        return Arrays.stream(methods).map(Method::getName)
                .sorted().collect(Collectors.joining(", ", "[", "]"));
    }

    static boolean has(Method[] methods, String name) {
        return Arrays.stream(methods).anyMatch(m -> m.getName().equals(name));
    }

    public static void main(String[] args) {
        Class<?> c = Derived.class;
        System.out.println("  declared fields  : " + fields(c.getDeclaredFields()));
        System.out.println("  all fields       : " + fields(c.getFields()));
        System.out.println("  declared methods : " + methods(c.getDeclaredMethods()));
        System.out.println("  public methods   : " + c.getMethods().length);
        System.out.println("  base() is inherited and public : " + has(c.getMethods(), "base"));
        System.out.println("  secret() is private            : " + has(c.getMethods(), "secret"));
        System.out.println("  own() is declared here         : " + has(c.getDeclaredMethods(), "own"));
    }
}
```

```text
  declared fields  : [derivedField]
  all fields       : [baseField, derivedField]
  declared methods : [name, own]
  public methods   : 11
  base() is inherited and public : true
  secret() is private            : false
  own() is declared here         : true
```

:::

:::solution Exercise 3

The method that throws produces `InvocationTargetException`, and the real
`IllegalArgumentException` is its cause. That is the wrapped case: the call reached the
method, the method threw, and reflection caught it in order to preserve the distinction
between "the method failed" and "the call never happened".

The wrong receiver produces a bare `IllegalArgumentException` with no wrapper, because the
call never reached the method. Note that it is also not a `ReflectiveOperationException`,
so a handler that catches only that will let it escape -- and a `catch (Exception e)` around
a reflective call, which is what most code does, will report the reflection failure and the
method failure as if they were the same thing.

```java run
import java.lang.reflect.InvocationTargetException;
import java.lang.reflect.Method;

/**
 * Exercise 3. A reflective call has three failure modes and only one of them is wrapped.
 *
 * If the method itself throws, `invoke` wraps it in `InvocationTargetException` and the
 * real failure is one `getCause()` away -- which is why a stack trace full of reflection
 * frames usually hides the actual bug. If the lookup fails, you get a
 * `ReflectiveOperationException`. And if the receiver or the argument type is wrong, you
 * get a plain `IllegalArgumentException`, because the call never reached the method.
 */
public class Unwrap {
    static class Job {
        int run(int n) {
            if (n < 0) {
                throw new IllegalArgumentException("n must not be negative");
            }
            return n * 2;
        }
    }

    static void call(Object target, Object arg) {
        try {
            Method m = Job.class.getDeclaredMethod("run", int.class);
            m.setAccessible(true);
            System.out.println("  ok          : " + m.invoke(target, arg));
        } catch (InvocationTargetException e) {
            System.out.println("  the wrapper : " + e.getClass().getSimpleName());
            System.out.println("  the cause   : " + e.getCause());
        } catch (ReflectiveOperationException e) {
            System.out.println("  lookup      : " + e.getClass().getSimpleName());
        } catch (IllegalArgumentException e) {
            System.out.println("  bad call    : " + e.getClass().getSimpleName()
                    + " (not wrapped)");
        }
    }

    public static void main(String[] args) {
        call(new Job(), 21);
        call(new Job(), -1);
        call("not a Job", 21);
    }
}
```

```text
  ok          : 42
  the wrapper : InvocationTargetException
  the cause   : java.lang.IllegalArgumentException: n must not be negative
  bad call    : IllegalArgumentException (not wrapped)
```

:::

:::solution Exercise 4

`Array.newInstance(int.class, 3)` returns an `int[]`, which is why the cast is checked at
run time: an `int[]` is not an `Object[]`, because its component type is primitive. The
array's class name is `[I`, which is the class file's notation -- `[` for an array, `I` for
`int` -- and the same string works in `Class.forName`, which is how a framework that only
has a type name in text can build the array.

A `String[]` is named `[Ljava.lang.String;`, with `L` for a reference type and a semicolon
to terminate it, and it *is* an `Object[]`, because its component type is a reference type.
That asymmetry is the reason a method that takes `Object[]` accepts a `String[]` and rejects
an `int[]`, and it is the same distinction that makes `List<int>` impossible while
`List<int[]>` is fine.

```java run
import java.lang.reflect.Array;

/**
 * Exercise 4. An array is an object, and a reflective one is a real array of a real
 * component type.
 *
 * `Array.newInstance(int.class, 3)` returns an `int[]` -- not an `Object[]`, which is why
 * the cast is checked at run time. The name `[I` is the class file's name for `int[]`,
 * and it is the name you pass to `Class.forName` when the component type is primitive.
 * A `String[]` is an `Object[]` as well, because its component type is a reference type.
 */
public class ReflectArray {
    public static void main(String[] args) throws Exception {
        int[] ints = (int[]) Array.newInstance(int.class, 3);
        Array.setInt(ints, 0, 7);
        Array.setInt(ints, 1, 8);
        Array.setInt(ints, 2, 9);

        System.out.println("  created        : " + ints.getClass().getName());
        System.out.println("  component type : "
                + ints.getClass().getComponentType().getSimpleName());
        System.out.println("  length         : " + Array.getLength(ints));
        System.out.println("  element 1      : " + Array.getInt(ints, 1));

        Class<?> forName = Class.forName("[I");
        System.out.println("  [I is int[]    : " + (forName == int[].class));

        String[] strings = new String[2];
        System.out.println("  String[] name  : " + strings.getClass().getName());
        System.out.println("  and is an Object[] : " + (strings instanceof Object[]));
    }
}
```

```text
  created        : [I
  component type : int
  length         : 3
  element 1      : 8
  [I is int[]    : true
  String[] name  : [Ljava.lang.String;
  and is an Object[] : true
```

:::
