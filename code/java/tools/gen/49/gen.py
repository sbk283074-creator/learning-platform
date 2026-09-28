"""Chapter 49 -- Bytecode, `javap` and the Toolchain Reference.

Everything here is a measurement. The library is compiled by the `run-files` listing and
every other block disassembles it, so nothing in the chapter is a claim about what javac
"probably" emits.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from javagen import Gen  # noqa: E402

CHAPTERS = HERE.parent.parent.parent / "chapters"
gen = Gen(HERE, CHAPTERS, "49-bytecode-javap-and-the-toolchain-reference.md")

BLOCKS = {
    "core": gen.run_files(["Arithmetic.java", "Point.java", "Shapes.java", "Lambdas.java",
                           "Box.java", "StringBox.java", "Erased.java", "Runner.java"]),
    "stack": gen.sh("stack.sh", "run-project"),
    "locals": gen.sh("locals.sh", "run-project"),
    "header": gen.sh("header.sh", "run-project"),
    "record": gen.sh("record.sh", "run-project"),
    "sealed": gen.sh("sealed.sh", "run-project"),
    "lambda": gen.sh("lambda.sh", "run-project"),
    "erasure": gen.sh("erasure.sh", "run-project"),
    "concat": gen.sh("concat.sh", "run-project"),
    "scenario": gen.sh("scenario.sh", "run-project"),
    "tools": gen.sh("tools.sh", "run-project"),
    "redundant": gen.warn("Redundant.java", "redundant cast to int", 3),
    "capture": gen.bad("Capture.java", "final or effectively final", 3),
    "sol1": gen.sh("sol1.sh", "run-project"),
    "sol2": gen.sh("sol2.sh", "run-project"),
    "sol3": gen.sh("sol3.sh", "run-project"),
    "sol4": gen.sh("sol4.sh", "run-project"),
}

TEMPLATE = r"""---
chapter: 49
part: 8
title: Bytecode, `javap` and the Toolchain Reference
summary: The source is a convenient fiction and the class file is the contract. A method is a stack machine; the names of the locals are not in the file unless you ask; the header carries a version that decides whether a JVM will load it at all; a record's generated methods are call sites, not code; a switch over a sealed type is a runtime lookup; a lambda is a synthetic method with no class file; a type argument is an attribute; string concatenation is a recipe; and a `static final int` is compiled into whoever read it.
minutes: 80
tags: [bytecode, javap, class-file, invokedynamic, erasure, toolchain, jvm]
---

Chapter 11 said generics are erased. Chapter 31 said the memory model is about
happens-before. Chapter 16 said a `switch` expression cannot fall through, and Chapter
14 said a lambda is a method. Every one of those was a statement about a runtime you had
not seen yet, and this Part is where you see it. The way in is the file `javac` actually
writes: `.class`, which is a header, a constant pool, and a list of instructions for a
stack machine.

Reading it is not idle curiosity. Nearly every bug in this book that was *not* a logic
bug was a disagreement about what the compiler had already done for you. A lambda cannot
write back to the variable it captured, because the capture is an argument to a method
and there is nowhere to write. A `static final int` was copied into its callers, so
changing it changed nothing until they were recompiled too. A bridge method appears in a
stack trace and belongs to no line of your source. A class file compiled for a newer
release is refused outright by an older JVM, with an error that names a version number
rather than a line. None of those are visible in the source, and all of them are visible
in one `javap` command.

This chapter is a reference, so it is organised around the file rather than around a
program: the instructions, the header, the things the compiler generates, the things the
compiler throws away, and finally the tools -- because `javap` is one of seventeen
programs in the JDK and knowing which of them reads what is most of the skill.

## The whole thing, running first

Eight small files. `Runner` is the program; the others exist so that each one can be
disassembled in a few dozen lines without a reader losing the thread.

```java run-files
@@core@@
```

That is the behaviour. The rest of the chapter is the same code seen from underneath,
and the first thing to get used to is that none of the source survives. There are no
variables, no expressions, and no types in the class file -- there are local slots, a
stack, and instructions that move values between them.

## A method is a stack, not a register file

```sh run-project
@@stack@@
```

`javap` prints each instruction's full method descriptor as a trailing comment, and a
descriptor is as long as the types in it, so a handful of lines in this chapter run past
the width of the page. They are left verbatim: shortening a descriptor would change what
the tool said, and the descriptor is often the thing being read.

Read `add` first, because it is the smallest complete method:

