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
#include <cstdio>

// A constexpr function may be evaluated at compile time when its arguments are
// constants -- and at run time otherwise. It is a permission, not an obligation.
constexpr int factorial(int n) {
    int result = 1;
    for (int i = 2; i <= n; ++i) {
        result *= i;
    }
    return result;
}

// consteval is the obligation: this function may ONLY be evaluated while the
// file is being compiled, so a runtime argument is not a slow call, it is an
// error.
consteval int square(int n) { return n * n; }

// Where the language demands a constant expression, both of these qualify.
static_assert(factorial(5) == 120, "5! is 120");
static_assert(square(9) == 81, "9 squared is 81");

// And a constant expression can size an array, which is the oldest use of all.
constexpr int table_size = factorial(4);
constexpr int table[table_size] = {};

int main() {
    std::printf("factorial(5) as a constant  = %d\n", factorial(5));

    int n = 6;  // not a constant expression
    std::printf("factorial(6) at run time    = %d\n", factorial(n));

    std::printf("square(9) folded at compile = %d\n", square(9));
    std::printf("table_size                  = %d\n", table_size);
    std::printf("sizeof(table)               = %zu\n", sizeof(table));
    return 0;
}
```

```text
factorial(5) as a constant  = 120
factorial(6) at run time    = 720
square(9) folded at compile = 81
table_size                  = 24
sizeof(table)               = 96
```

The same `factorial` produced `120` for the compiler and `720` for the program.
Nothing was duplicated, and the two cannot drift apart. Where the language
demands a constant — an array bound, a `static_assert`, a template argument — the
compiler evaluates the call; where it does not, the call is ordinary code.

`consteval` is the stronger promise, and it exists to stop a function from being
used at run time at all:

```cpp bad
// A consteval function may only be called during compilation, so passing it a
// value the compiler cannot know is not a warning: the program has no meaning.
consteval int square(int n) { return n * n; }

int main() {
    int n = 9;
    return square(n);
}
```

```text
call to consteval function 'square' is not a constant expression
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
#include <cstddef>
#include <cstdio>
#include <vector>

// `if constexpr` discards the branch it does not take, so the discarded branch
// is never instantiated. That matters when the branch could not compile for
// this type: here, only a type with a `size()` member can use the first branch,
// and the second branch is the only one that would make sense for an `int`.
template <typename T>
std::size_t size_of(const T &value) {
    if constexpr (requires { value.size(); }) {
        return value.size();
    } else {
        return sizeof(value);
    }
}

int main() {
    const int number = 42;
    const double real = 2.5;
    const std::vector<int> values{1, 2, 3};

    std::printf("int     -> %zu\n", size_of(number));
    std::printf("double  -> %zu\n", size_of(real));
    std::printf("vector  -> %zu\n", size_of(values));
    return 0;
}
```

```text
int     -> 4
double  -> 8
vector  -> 3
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
#include <concepts>
#include <cstdio>

// A fold expression replaces the recursive template that used to be needed for
// this: `(numbers + ... + 0)` expands to `n1 + (n2 + (n3 + 0))`, with the `0`
// as the identity for the empty pack.
template <typename... Numbers>
constexpr auto total(Numbers... numbers) {
    return (numbers + ... + 0);
}

template <typename... Numbers>
constexpr auto product(Numbers... numbers) {
    return (numbers * ... * 1);
}

// A fold over a comma operator runs the same action once per element. The
// constraint is here because the body prints with %d, and a fold makes it very
// easy to forget that a template accepts anything.
template <std::integral... Values>
void print_ints(const Values &...values) {
    ((std::printf("%d ", static_cast<int>(values))), ...);
    std::printf("\n");
}

static_assert(total(1, 2, 3, 4) == 10, "the fold sums");
static_assert(product(1, 2, 3, 4) == 24, "and multiplies");
static_assert(total() == 0, "the empty fold takes the identity");
static_assert(product() == 1, "as does this one");

int main() {
    std::printf("total(1,2,3,4)   = %d\n", total(1, 2, 3, 4));
    std::printf("product(1,2,3,4) = %d\n", product(1, 2, 3, 4));
    std::printf("total()          = %d\n", total());
    print_ints(3, 1, 4, 1, 5);
    return 0;
}
```

```text
total(1,2,3,4)   = 10
product(1,2,3,4) = 24
total()          = 0
3 1 4 1 5 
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
#include <cstdio>

// No constraint. The signature accepts anything, so the mistake is found inside
// the body -- and here it is not even an error, because a variadic function
// takes whatever it is given and printf does not check the format string
// against the template's parameter pack.
template <typename... Values>
void print_ints(const Values &...values) {
    ((std::printf("%d ", values)), ...);
    std::printf("\n");
}

