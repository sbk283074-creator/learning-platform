---
chapter: 56
part: 7
title: Compile-time Programming and Metaprogramming
summary: Move work from run time to compile time with constexpr and consteval, choose a branch while compiling with if constexpr, replace recursive variadic templates with fold expressions, state requirements as concepts the compiler can name, understand what requires replaced SFINAE with, and read a 58-line error wall as one error and eighteen notes.
minutes: 85
tags: [constexpr, consteval, if-constexpr, variadic-templates, fold-expressions, concepts, requires, sfinae, enable-if, metaprogramming]
std: c++20
---

Every template in this book so far has been a way to write one function for many
types. This chapter is about the other thing templates are: a language that runs
while your program is being compiled. That language has variables (`constexpr`),
functions (`consteval`), conditionals (`if constexpr`), loops of a sort (folds),
and an interface with the compiler itself (`static_assert` and concepts). The
payoff is real — a table computed once instead of filled in at startup, an error
that names the requirement instead of the line that broke it — and so is the
cost, which is an error message that arrives at the call site and describes a
failure somewhere inside your own template. Both halves are worth knowing, and
the second half is the one that wastes afternoons.

## `constexpr` is a permission, `consteval` is an obligation

A `constexpr` function can be evaluated while compiling *or* while running. That
is the whole of the rule, and it is the reason `constexpr` appears in two places
that look unrelated — as the size of an array and as the body of a function
called at run time:

```cpp run
@@CONSTEXPR@@
```

```text
@@CONSTEXPR_OUT@@
```

The same `factorial` produced `120` for the compiler and `720` for the program.
Nothing was duplicated, and the two cannot drift apart. Where the language
demands a constant — an array bound, a `static_assert`, a template argument — the
compiler evaluates the call; where it does not, the call is ordinary code.

`consteval` is the stronger promise, and it exists to stop a function from being
used at run time at all:

```cpp bad
@@CONSTEVAL_BAD@@
```

```text
@@CONSTEVAL_BAD_ERR@@
```

The error is not "this call is slow" — it is that the program has no meaning,
because `square` promised to be a compile-time function and `n` is a value only
the running program knows. Use `consteval` when the result must be a constant,
such as when it feeds a template argument, and `constexpr` when either would do.

## Choosing a branch while compiling

`if constexpr` is a branch the compiler takes once and discards the other half
of — so the discarded branch is never *instantiated*, which is what makes it
useful rather than merely tidy. A branch that could not compile for this type is
not a problem, because it is never turned into code:

```cpp run
@@IFCONSTEXPR@@
```

```text
@@IFCONSTEXPR_OUT@@
```

`size_of` returns 4 for an `int` and 8 for a `double` — the `sizeof` branch — and
3 for a `std::vector<int>` — the `size()` branch. Neither branch is valid for
both kinds of type, and the function compiles for all three because the branch
that would not compile is discarded before it is checked. The `requires {
value.size(); }` in the condition is a concept written inline; the next section
gives it a name.

Note that the discarded branch must still be *parseable* and must not depend on
anything invalid outside a template parameter. `if constexpr` in a function that
is not a template is an ordinary `if` with a warning attached, because there is
nothing to depend on and so nothing to discard.

## Variadic templates and fold expressions

A variadic template takes any number of arguments. Before C++17, combining them
meant recursion: a function that handled one argument and called itself with the
rest, plus a base case to stop. A **fold expression** is the same thing written
in one line, with the pattern repeated by the compiler:

```cpp run
@@FOLD@@
```

```text
@@FOLD_OUT@@
```

`(numbers + ... + 0)` is a fold over `+` with `0` as the seed, so an empty pack
gives `0` and a single argument gives that argument. `(numbers * ... * 1)` is the
same with a different identity — `1`, because that is what multiplication leaves
unchanged. The `print_ints` function uses the other form: a fold over the *comma*
operator, which runs the same statement once per element and is how a parameter
pack becomes a sequence of actions. The `static_assert`s pin the identities,
including for the empty call, which is exactly where a hand-written recursion
used to crash.