```
static int add(int, int);
   0: iload_0
   1: iload_1
   2: iadd
   3: istore_2
   4: iload_2
   5: ireturn
```

`iload_0` pushes local slot 0 onto the stack, `iload_1` pushes slot 1, and `iadd` pops
both, adds them, and pushes the result. The JVM has no registers in the instruction set:
every operation is "take from the top of the stack, leave the result on top". That is why
the instructions read like a calculator rather than like assembly.

Two things in those six instructions are worth stopping on.

**The compiler did not optimise.** `int sum = a + b; return sum;` needs four
instructions, not six, and javac emitted six anyway: it stored the sum into slot 2 and
loaded it straight back. javac does almost no optimisation on purpose -- the JIT does
that work, at runtime, with the whole program in view. A bytecode-level "optimisation"
that makes a stack trace unreadable is a bad trade, and the design decision was to make
that trade only where the program is actually running.

**The parameter names are gone.** `static int add(int, int)` has two parameters and no
way to tell you what they are called. The source says `a` and `b`; the descriptor says
`II`; the slot numbers say 0 and 1. Names are not part of the contract, and the class
file only carries them if you ask it to.

The other three methods each put a different family on screen. `sumTo` is the loop, and
it is worth tracing the control flow: the condition at offset 4 is inverted (`if_icmpgt`
jumps *out* when `i > n`), the body is at 9, the increment is a single `iinc 2, 1` at
13, and the backward jump is `goto 4`. A `for` loop is a test, a body, an increment and
a jump back to the test, in that order, with no structure left over.

`scale` is the widening conversion: `iload_0` pushes the `int`, `i2l` widens it to a
`long` on the stack, and `lmul` multiplies. `classify` is the branch and the ternary,
and shows that `ldc` loads a `String` constant -- the three strings in that method live
in the constant pool, not in the instructions.

## The names are not in the file unless you ask for them

```sh run-project
@@locals@@
```

The harness compiles this chapter's library the way every other chapter's is compiled,
and the first line of the transcript is the answer to "how many local variable tables
does that build contain": **zero**. There are five methods in `Arithmetic` and not one
of them records the name of a local.

Then the same file is compiled again with `-g`, and the count is **five**. Now `scale`
has a table, and it says something a reader should look at twice:

```
Start  Length  Slot  Name   Signature
    0       5     0 value   I
    0       5     1 factor   J
```

`factor` is at slot **1**, and its signature is `J` -- the descriptor for `long`. The
instruction that reads it is `lload_1`, which loads slots 1 *and* 2, because a `long`
occupies two slots. That is the reason slot numbers are worth knowing: they are not
"the third variable", they are byte offsets into a frame, and a `long` or a `double`
takes two of them. Get this wrong by hand once and you will not do it twice.

`-g` is not the default. `javac` writes line numbers and the source file name by
default, which is enough for a stack trace, and stops there. So the parameter names you
see in a debugger are a build flag, and a library released without `-g` will show you
`arg0` where its own source says `customer`. When you cannot debug a dependency, this is
usually why.

## The header is a version, and the version is a promise

```sh run-project
@@header@@
```

A class file starts with eight bytes and no instruction: `ca fe ba be`, a minor version,
and a major version. The magic number is a file signature, and the two version numbers
are the whole compatibility story.

The first line of the transcript is the library built for release 21: `00 41` is 65.
The second line is the *same source* compiled with `--release 17`, and it is `00 3d`,
which is 61. One number changed and nothing else did. That number is what an older JVM
reads before it reads anything else, and if it is too high the answer is
`UnsupportedClassVersionError` -- a refusal to load, before a single line of your code
runs, naming two version numbers and no line number.

This is what `--release` is for, and it is not the same as `-source`/`-target`. `--release
17` compiles against the *API of Java 17* as well as emitting a version-61 file, so you
cannot accidentally call a method that was added in 21 and then ship a file that claims
to be 17. `-source 17 -target 17` checks neither. If you are shipping a library, the
`--release` flag is the one that makes the promise true, and it is why the toolchain in
Chapter 38 could build a runtime and hand it a jar without a version argument anywhere.

## A record is a class whose methods are call sites

```sh run-project
@@record@@
```

`Point` is four lines of source and about forty lines of bytecode, and the interesting
part is how little of it javac wrote.

