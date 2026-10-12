---
chapter: 3
part: 1
title: Numbers
summary: Read a number in JavaScript as what it actually is — a 64-bit double — so you can predict why 0.1 + 0.2 is not 0.3, which integers silently round, when BigInt is the right tool, and how NaN defeats the equality test you just wrote.
minutes: 55
tags: [numbers, ieee754, bigint, nan, parsing]
---

Every number in JavaScript is a 64-bit floating-point value, and there is exactly one type for
all of them. That single decision explains a set of behaviours that otherwise look like defects: the
sum of two tenths is not three tenths, the integer 9007199254740993 does not exist, and `NaN` is not
equal to itself. None of these is a bug you can report — they are the arithmetic you are actually
using. Getting the model right costs one chapter and saves an afternoon.

## One type, and it is a double

Start with the fact that removes the most confusion: there is no integer type to convert to.

<<BLOCK:onetype>>

All four literals report `number`, including `1e100`. Division is never integer division, so `7 / 2` is
`3.5` and `6 / 2` is `3` — the same type in both cases.

`Number.isInteger(42.0)` is `true` for the same reason. `42.0` and `42` are not two values that happen
to compare equal; they are one value written two ways, so "is this an integer" is a question about the
*value* and not its type.

The last line is the doorway to everything below. `2 ** 53` is `9007199254740992`, but
`Number.MAX_SAFE_INTEGER` is one less, because the fraction field has 52 bits.

## Why `0.1 + 0.2` is not `0.3`

A double is three fields: one sign bit, eleven exponent bits and fifty-two fraction bits. The fraction
is a sum of negative powers of two, so a number whose denominator is a power of two is stored exactly,
and a number whose denominator has any other prime factor is not. Ten is `2 × 5`, so one tenth cannot
be written as a finite binary fraction — exactly as one third cannot be written as a finite decimal
fraction. What you get is the nearest double.

<<BLOCK:binary>>

`0.1 + 0.2` prints `0.30000000000000004`, and the comparison against `0.3` is `false`. The `toFixed(20)`
lines are the microscope: they print the stored double to more digits than the shortest round-trip form
shows, so you can see the error sitting in the last places. `0.1` is a hair above one tenth, `0.3` is a
hair below three tenths, and two errors in the same direction do not cancel.

The last line is the control. `0.5 + 0.25` is exactly `0.75`, because both denominators are powers of
two. Floating-point is not unreliable; it is exact on a set of values that is dense in some places and
sparse in others.

## Comparing floats

If `===` is the wrong question, the right one is "are these closer together than the noise floor".

<<BLOCK:epsilon>>

The difference is about `5.55e-17`, and `Number.EPSILON` is about `2.22e-16`, so the tolerance test
succeeds. `Number.EPSILON` is the gap between `1` and the next double up. The last two lines show it
working: adding a full epsilon to `1` changes the value, and adding half of one does not.

:::warning A scaled epsilon, not a constant one
`Math.abs(a - b) < Number.EPSILON` is only correct when `a` and `b` are near 1, because epsilon is a
*relative* gap. Near a million the absolute noise is around `1e-10`, and a constant epsilon would call
two different numbers equal. Scale it: `Math.abs(a - b) <= Number.EPSILON * Math.max(Math.abs(a),
Math.abs(b))`. And for money, skip the tolerance and use integers, as the scenario below does.
:::

TypeScript does not rescue you here, and it is worth being precise about why, because "use TypeScript
and stop worrying about this" is a common and wrong belief.

<<BLOCK:typed>>

Both sides are `number`. The checker catches a value of the wrong *kind* — a string where a number
belongs — and does that well. A wrong *representation* of the right kind is invisible to it, because at
the level of types nothing is wrong. Types eliminate one class of bug; this chapter's runtime model
eliminates another.

## The integers that do not fit

With 52 fraction bits you get 53 bits of integer precision, and that is the whole budget.

<<BLOCK:safe>>

`Number.MAX_SAFE_INTEGER` is `2^53 - 1`, the largest integer `n` such that every integer up to `n` is
representable and `n + 1` is distinct from `n`. Past it the spacing between representable values
exceeds one, so consecutive integers collide.

The middle three lines are the collision. `MAX_SAFE_INTEGER + 1` and `MAX_SAFE_INTEGER + 2` are the same
number, and they compare equal. Nothing overflowed and nothing threw; each addition rounded to the
nearest representable value, which was the one it already had.

The last pair is worse, because it does not look like arithmetic at all. The literal
`9007199254740993` is read by the parser, rounded, and stored as `9007199254740992`. A number that is
wrong on the line it was written on is hard to see in review.