int main() {
    print_ints("hello");
    return 0;
}
```

```text
format specifies type 'int' but the argument has type 'const char *'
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
#include <concepts>
#include <cstdio>
#include <string>
#include <vector>

// A concept is a named requirement that the compiler can check. The trailing
// `-> std::convertible_to<T>` is not decoration: it says the result of `a + b`
// must be usable as a `T`, which is what the caller assumes.
template <typename T>
concept Addable = requires(T a, T b) {
    { a + b } -> std::convertible_to<T>;
};

// The concept in the template parameter list.
template <Addable T>
T twice(T value) {
    return value + value;
}

// The same requirement as a requires-clause, which is what you need when the
// constraint depends on more than one parameter.
template <typename T>
    requires std::integral<T>
T triple(T value) {
    return value + value + value;
}

static_assert(Addable<int>);
static_assert(Addable<double>);
static_assert(Addable<std::string>);
static_assert(!Addable<std::vector<int>>);

int main() {
    std::printf("twice(21)                 = %d\n", twice(21));
    std::printf("twice(1.5)                = %.1f\n", twice(1.5));
    std::printf("triple(5)                 = %d\n", triple(5));
    std::printf("twice(std::string(\"ab\"))   = %s\n", twice(std::string("ab")).c_str());
    std::printf("Addable<std::vector<int>> = %s\n",
                Addable<std::vector<int>> ? "yes" : "no");
    return 0;
}
```

```text
twice(21)                 = 42
twice(1.5)                = 3.0
triple(5)                 = 15
twice(std::string("ab"))   = abab
Addable<std::vector<int>> = no
```

`Addable` says two things: that `a + b` exists, and that its result is usable as
a `T`. The second half matters — a type whose `operator+` returns something else
would satisfy a looser concept and then fail inside `twice`, which is precisely
the failure the concept exists to prevent. `Addable<std::vector<int>>` is false
because `std::vector` has no `operator+`, and the `static_assert` that says so is
a claim the compiler checks on every build.

The point of naming the requirement is what the compiler does with the name:

```cpp bad
#include <concepts>
#include <vector>

template <typename T>
concept Addable = requires(T a, T b) {
    { a + b } -> std::convertible_to<T>;
};

template <Addable T>
T twice(T value) {
    return value + value;
}

int main() {
    std::vector<int> values{1, 2, 3};
    return twice(values);
}
```

```text
constraints not satisfied [with T = std::vector<int>]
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
#include <cstdio>
#include <type_traits>
#include <utility>

// The C++11 way of saying "this overload exists only for integral types": the
// requirement is buried in the return type, where it is checked but not read.
template <typename T>
typename std::enable_if<std::is_integral<T>::value, T>::type
halve(T value) {
    return value / 2;
}

// The C++20 way: the same requirement, in the same place a reader looks.
template <typename T>
    requires std::is_integral_v<T>
T halve_v2(T value) {
    return value / 2;
}

// Detection, written once. `void_t` turns "this expression is well formed" into
// a substitution that either succeeds or fails.
template <typename T, typename = void>
struct has_halve : std::false_type {};

template <typename T>
struct has_halve<T, std::void_t<decltype(halve(std::declval<T>()))>> : std::true_type {};

static_assert(has_halve<int>::value, "the enable_if overload exists for int");
static_assert(!has_halve<double>::value, "and does not exist for double");
static_assert(has_halve<long>::value, "or for long");

int main() {
    std::printf("halve(10)    = %d\n", halve(10));
    std::printf("halve_v2(10) = %d\n", halve_v2(10));
    std::printf("halve(10L)   = %ld\n", halve(10L));
    return 0;
}
```

```text
halve(10)    = 5
halve_v2(10) = 5
halve(10L)   = 5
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
cat > wall.cpp <<'EOF'
#include <vector>

// Three layers of template, each calling the next. Only the innermost one is
// actually wrong, and the reader has to find that out from the output.
template <typename T>
T inner(const T &value) {
    return value + value;
}

template <typename T>
T middle(const T &value) {
    return inner(value);
}

template <typename T>
T outer(const T &value) {
    return middle(value);
}

int main() {
    std::vector<int> values{1, 2, 3};
    outer(values);
    return 0;
}
EOF

# The whole output, counted rather than read. A "wall of errors" is almost always
# one error and a long chain of notes explaining where it came from.
out=$(clang++ -std=c++20 -Wall -Wextra -c wall.cpp -o wall.o 2>&1 || true)

echo "lines of output: $(printf '%s\n' "$out" | wc -l | tr -d ' ')"
echo "errors:          $(printf '%s\n' "$out" | grep -c 'error:')"
echo "notes:           $(printf '%s\n' "$out" | grep -c 'note:')"