The class header says `extends java.lang.Record`, and the two components are `private
final int` fields. So a record is an ordinary final class with an ordinary superclass --
there is no record *type* in the class file, only a class with a `Record` attribute that
names the components. That attribute is the second section of the transcript, and it is
the only place the component list is written down as a list.

The constructor is where the compact form shows its shape. The validation is at offsets
4 to 21 -- `iflt` for `x < 0`, `ifge` for `y >= 0`, and an `athrow` if either fails --
and the two `putfield` instructions are at 22 to 29, *after* the check. That ordering is
the whole meaning of a compact constructor: the body you wrote runs first, and the field
assignments are appended after it, so a constructor that throws never leaves a
half-built object. It is not a style choice; it is the reason `new Point(-1, 0)` cannot
produce a `Point` with a null-ish state.

`manhattan` is hand-written and looks like hand-written code: two `getfield` and an
`iadd`. But `toString`, `hashCode` and `equals` are three instructions each, and the
instruction is `invokedynamic`:

```
public final java.lang.String toString();
   0: aload_0
   1: invokedynamic #23,  0    // InvokeDynamic #0:toString:(LPoint;)Ljava/lang/String;
   6: areturn
```

The transcript answers "how many call sites are the generated methods" with **3**, and
"what do they delegate to" with `java/lang/runtime/ObjectMethods.bootstrap`. The
arguments it is built from are the class itself, the component names as the string
`x;y`, and one `REF_getField` handle per component. So `toString` is not generated code
at all: it is a call site that will be resolved once, at first use, into a method built
at runtime from the component list.

That is a real design decision with a real cost and a real benefit. The cost is an
indirection and a bootstrap on first use. The benefit is that the semantics of record
equality live in one place in the JDK instead of in a few thousand generated copies, and
they can be fixed without recompiling anything. The same machinery -- `invokedynamic` --
is about to appear in every remaining section of this chapter.

:::pitfall The fifth field you add to a record

Adding a component to a record changes its `equals`, `hashCode` and `toString`, and it
does so *silently*, because you never wrote those methods and there is nothing to
update. A record with an added component stops being equal to the value that was
persisted yesterday, so every map key, every set member and every cache entry built from
the old shape misses. Nothing throws; a lookup just returns nothing.

The reason this is worth naming here rather than in Chapter 16 is that the bytecode shows
you exactly why. The generated methods are built from `x;y` -- a string of component
names -- and one handle per component. Add a field and that string changes, and the
bootstrap builds a different `equals`. **The component list is the identity of the type,
and the compiler is the only one holding it.** If a record crosses a boundary where
identity matters -- a database key, a wire format, a cache -- write the equality down by
hand, or keep the persisted shape in a separate class.

:::

## A sealed switch is a lookup, not a table

```sh run-project
@@sealed@@
```

`Shapes.area` switches over a sealed interface with two permitted records, and the
compiler knows the set of cases is closed. The obvious guess is a `tableswitch`, or at
worst a chain of `instanceof`. It is neither.

The method starts by calling `Objects.requireNonNull` on the argument, and that is not
decoration: a pattern `switch` throws `NullPointerException` on a null selector, and
javac has to insert the check because the switch itself has nowhere to put it. Then
there is one `invokedynamic` that returns an `int` -- the *index* of the case -- and a
`lookupswitch` on that index.

```
 11: invokedynamic #7,  0    // InvokeDynamic #0:typeSwitch:(Ljava/lang/Object;I)I
 16: lookupswitch  { // 2
                0: 54
                1: 66
          default: 44
     }
 44: new  // class java/lang/MatchException
```

The bootstrap is `java/lang/runtime/SwitchBootstraps.typeSwitch`, and its arguments are
the permitted classes: `Shapes$Circle` and `Shapes$Square`. So the dispatch is a runtime
lookup by class, resolved once and cached, and each arm then does its own `checkcast` and
`invokevirtual`.

The `default` arm is the part to notice. It throws `MatchException`, with a null message
and a null cause, and the compiler put it there. A sealed hierarchy cannot have a third
case, so that arm is unreachable -- and it is in the file anyway, because the class file
has no way to express "these are all the cases". **Exhaustiveness is a compile-time
guarantee that the compiler discharges by compiling a runtime failure into the place
where the impossible case would go.** If you ever see a `MatchException` with no message,
something added a permitted subtype without recompiling the switch.

## A lambda is a method, and it is not a class

```sh run-project
@@lambda@@
```