`Number.isSafeInteger` is the guard: `true` only for integers inside the dense range, and therefore the
right assertion before you handle an identifier, a microsecond timestamp, or a counter that could grow.

## BigInt, when the integers really do not fit

`BigInt` is arbitrary-precision integer arithmetic. It is a distinct type with its own arithmetic, not
a bigger double.

<<BLOCK:bigint>>

Write a literal with a trailing `n`, or call `BigInt(...)`. `9007199254740993n` holds all sixteen
digits, `2n ** 128n` is exact, and `console.log` prints the `n` suffix so you can tell the two types
apart in output. Comparison against a `number` works, because comparing cannot lose information.

The last two lines are the important pair. `BigInt(9007199254740992) + 1n` is exactly
`9007199254740993n`, so the arithmetic is recoverable — but `Number(huge)` is `9007199254740992`,
because converting back re-applies the rounding. BigInt does not make `number` bigger; it gives you
somewhere else to do the arithmetic.

## `BigInt` and `number` do not mix

Here is a mistake you will make within the first hour of using BigInt.

<<BLOCK:mixing>>

Node refuses at runtime, with `TypeError: Cannot mix BigInt and other types, use explicit conversions`.
The refusal is deliberate. Either implicit direction would be wrong in some case: converting `number`
to `BigInt` silently truncates a fraction, and converting `BigInt` to `number` silently rounds above
`2^53`. Rather than pick one, the language makes you write `BigInt(x)` or `Number(x)` and take
responsibility for the loss.

In TypeScript, the same one-line mistake never reaches runtime.

<<BLOCK:typed_bad>>

The message names the *literal* types, `'1n'` and `'1'`, because TypeScript narrowed the operands
before looking at the operator. `tsc` exits non-zero and prints nothing else. This is the pairing the
whole book is built on: the runtime tells you what went wrong on the line that ran, and the checker
tells you before the program starts.

## `NaN`, and the equality test that cannot work

`NaN` is a value of type `number` meaning "this arithmetic had no numeric answer". It is produced by
`0 / 0`, by `Math.sqrt(-1)`, and by any failed string-to-number conversion.

<<BLOCK:nan>>

`typeof NaN` is `"number"`, which surprises people until they read `NaN` as "not a number" the *value*
rather than the *type*. It is what arithmetic returns when it cannot return a number, and it needs a
type.

`NaN === NaN` is `false`, as IEEE 754 requires. `Object.is` is the same-value test and reports `true`.
The consequence for collections is the next line: `indexOf` uses `===`, so it cannot find a `NaN` and
returns `-1`, while `includes` uses same-value semantics and finds it.

Then the two functions that look interchangeable and are not. `Number.isNaN` asks "is this the NaN
value" and answers `false` for `"hello"`. The global `isNaN` asks "does this coerce to NaN" and answers
`true`, because `Number("hello")` is `NaN`. Use `Number.isNaN`.

## Infinity, and the two zeros

<<BLOCK:zeros>>

`1 / 0` is `Infinity` rather than an error, because IEEE 754 defines it that way. `0 / 0` is `NaN`, and
`Infinity - Infinity` is `NaN` too — infinities do not cancel into a number. `Number.isFinite` is the
test for "an ordinary value", and it is `false` for both infinities and for `NaN`.

There are two zeros, and `===` cannot see the difference. `0 === -0` is `true`, but `Object.is(0, -0)`
is `false`, and `1 / -0` is `-Infinity`. The sixth line shows where negative zero comes from:
`-1 * 0` and `Math.round(-0.5)` both produce it. It is almost always harmless, and worth knowing about
for the day it is not.

## Reading numbers out of text

<<BLOCK:parsing>>

`Number` converts the *whole* string or fails. It trims whitespace, so `Number("  42  ")` is `42`, and
it returns `NaN` for `Number("42px")`. `Number("")` and `Number(" ")` are both `0` — a special case
worth remembering, because an empty form field is a likely input.

`parseInt` and `parseFloat` read as far as they can and then stop, so a valid prefix is enough. That is
what you want when you are reading `12px` out of a stylesheet, and exactly wrong when you are validating
user input, because `"42abc"` passes.

The radix argument is not optional in careful code. `parseInt("08")` happens to be `8` in modern
engines, but `parseInt("08", 8)` is `0` — it parses the leading `0`, then stops at `8`, which is not an
octal digit. A leading `0x` still means hexadecimal without a radix. Passing the radix every time
removes a rule you would otherwise have to remember.