echo "the first error, with file and column stripped:"
printf '%s\n' "$out" | grep -m1 'error:' | sed 's/.*error: //'
```

```text
lines of output: 58
errors:          1
notes:           18
the first error, with file and column stripped:
invalid operands to binary expression ('const std::vector<int>' and 'const std::vector<int>')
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
#include <cstdio>

// constexpr lets one function serve both purposes: a constant the compiler can
// use, and a call the program can make at run time. Nothing is duplicated, so
// the two cannot drift apart.
constexpr long long fib(int n) {
    long long previous = 0;
    long long current = 1;
    for (int i = 0; i < n; ++i) {
        const long long next = previous + current;
        previous = current;
        current = next;
    }
    return previous;
}

static_assert(fib(0) == 0, "the zeroth is 0");
static_assert(fib(1) == 1, "the first is 1");
static_assert(fib(10) == 55, "the tenth is 55");
static_assert(fib(50) == 12586269025LL, "and the fiftieth is already large");

int main() {
    std::printf("fib(10) = %lld\n", fib(10));
    std::printf("fib(50) = %lld\n", fib(50));
    std::printf("fib(90) = %lld\n", fib(90));
    return 0;
}
```

```text
fib(10) = 55
fib(50) = 12586269025
fib(90) = 2880067194370816120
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
#include <concepts>
#include <cstdio>

// A fold cannot express "max" on its own, because max has no identity for an
// empty pack -- there is no value that leaves every other value unchanged. So
// the first argument seeds the answer and the rest are folded into it, which
// also makes the empty call impossible to write.
template <std::integral First, std::integral... Rest>
constexpr First max_of(First first, Rest... rest) {
    First best = first;
    ((best = best < rest ? rest : best), ...);
    return best;
}

static_assert(max_of(3, 1, 4, 1, 5) == 5, "the largest wins");
static_assert(max_of(7) == 7, "one argument is the answer");
static_assert(max_of(-3, -1, -4) == -1, "and it works below zero");

int main() {
    std::printf("max_of(3,1,4,1,5)  = %d\n", max_of(3, 1, 4, 1, 5));
    std::printf("max_of(7)          = %d\n", max_of(7));
    std::printf("max_of(-3,-1,-4)   = %d\n", max_of(-3, -1, -4));
    std::printf("max_of(1L,9L,5L)   = %ld\n", max_of(1L, 9L, 5L));
    return 0;
}
```

```text
max_of(3,1,4,1,5)  = 5
max_of(7)          = 7
max_of(-3,-1,-4)   = -1
max_of(1L,9L,5L)   = 9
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
#include <concepts>
#include <cstddef>
#include <cstdio>
#include <string>
#include <vector>

// A concept is written in terms of what the code needs, not what the type is.
// This one asks for two things and says nothing about how they are provided.
template <typename T>
concept Countable = requires(const T &value) {
    value.size();
    typename T::value_type;
};

template <Countable T>
std::size_t how_many(const T &value) {
    return value.size();
}

static_assert(Countable<std::string>, "a string knows its size");
static_assert(Countable<std::vector<int>>, "and so does a vector");
static_assert(!Countable<int>, "an int does not");

int main() {
    const std::string greeting = "hello";
    const std::vector<int> numbers{1, 2, 3};

    std::printf("how_many(greeting) = %zu\n", how_many(greeting));
    std::printf("how_many(numbers)  = %zu\n", how_many(numbers));
    std::printf("Countable<int>     = %s\n", Countable<int> ? "yes" : "no");
    return 0;
}
```

```text
how_many(greeting) = 5
how_many(numbers)  = 3
Countable<int>     = no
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
cat > first.cpp <<'EOF'
#include <concepts>

template <typename T>
concept Addable = requires(T a, T b) {
    { a + b } -> std::convertible_to<T>;
};

template <Addable T>
T twice(T value) {
    return value + value;
}

struct Widget {};

int main() {
    Widget widget;
    return twice(widget);
}
EOF

out=$(clang++ -std=c++20 -Wall -Wextra -c first.cpp -o first.o 2>&1 || true)

echo "errors: $(printf '%s\n' "$out" | grep -c 'error:')"
echo "notes:  $(printf '%s\n' "$out" | grep -c 'note:')"

# The requirement the compiler names, which is the line to read first.
echo "the requirement named:"
printf '%s\n' "$out" | grep -m1 'does not satisfy' | sed 's/.*note: //'
```

```text
errors: 1
notes:  3
the requirement named:
because 'Widget' does not satisfy 'Addable'
```

One error and three notes, against the eighteen notes the unconstrained version
produced. The line to read is the one that names the requirement — `because
'Widget' does not satisfy 'Addable'` — because it is the last line in the chain
that is about *your* intent rather than about the compiler's search. Everything
below it explains why the requirement failed, and everything above it is the
compiler saying it looked.

:::