:::pitfall A template with no constraint accepts everything
The `print_ints` above carries `std::integral...` on its parameter pack. Remove
it and the signature still accepts a string — the body is where the mistake
lands, and because `printf` takes whatever it is given, the compiler cannot
refuse it:

```cpp warn
@@UNCONSTRAINED@@
```

```text
@@UNCONSTRAINED_WARN@@
```

That is a warning and a compiled object file. The constraint is not decoration
on a template: it is the difference between "this call is wrong" at the call
site and a `%d` reading a `const char *` at run time.

:::

## Concepts: requirements the compiler can name

A **concept** is a named requirement. It is written as a `requires` expression
whose body is never evaluated — every line in it only has to be *well formed*,
which is how a concept tests a type without needing an instance of it:

```cpp run
@@CONCEPTS@@
```

```text
@@CONCEPTS_OUT@@
```

`Addable` says two things: that `a + b` exists, and that its result is usable as
a `T`. The second half matters — a type whose `operator+` returns something else
would satisfy a looser concept and then fail inside `twice`, which is precisely
the failure the concept exists to prevent. `Addable<std::vector<int>>` is false
because `std::vector` has no `operator+`, and the `static_assert` that says so is
a claim the compiler checks on every build.

The point of naming the requirement is what the compiler does with the name:

```cpp bad
@@CONCEPT_BAD@@
```

```text
@@CONCEPT_BAD_ERR@@
```

Read the notes rather than the error. The first line says no overload matched;
the notes then walk down the requirement — the template was ignored because the
constraints were not satisfied, `std::vector<int>` does not satisfy `Addable`,
and `a + b` would be invalid because `std::vector` has no `operator+`. Every step
is a line *you wrote*. Compare that with the same mistake against an unconstrained
template, where the compiler can only show you the body and hope.

## SFINAE, and what `requires` replaced

Before concepts, "this overload exists only for some types" was expressed by
making the requirement part of the *substitution*: if the expression in the
signature is not valid, the overload is removed from the candidate set instead of
being an error. That mechanism is called SFINAE — substitution failure is not an
error — and the tool was `std::enable_if`:

```cpp run
@@SFINAE@@
```

```text
@@SFINAE_OUT@@
```

`halve` exists for `int` and `long` and does not exist for `double`, which is
what `has_halve` detects and the `static_assert`s record. The mechanism still
works and you will meet it in older code. What it is bad at is being *read*: the
requirement is a type expression in the return type, the error names the
substitution rather than the requirement, and the two overloads of a pair are
written in a shape that has nothing to do with what they do.

The `requires` clause says the same thing where a reader looks. Both forms are in
the listing above and both give 5, which is the useful fact: adopting concepts
does not change what your code does, only how the compiler explains it when it
cannot.

## Reading the error wall

A failing template can print dozens of lines. Almost always it is one error and
a long chain of notes explaining how the compiler got there, and the first thing
to do is count rather than read:

```sh run
@@ERRORWALL@@
```

```text
@@ERRORWALL_OUT@@
```

Fifty-eight lines, one error, eighteen notes. The chain of `note:` lines is the
compiler showing its work — each instantiation that led to the failure, from
`main` down to `inner` — and the actual complaint is the single `error:` line,
which says that `+` is invalid for two `const std::vector<int>`. The technique
generalises: count the errors, read the first one, and treat the notes as the
path rather than as separate problems. A constrained template shortens that path,
because the compiler can stop at the requirement instead of walking into the
body.

:::scenario The template that works until someone passes a string
A colleague writes a small logging helper as a variadic template — `log_values(a,
b, c)` — and it works for every call in the codebase, because every call passes
numbers. Six months later a new call site passes a `std::string`, the program
compiles with a warning nobody reads, and the log line is garbage. The reviewer
who looks at the helper sees a correct-looking template with a correct-looking
`printf` inside it.