This is the section where the old mental model is most expensive, so it is worth being
blunt: **a lambda is not an anonymous class.** `Lambdas.java` declares three lambdas, the
compiler added three synthetic methods, and the library contains **zero** class files
whose name mentions a lambda. The eleven class files listed are the eight source files
plus the three nested types, and none of them is a lambda.

What the compiler actually did is two things. First, it lifted each lambda body into a
private static method with a generated name:

```
private static int lambda$doubler$0(int);    0: iload_0  1: iconst_2  2: imul  3: ireturn
private static int lambda$addTo$1(int, int); 0: iload_1  1: iload_0  2: iadd  3: ireturn
```

The name is `lambda$<enclosing method>$<counter>`, and the counter is assigned in order,
which is why `doubler` is `$0` and `compose` is `$2`. The bodies are exactly what you
would have written by hand -- `n * 2`, and `n + offset`.

Second, each place the lambda appears became an `invokedynamic` call site whose bootstrap
is `LambdaMetafactory.metafactory`. And now the interesting part, which is what the
capture costs. Compare the three call sites:

```
static Lambdas$Op doubler();          0: invokedynamic #0:apply:()LLambdas$Op;
static Lambdas$Op addTo(int);         0: iload_0
                                      1: invokedynamic #1:apply:(I)LLambdas$Op;
static Lambdas$Op compose(Op, Op);    0: aload_1
                                      1: aload_0
                                      2: invokedynamic #2:apply:(LLambdas$Op;LLambdas$Op;)LLambdas$Op;
```

`doubler` captures nothing, so the call site takes no arguments. `addTo` captures
`offset`, and the captured value is pushed on the stack *before* the call site -- it
becomes an argument to the factory, and then a field of whatever the factory returns.
`compose` captures two values and pushes both.

And there it is: `lambda$addTo$1(int, int)` has **two** parameters, because the captured
`offset` is the *first* one and the lambda's own `n` is the second. Its body is
`iload_1 iload_0 iadd` -- `n + offset`, with the operands in the reverse of the order
they were pushed. A capture is an argument. That single sentence explains the whole
section, including why the next one is a compile error rather than a subtle bug.

## Erasure: the type argument is an attribute

```sh run-project
@@erasure@@
```

`Erased.firstString` takes a `List<String>` and `Erased.firstInteger` takes a
`List<Integer>`. The declarations print with their type arguments, because `javap`
reads the source-level signature when it can. The *descriptors* underneath are
`(Ljava/util/List;)Ljava/lang/String;` and `(Ljava/util/List;)Ljava/lang/Integer;`:
the same parameter, and only the return type differs.

Inside, both call `List.get`, which is declared to return `Object`, and both then
`checkcast` the result back to the type the source claimed. That is erasure in two
instructions: the generic type is a compile-time claim, and the runtime needs a cast to
make it true. `totalLength` shows the same thing in a loop, with the `checkcast` sitting
right after `Iterator.next`.

The second half of the transcript is the part that surprises people. `StringBox extends
Box<String>` and overrides two methods, and its class file contains **four**: the two you
wrote, and two more marked `ACC_PUBLIC, ACC_BRIDGE, ACC_SYNTHETIC`.

```
public void set(java.lang.Object);
   2: checkcast     #15    // class java/lang/String
   5: invokevirtual #22    // Method set:(Ljava/lang/String;)V
```

That is a bridge. Anyone holding a `StringBox` as a raw `Box` calls `set(Object)`,
because that is the erased signature of the method they think they are calling; the
bridge casts and forwards. The bridge has no source-level parameter name -- its
`MethodParameters` entry reads `<no name>` with the `synthetic` flag -- which is why a
stack trace through one is confusing: it points at a line of your source that does not
look like it did anything.

And the last line of the transcript is the one to remember: `Signature: #29 //
LBox<Ljava/lang/String;>;`. The type argument is a *class attribute*, kept for the
compiler and the reflection API and used by neither the verifier nor the linker. **The
generics you wrote are metadata; the class file runs on the erased types.**

## Concatenation is a recipe

```sh run-project
@@concat@@
```

`name + " x" + count` is one expression and compiles to one call site:

```
2: invokedynamic #7,  0    // InvokeDynamic #0:makeConcatWithConstants:(Ljava/lang/String;I)Ljava/lang/String;
```

No `StringBuilder`, no intermediate strings, no `append` chain. The literal parts are
not in the instructions either -- they are a *recipe* in the constant pool, and the
transcript shows it twice: once as a `String` constant and once as the `Utf8` it points
at.