Numbers convert the other way too, and the radix argument works there as well.

<<BLOCK:radix>>

`toString(radix)` covers bases 2 to 36, and `(0.5).toString(2)` is `"0.1"` — the binary fraction you
would write by hand. Round-tripping through base 36 is how short URL-safe identifiers are usually
generated.

The last three lines show two separate things. At `1e21` and above, printing switches to exponential
form — that part is only formatting. But `123456789012345678901234567890` is also far above `2^53`, so
the stored double has genuinely been rounded to `1.2345678901234568e+29`, and `toFixed(0)` does not
expand it back into the digits you wrote. Exponential output is a hint that a value is large, not proof
that it survived intact.

:::scenario The invoice that was one cent short
A metered service bills by usage: 1,000 units at $0.008575 each. The exact line total is $8.575, and
the company's rule is to round half-up, so the customer should be charged 858 cents. The code does the
obvious thing — holds the rate as a floating-point dollar amount, multiplies, and converts to cents
with `Math.round(total * 100)`.

<<BLOCK:drift>>

`lineTotal` prints as `8.575` and is not `8.575`. Multiply by 100 and the error surfaces:
`857.4999999999999`, which rounds to `857`. The customer is undercharged by a cent on every invoice at
this rate. The second half of the output is the same disease in a smaller dose — adding a cent ten
times gives `0.09999999999999999`, so the accumulated total is not even equal to a tenth of a dollar.

Nothing here is exotic. The rate came from a pricing table, the arithmetic is two operations, and the
bug is a systematic one-cent error that a reconciliation report finds months later.

:::solution
Stop doing arithmetic in dollars. Pick the smallest unit you will ever need and hold every value as a
whole number of it — here, micro-dollars — then convert once, at the boundary, with an explicit
rounding rule.

<<BLOCK:money>>

Every value in the pipeline is an integer, so there is nothing to round until the single division at the
end, and `Math.floor((totalMicros + 5000) / 10000)` is half-up written in integers: add half a unit
before truncating. The result is `858` cents, `$8.58`, and the same for every run on every machine.

The choice of unit is the design decision: pick the one that makes the *smallest* quantity in your
domain an integer, and never mix units in one expression. Cents suffice for retail; fractional-cent
rates need micro-dollars.
:::

:::pitfall Three rounding functions that do not do what the name says
`toFixed` looks like the money tool and is not one.

<<BLOCK:rounding>>

`(1.005).toFixed(2)` returns `"1.00"`, not `"1.01"`. The reason is the same binary error as everywhere
else: `1.005` is stored a hair *below* 1.005, so rounding to two places rounds down. The second line
shows the stored value at full precision. `toFixed` rounds the double you have, never the decimal you
wrote — which is why it is the wrong tool for prices, where the decimal you wrote is the number that
matters.

It also returns a `string`. `typeof (1.5).toFixed(0)` is `"string"`, so `total.toFixed(2) + tax` is
string concatenation and the `+` will not warn you.

`Math.round` is asymmetric: it breaks ties toward positive infinity, so `Math.round(2.5)` is `3` and
`Math.round(-2.5)` is `-2`. A refund and a charge of the same magnitude can round opposite ways, which
is how a ledger stops balancing.

And `parseInt` takes a string, so a number argument is stringified first. Below `1e-6` that string is in
exponential form, so `parseInt(0.0000005)` reads `"5e-7"`, parses the `5`, and stops at the `e`. The
answer is `5`. `parseInt` is for strings; use `Math.trunc` or `Math.floor` for numbers.
:::

## Key takeaways

- **There is one number type**, a 64-bit IEEE 754 double. Integers and floats are the same type, so
  there is nothing to convert between and no integer division.
- **A fraction with a power-of-two denominator is exact; anything else is the nearest double.**
  `0.1 + 0.2` is `0.30000000000000004` and never equal to `0.3`.
- **Compare floats with a scaled tolerance**, not `===` — and for money, do not use floats at all.
- **Integers are exact only up to `Number.MAX_SAFE_INTEGER`** (`2^53 - 1`). Past it,
  `MAX_SAFE_INTEGER + 1 === MAX_SAFE_INTEGER + 2`, and a too-large literal is silently rounded.
  `Number.isSafeInteger` is the guard.
- **`BigInt` is a separate type**, not a wider double. It does not mix with `number` implicitly:
  `1n + 1` throws at runtime and is rejected by `tsc` before that.
- **`NaN !== NaN`.** Use `Object.is` for same-value equality and `Number.isNaN` — never the global
  `isNaN` — to test for it.