:::solution
Add the constraint the helper always had implicitly: `template <std::integral...
Values>` for the numeric version, and a separate overload for strings rather than
one template that pretends to handle both. The rule worth taking away is that a
template's parameter list is an interface, and an unconstrained one advertises
that it accepts everything — so a call site that passes the wrong thing is
accepted rather than rejected. Where the requirement is real, name it: a concept
turns the six-month-later call site into an error at the line that made the
mistake, with the requirement spelled out in the message.
:::

## Key takeaways

- **`constexpr` means "may be evaluated at compile time"**, not "is". The same
  function serves both, which is why it is used for array bounds and for ordinary
  calls.
- **`consteval` means "must be evaluated at compile time"**, and a runtime
  argument is an error rather than a slow call.
- **`if constexpr` discards the branch it does not take, so that branch is never
  instantiated** — which is what lets one function hold two branches that are
  each invalid for the other's type.
- **A fold expression replaces the recursive variadic template.** The seed is the
  identity for the operator, which is what makes the empty pack well defined.
- **A concept is a named, checkable requirement**, and its body is only required
  to be well formed, never evaluated.
- **Name the requirement and the error names it too.** A constrained template
  reports the requirement; an unconstrained one reports a line inside your body.
- **SFINAE still works and `requires` reads better.** Adopting concepts changes
  the diagnostics, not the behaviour.
- **An error wall is one error and many notes.** Count them before reading them.

## Practice

- [ ] Write a `constexpr` Fibonacci function, assert three values of it with
      `static_assert`, and print two of them. Explain why one function can do
      both jobs.
- [ ] Write a variadic `max_of` using a fold. Explain why the first argument has
      to be a separate parameter rather than part of the pack.
- [ ] Write a concept that requires a type to have both `size()` and a
      `value_type`, then use `static_assert` to show it is satisfied by
      `std::string` and `std::vector<int>` and not by `int`.
- [ ] Make a template fail its constraint deliberately, count the errors and the
      notes in the output, and quote the line that names the requirement.

## Solutions

:::solution Exercise 1

One function, two jobs, and the `static_assert`s are what make the compile-time
half a checked claim rather than a comment:

```cpp run
@@FIB@@
```

```text
@@FIB_OUT@@
```

`fib(50)` is `12586269025`, which the compiler computed while checking the
`static_assert` and which the program also prints. Nothing tells the compiler
which one to do: the rule is that a call appearing where a constant is required
is evaluated at compile time, and a call anywhere else is not. `fib(90)` is
`2880067194370816120`, which is still inside a `long long` — worth checking,
because the next few values are not.

:::

:::solution Exercise 2

`max` has no identity element, so there is no seed that works for an empty pack.
Making the first argument a separate parameter means the pack may be empty, and
the function is still well defined:

```cpp run
@@MAXOF@@
```

```text
@@MAXOF_OUT@@
```

The constraint is `std::integral` on both the first parameter and the pack, so
`max_of("a", "b")` is rejected at the call rather than compared as pointers. Note
that `max_of(7)` compiles and returns 7: with the first argument outside the
pack, `((...), ...)` folds over an empty pack and does nothing, which is exactly
the behaviour wanted here.

:::

:::solution Exercise 3

The concept asks for two things and says nothing about how they are provided,
which is what makes it usable for both a string and a vector:

```cpp run
@@COUNTABLE@@
```

```text
@@COUNTABLE_OUT@@
```

`Countable<int>` is false because an `int` has no member `size()` and no member
type `value_type`. Both requirements live inside the `requires` expression, which
means neither is ever evaluated — they are only checked for being well formed,
which is how a concept can talk about a type it has no instance of.

:::

:::solution Exercise 4

The same failure as the error-wall listing, with a type the compiler can name
instead of a `+` it has to explain:

```sh run
@@WALL_FIRST@@
```

```text
@@WALL_FIRST_OUT@@
```

One error and three notes, against the eighteen notes the unconstrained version
produced. The line to read is the one that names the requirement — `because
'Widget' does not satisfy 'Addable'` — because it is the last line in the chain
that is about *your* intent rather than about the compiler's search. Everything
below it explains why the requirement failed, and everything above it is the
compiler saying it looked.

:::