```
#31 = String  #32    // \u0001 x\u0001
#32 = Utf8    \u0001 x\u0001
#33 = String  #34    // \u0001\u0001
#34 = Utf8    \u0001\u0001
```

`\u0001` marks a place where an argument goes. So the first call site is "an argument,
the literal ` x`, and another argument", and the second is "two arguments with nothing
between them" -- which is what `out += name` is, once the compiler has moved the
accumulated value into the argument list.

`many` is the method to read carefully, because it is the classic quadratic string
build with the allocation made visible. The `invokedynamic` is at offset 26 and the
backward `goto 11` is at 35, so the call site is *inside* the loop: one new `String` per
element, every pass. There is also a detail in the loop that only the bytecode shows --
the enhanced `for` over an array does not create an `Iterator`. It compiles to
`arraylength` and `aaload` with an index counter, which is why the enhanced `for` is
free over an array and not free over a `List`.

The count of concat call sites is **2** for two `+` operations in the source. That is the
number to check when you are wondering whether a hot path builds strings: count the call
sites, and look at whether they are inside a loop.

:::scenario The constant that was compiled in

A shared constant is the kind of thing that gets "fixed" in production without a deploy.
A limit lives in one class, several other classes read it, someone changes the number and
recompiles the one class that holds it, and the change appears not to have happened. Here
is the whole experiment, and it is eleven lines of transcript.

The caller reads `Constant.LIMIT`, which is a `static final int`. Work out what its
bytecode can possibly contain, and why recompiling `Constant` alone changes nothing.

```sh run-project
@@scenario@@
```

The first section is the answer. The caller's method is:

```
static int limit();
   0: bipush        10
   2: ireturn
```

There is no `getstatic`. There is no reference to `Constant` anywhere in `UsesConstant`'s
bytecode at all. `10` is a *literal in the instruction stream*, because a `static final
int` initialised with a constant expression is a compile-time constant, and the JVM's
rules say it must be inlined at every use site.

So the second section changes `LIMIT` to 20, recompiles only `Constant`, and runs the
caller: it prints **10**. The class file it is running against says 20. It prints 10
anyway, because it is not reading the class file -- the value was copied into its own
instructions months ago. The third section recompiles the caller too, and only then does
it print 20.

:::solution
1. **Know which fields are compile-time constants.** A `static final` field of a
   primitive type or `String`, initialised with a constant expression, is inlined at
   every use site. The field still exists, and reflection can still read it, but no
   compiled code reads it.
2. **The fix for the runtime is to recompile the callers, not to redeploy the constant.**
   In a single jar this is automatic. Across jars it is not: a caller in another artifact
   keeps the old value until that artifact is rebuilt, which is why a "one-line change"
   in a shared library can require a coordinated release.
3. **If you need a value that can change without a recompile, do not make it a
   constant.** A `static final` that is computed at class-initialisation time -- from a
   system property, a config file, an environment variable -- is read from the field, so
   the `getstatic` is back and the value is whatever the field holds when the class
   loads. The cost is that it is no longer a constant expression, which means it cannot
   be used in a `case` label or an annotation.
4. **The general rule is bigger than constants.** `bipush 10` is a small, harmless
   example of a large idea: **the class file is the contract, and the source is a
   description of how it was produced.** Anything the compiler can decide, it decides,
   and what it decides is what runs. `javap` is how you find out what it decided.

:::

## The toolchain, and what each tool reads

```sh run-project
@@tools@@
```

Seventeen programs ship with a JDK, and the useful way to hold them is by **what each one
reads**, because that determines what each one can tell you. `jdeps` reads bytecode and
reports `tools.jar -> java.base` -- a dependency summary derived from what the artifact
actually calls, not from what its source imports. `jar --list` reads the archive's table
of contents. `javap` without `-c` reads the same file and prints the *public surface*, no
instructions: that is what a caller sees, and it is a different document from the
disassembly.

The module tools are the ones with an opinion. `jar --describe-module` **refuses** this
jar outright:

```
Unable to derive module descriptor for: lib/tools.jar
Point.class found in top-level directory (unnamed package not allowed in module)
```

The classes are in the unnamed package, and the module system has no way to name them, so
it declines rather than guessing. This is the same constraint Chapter 38 met from the
other side: `jlink` links named modules only, and a class in the default package cannot
be in a named module. It is also the reason the earlier chapters of this book put their
classes in packages as soon as the program got big enough to have two of them.