- **`Number()` converts the whole string or fails; `parseInt` accepts a prefix.** Always pass the
  radix to `parseInt`.
- **`toFixed` rounds the stored double, returns a string, and prints exponential form at `1e21`.**
  `Math.round` breaks ties toward `+Infinity`, so it is not symmetric about zero.

## Practice

- [ ] Predict, before running anything, what these print: `0.1 + 0.2`, `0.1 + 0.2 === 0.3`,
  `Number.MAX_SAFE_INTEGER + 1 === Number.MAX_SAFE_INTEGER + 2`, `Number.isNaN("hello")` beside
  `isNaN("hello")`, and `0.1 + 0.7`. Then check which predictions were wrong.
- [ ] Write `roundTo(value, places)` and test it on `1.005`, `2.675`, `0.1 + 0.2` and `1.0049` at two
  places. Say in one sentence what the helper does *not* fix.
- [ ] Show that `9007199254740993` and `9007199254740993n` are different numbers. Prove it with an
  equality test, and show what `Number(bigint)` and `BigInt(number)` each do to the value.
- [ ] Write `parseMoney(text)` that turns `"19.99"`, `"4.9"`, `"25"` and `"-0.05"` into whole cents
  without doing floating-point arithmetic on the value, and sum the first three.
- [ ] Find a value for which `Number.isNaN` and the global `isNaN` disagree. Print both results and
  explain which one you would ship.
- [ ] Without running it first, work out how many cents 1,000 units at $0.008575 comes to under a
  half-up rule, and then explain in three sentences why the naive `Math.round(total * 100)` version
  gets it wrong.

## Solutions

:::solution Exercise 1
The last four are the ones that catch people: the safe-integer collision is `true` rather than a
larger number, the two `NaN` tests disagree, and `0.1 + 0.7` misses its target as well.

<<BLOCK:sol1>>

`0.1 + 0.7` is `0.7999999999999999`, so the error does not require three terms or a loop. Note that
`Number.isNaN("hello")` is `false` while `isNaN("hello")` is `true` — the first asks whether the value
*is* `NaN`, the second whether it *coerces* to `NaN`.
:::

:::solution Exercise 2
Nudge toward the nearest representable value before rounding, so a value stored a hair below a half
rounds the way the decimal you wrote would.

<<BLOCK:sol2>>

`1.005` and `2.675` both round up now, which they did not before. What it does not fix is scale:
`Number.EPSILON` is the right nudge near 1 and far too small near a million, where the absolute gap
between doubles is larger. It is a patch over a representation choice; the honest fix for money is the
integer pipeline above.
:::

:::solution Exercise 3
The literal is rounded on the way in; the BigInt is not.

<<BLOCK:sol3>>

`9007199254740993` is stored as `9007199254740992`, so `BigInt(asNumber)` cannot recover the digit —
the information was gone before the conversion. `Number(asBigInt)` rounds again on the way out, and
`Number.isSafeInteger` is `false` on both sides of the round trip. The two types are not two views of
one value; they hold different values.
:::

:::solution Exercise 4
Split the string and build the integer from its parts. No floating-point value is ever constructed.

<<BLOCK:sol4>>

The regex captures the sign, the whole part and up to two fractional digits, and `padEnd(2, "0")`
turns `"9"` into `"90"` — so `"4.9"` is 490 cents rather than 49 or 4900. `"25"` has no fractional
group, and the default `""` handles that. `"-0.05"` is `-5`. The three prices sum to `4998`, and every
intermediate value was an integer, so there was nothing to round.
:::

:::solution Exercise 5
They disagree whenever the value is not a number to begin with, because only the global coerces.

<<BLOCK:sol5>>

`Number.isNaN` is `true` for exactly one row — the `NaN` itself. The global is `true` for `"hello"`,
`""` and `undefined` too, because `Number("")` and `Number(undefined)` are both `NaN`. Ship
`Number.isNaN`. And `null` is the trap in the other direction: `Number(null)` is `0`, so the global
reports `false` for a value that is not a number at all.
:::

:::solution Exercise 6
858 cents.

The exact product is $8.575, and half-up sends the half-cent up. The naive version fails because
`0.008575` is stored slightly below the decimal, and multiplying by 1,000 scales that error rather than
cancelling it: the product is `857.4999999999999`, below the half-cent boundary, so `Math.round` goes
down instead of up. Holding the rate in micro-dollars fixes it — `Math.floor((totalMicros + 5000) /
10000)` is `858`. Chapter 4 turns to text, where "what is actually stored" has a different answer.
:::