| Tool | Reads | What it is for |
|---|---|---|
| `javac` | source | compiles; the only tool that sees generics or names |
| `java` | a class file | loads, verifies and runs |
| `javap` | a class file | disassembles, without running anything |
| `jar` | a class file | archives, and reads or refuses a module descriptor |
| `jdeps` | a class file | what the artifact needs from the JDK |
| `jlink` | modules | a runtime containing only those |
| `jpackage` | a runtime | a bundle a user can open |
| `jshell` | source | runs a fragment without a file |
| `javadoc` | source | API documentation, and the doclint checks |
| `jcmd` | a *running* JVM | asks it what it is doing right now |
| `jmap`, `jstack`, `jstat` | a running JVM | heap, threads, and counters |
| `jfr` | a running JVM | records what it did, for later |
| `keytool`, `jarsigner` | a keystore | signing, which is a deployment concern |

The right-hand column is the point. `javap` and `javac` are the pair that see the whole
program and know about types; `java` and the JVM tools see erased, running code; and
`jdeps`, `jlink` and `jar` see an artifact. Every "it works in the IDE and not in
production" story is a story about two of those views disagreeing.

## The cast that emitted nothing

@@redundant@@

`(int) value` where `value` is already an `int` is a cast the compiler can prove is a
no-op, and `-Xlint:cast` says so. The reason it is a *warning* rather than silence is
worth checking against the bytecode, because the answer is that there is no cast:
`static int cast(int)` is `iload_0` then `ireturn`, and that is all. Two instructions,
neither of which is a conversion.

Compare with a cast that is not redundant. `(int) value` where `value` is a `long` is
`lload_0`, `l2i`, `ireturn` -- three instructions, and the middle one is the narrowing
conversion that the source asked for. **The redundant cast is a claim in the source that
the class file does not make.** It compiles to nothing, so it protects nothing, and a
reader who believes it is doing work is a reader who has stopped checking.

## The capture that cannot be written back

```java bad
@@capture@@
```

`() -> total++` does not compile, and the error names the reason without explaining it.
The explanation is the lambda section: a capture is an argument to a synthetic static
method, and the synthetic method has its own local slot for it. Writing back to that slot
would write to a copy. There is no reference to the enclosing method's frame in the
class file, and no way to add one, so the compiler refuses at the only moment it can --
before there is a class file to be wrong.

The rule is that a captured local must be *effectively final*: assigned once, never
reassigned. And the fix is the one this book has used throughout -- move the mutable part
into something that can be shared, like an array, a field, or an `AtomicInteger`, and
capture the reference instead of the value. A captured reference is also a copy; it is a
copy of a reference, which is exactly what you want.

## Key takeaways

- A class file has no variables, no expressions and no types: it has local slots, an operand stack, and instructions that move values between them.
- javac does almost no optimisation on purpose. `int sum = a + b; return sum;` stores the sum and loads it straight back, because the JIT is where optimisation belongs.
- Parameter and local names are debug information, written only with `-g`. A dependency built without it shows `arg0` in a stack trace, and that is the whole reason.
- A `long` or a `double` occupies two local slots, so `lload_1` reads slots 1 and 2. Slot numbers are frame offsets, not variable indices.
- The class file's header carries a major version -- 65 for Java 21, 61 for 17 -- and an older JVM refuses to load a newer file before running a single line of it.
- `--release` compiles against the older release's API *and* stamps the older version. `-source`/`-target` only does the second, which is why it makes a promise it cannot keep.
- A record's `toString`, `hashCode` and `equals` are three `invokedynamic` call sites into `ObjectMethods.bootstrap`, built at runtime from the component list. They are not generated code.
- A compact constructor validates before it assigns, because javac appends the field assignments after the body you wrote.
- A `switch` over a sealed type is a runtime lookup by class, plus a `MatchException` arm for the case that cannot happen. Exhaustiveness is compile-time; the runtime failure is how the compiler discharges it.
- A lambda is a private static method named `lambda$<method>$<n>` plus an `invokedynamic` call site. It is not a class, and the build contains no file for it.
- A capture is an argument to that method, which is why it must be effectively final: there is nowhere to write back to.
- Erasure means the type argument survives only as a `Signature` attribute. The parameter descriptor is `Ljava/util/List;` either way, and a `checkcast` restores the type the source claimed.
- Bridge methods exist because of *overriding* a generic method, not because of generics: the erased signature has to stay callable, so the compiler adds a casting forwarder marked `ACC_BRIDGE, ACC_SYNTHETIC`.
- String concatenation is one `invokedynamic` call site with a recipe in the constant pool, and a `+` inside a loop is a call site inside a loop.
- A `static final` primitive or `String` initialised with a constant expression is inlined into every caller. Changing it and recompiling only the declaring class changes nothing.
- `javap` reads a class file, `jdeps` reads an artifact, and the JVM tools read a running process. Most deployment mysteries are two of those three disagreeing.

## Practice

- [ ] Take the `Arithmetic` disassembly and write down, for each method, how many instructions it executes for a specific input. Then check one of them by counting.
- [ ] Compile `Point` with `-g` and with `--release 17`, and find every difference in `javap -v` output. Say which differences are debug information and which are the version.
- [ ] Write a `switch` over an `int` with cases `0` to `3` and another with cases `10`, `1000` and `100000`, and explain the instruction the compiler chose for each in one sentence.
- [ ] Disassemble a `try`/`finally` where the `try` body returns a value, and identify which local slot holds the return value and why.

## Solutions

:::solution Exercise 1
The counts are readable straight off the disassembly, and the interesting one is `sumTo`,
because its cost depends on `n` rather than being fixed. For `sumTo(10)` the loop body
runs ten times, and each pass is the five instructions at 9 to 16 -- `iload_1`, `iload_2`,
`iadd`, `istore_1`, `iinc` -- plus the `goto`. The condition is two instructions. So the
total is a fixed prologue, a fixed epilogue, and about eight instructions per iteration,
and the point of doing this by hand is that it makes "the cost is in the loop" a count
rather than an intuition.
:::

:::solution Exercise 2
`--release 17` changes one number in the header and nothing else, because this source
uses no API that is newer than 17. `-g` adds two attributes per method and no
instructions at all: a `LineNumberTable`, which the default build already has, and a
`LocalVariableTable`, which it does not. The way to tell them apart is that the version
change is a *header* change -- visible in the first eight bytes of the file -- and the
debug change is an *attribute* change, visible only inside a method's record.

```sh run-project
@@sol4@@
```
:::

:::solution Exercise 3
Four consecutive cases compile to a `tableswitch`: a dense range of keys becomes an array
of jump targets indexed by `key - low`, so the cost is one subtraction and one indirect
jump, and the number of cases does not matter. Keys far apart compile to a
`lookupswitch`: a sorted list of key-target pairs searched by binary search, so the cost
is logarithmic and the gaps cost nothing. The compiler picks whichever is cheaper for the
keys you wrote, and you do not get to choose.

```sh run-project
@@sol1@@
```

The third method is the surprise. A `switch` on a `String` is not a switch on strings at
all: it is `hashCode()` into a `lookupswitch`, an `equals()` per candidate to resolve hash
collisions, an index stored in a local, and then a *second* `lookupswitch` on that index.
Two switches and a hash per dispatch, and the reason is that a `String` is not a constant
the verifier can index with -- it is an object, and the only operations available are
`hashCode` and `equals`.
:::

:::solution Exercise 4
The `finally` body is compiled **twice**, once for each way out of the `try`: the normal
path, and the path taken when an exception propagates. The count in the transcript is 2,
and the two copies are the reason `finally` is not a subroutine call -- there is no
`jsr` in modern bytecode, and no return address on the stack.

The return value is the second thing to notice. `return n * 2` is not an `ireturn` where
you wrote it: the value is computed and stored into local slot 1, the `finally` body runs,
and only then does `iload_1` and `ireturn` happen. **The value is stashed, the cleanup
runs, and the return happens last**, which is what makes `finally` able to change or
swallow the result. The exception table is the other half: one entry saying that anything
thrown between offsets 0 and 18 goes to offset 28, where the second copy of the cleanup
lives and rethrows.

```sh run-project
@@sol2@@
```

`Box` on its own is the control for this: its `set` and `get` have the erased descriptors
`(Ljava/lang/Object;)V` and `()Ljava/lang/Object;`, its field is `Ljava/lang/Object;`, and
it has **zero** bridges. `StringBox` has **two**. Generics alone do not produce bridges --
overriding a generic method does, because the erased signature has to remain callable.

```sh run-project
@@sol3@@
```
:::
"""

gen.write(TEMPLATE, BLOCKS)
