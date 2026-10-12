---
chapter: 4
part: 1
title: Strings
summary: Treat a JavaScript string as what it actually is — a sequence of UTF-16 code units — so you can count, slice and compare text without splitting a character in half, and know which of the forty string methods you actually need.
minutes: 55
tags: [strings, unicode, utf-16, template-literals, immutability]
---

Text is the one type every program touches and almost every program gets slightly wrong. A JavaScript
string looks like a list of characters and is not: it is a sequence of UTF-16 code units, and `length`
counts those. The difference is invisible until a user pastes an emoji or writes their name in a script
that needs two code units for one letter — and then it appears as corrupted data rather than as an
error. This chapter closes that gap deliberately, and covers the method set you will actually use.

## A string is a sequence of code units

`length` is the first thing anyone reaches for and the first thing that lies.

<<BLOCK:units>>

For `"hello"` the answer is the obvious one, because every ASCII character is one code unit. For `"👍"`
it is `2` — not because the string holds two characters, but because the one character it holds needs two
units. Unicode assigns the emoji code point U+1F44D, which is above U+FFFF, and UTF-16 has no single unit
for anything above U+FFFF. It uses a **surrogate pair**: two units whose values are reserved for exactly
this purpose.

So `length` is a count of code units, `[..."👍"].length` is a count of code points, and `split("")`
returns the two halves of the pair as if they were characters.

The two accessors make the same distinction. `charCodeAt` returns a code *unit*, `codePointAt` reads the
pair and returns the real code point.

<<BLOCK:astral>>

`charCodeAt(0)` gives `d83d` and `charCodeAt(1)` gives `de80` — the two halves. `codePointAt(0)` gives
`1f680`, the actual character. And the loop at the end runs once, because `for..of` iterates code
points. That is the rule to remember: **indexing and `length` work in code units; spreading, `for..of`
and `Array.from` work in code points.** When you want characters, use one of the last three.

## Two spellings of the same character

There is a second trap, and it is not about size at all.

<<BLOCK:normalize>>

`"é"` has two perfectly valid encodings. As a single code point U+00E9 it is one unit; as `"e"` followed
by a combining acute accent U+0301 it is two. They render identically, they have the same meaning, and
`composed === decomposed` is `false`.

`normalize` is the fix, and the rule is to normalise *both* sides before comparing. NFC composes into
the shortest form and NFD decomposes; either works as long as you are consistent, and NFC is the one
most systems expect. This is why a username that "already exists" can slip past a uniqueness check, and
why search that does not normalise misses accented input.

The last line is a related surprise: case conversion is not length-preserving. The German eszett
uppercases into `SS`, two characters for one.

## Strings are immutable

Every method that sounds like it modifies a string returns a new one.

<<BLOCK:immutable>>

`original` is still `hello` on each of the first three lines. `toUpperCase`, `padEnd` and `replace` each
built a new string and left the old one untouched — which is also why `replace` looks like it does
nothing when you forget to keep the result. The fourth line is a different variable: `replaced` was
`heLlo`, and replacing the next `l` gives `heLLo`.

Because a string cannot change, writing into one is not possible either. In strict mode it is an error
rather than a silent no-op:

<<BLOCK:assign>>

`TypeError: Cannot assign to read only property '0' of string 'abc'`. The `"use strict"` at the top
matters: without it the assignment is silently ignored and `s` is still `abc`. ES modules and class
bodies are always strict, so in modern code you get the error — but a plain script does not, and that
difference is worth knowing when you meet code that mysteriously "does not stick".

## Reading one character

Three ways to read a character, with three different edge behaviours.

<<BLOCK:indexing>>

`s[3]` is `undefined` and `s.charAt(3)` is the empty string, so a bracket read and a `charAt` read
disagree about what "nothing there" means. `at()` fixes the more common complaint: it accepts a negative
index counted from the end, so `s.at(-1)` is the last character without the `s.length - 1` dance.

One warning that belongs with this section rather than the last one: indexing returns a **code unit**,
so `rocket[0]` from the previous section is half a character. `at()` has the same problem — it is a
convenience over indexing, not a fix for Unicode.

## Slicing

`slice` and `substring` look interchangeable and are not.

<<BLOCK:slice>>

`slice` counts negative indices from the end, so `s.slice(-2)` is the last two characters. `substring`
clamps a negative index to `0`, so `s.substring(-2)` returns the whole string — a difference that turns
a "last two characters" bug into a "the entire input" bug.

The last line is worse. When the start is after the end, `slice` returns `""` and `substring` silently
**swaps the arguments** and returns the characters in between. Neither is wrong; they are different
functions that happen to share a calling convention. Prefer `slice`, which is also the one that works on
arrays, and treat `substring` as the one you read rather than write.

## Searching

<<BLOCK:search>>

`indexOf` returns a position or `-1`; `includes` returns a boolean; `startsWith` and `endsWith` test the
ends. For "is this substring present", `includes` is the right answer and reads better.

The last two lines are a bug worth recognising on sight. `path.indexOf("admin")` is `-1` because
`"/api/v1/users/42"` does not contain `admin` — and `-1` is truthy, so the branch runs. **Every
`if (str.indexOf(x))` is wrong**; it is true exactly when the substring is missing. Write
`if (str.includes(x))` or compare against `-1` explicitly.

## Padding, repeating and trimming

<<BLOCK:pad>>

`padStart` and `padEnd` fill to a target *length*, not by a number of repetitions, and a string that is
already long enough comes back unchanged — the `"12345"` line. That makes `padStart` the right tool for
zero-padded identifiers and timestamps, where `"7".padStart(3, "0")` gives `"007"`.

`repeat` takes a count, and there are three trims. `trimStart` and `trimEnd` matter when you are
stripping indentation from one side only; `trim` removes whitespace from both, including newlines and
tabs, which is why it is the usual first step for user input.

## Splitting, joining and replacing

<<BLOCK:split>>

`split` does not drop empty fields, so `"a,b,,c".split(",")` has four elements and the third is `""`.
That is usually what you want for CSV-shaped data and occasionally a surprise. Its second argument caps
the number of pieces returned, not their length.

`replace` takes the **first** match only. This is the single most common string bug in JavaScript:
`"a-b-c".replace("-", "+")` gives `"a+b-c"`, and the fix is `replaceAll` or a `/g` regex. Before
`replaceAll` existed the `g` flag was the idiom, and you will still see it in older code.

## Template literals

<<BLOCK:template>>

Backticks interpolate any expression and span lines, which removes the `+`-concatenation and `"\n"`
noise from building messages. The multi-line case shows the one gotcha: the newline after the opening
backtick is part of the string, so a template laid out for readability carries a leading and trailing
newline. `JSON.stringify` is the honest way to look at it.

A **tagged** template is the more interesting half. The tag receives the literal pieces and the
interpolated values as separate arguments, which means the tag can escape the values before joining
them. That separation is the mechanism behind safe SQL and HTML builders: the library knows which parts
were written by the developer and which came from a user, and it can treat them differently. Without
tags, interpolation is just concatenation with better syntax.

## Comparing and sorting

<<BLOCK:compare>>

`<` and `>` compare UTF-16 code units. For ASCII that is not alphabetical order: `"Z" < "a"` is `true`,
because `Z` is code unit 90 and `a` is 97. Capital letters sort before lowercase ones, always.

`localeCompare` compares the way a reader would, and it returns a negative number, zero or a positive
number — the contract `sort` wants. The last two lines show why this matters for data rather than
theory: the default sort puts `"100"` before `"9"`, because it compares text. A numeric collation sorts
them as numbers, which is almost always what a table of counts wants.

## What the checker knows about a string

TypeScript's `string` is JavaScript's `string`, and the checker's knowledge stops at the same place.

<<BLOCK:typed_index>>

Indexing a string can be `undefined`, because the string might be empty — `"".at(0)` and `"".charCodeAt(0)`
have no sensible answer either. `--noUncheckedIndexedAccess` makes the checker say so instead of
assuming every index holds a character, which is the flag that catches the largest class of real
JavaScript bugs. The fix is to narrow: check the value, or use `?? ""`, or handle the empty case
explicitly.

What the checker *is* good at is the wrong kind of value.

<<BLOCK:typed_method>>

`toFixed` is a number method and `raw` is a string, so the program cannot run. Note the diagnostic code:
it is `TS2551`, not the `TS2339` you get for a property that does not exist at all. The difference is
that `String.prototype.fixed` exists — a legacy HTML method — so the compiler has a suggestion to offer.
Two different codes for what feels like the same mistake, and the message tells you which one you hit.

The division of labour is now familiar. The checker catches the wrong kind of value; it cannot catch a
`slice` that split a surrogate pair, because the result is still a perfectly good `string`. That is what
the rest of this chapter is for.

:::scenario The preview that ended in half a character
A messaging service stores a 40-character preview beside every notification. The obvious
implementation takes the first 40 characters with `slice(0, 40)`.

<<BLOCK:truncate>>

The message is 54 code units long. The preview is 40, as asked. The trouble is the last one: it is
`d83d`, the high half of the emoji's surrogate pair, with nothing following it. The preview is no longer
valid text — `isWellFormed()` is `false`, `JSON.stringify` has to escape the orphan as `\ud83d`, and
encoding it to UTF-8 substitutes three bytes of U+FFFD. In a browser it renders as `�`; in a database
that rejects invalid UTF-8 it is a write error; in a log it is a mystery.

Nothing threw. `slice` did exactly what it promises, on the unit it was told to count.

:::solution
Count code points, not code units. Spreading gives an array of code points, and slicing that array
cannot land in the middle of a character.

<<BLOCK:fix>>

The preview is now 42 code units — the emoji survived whole, and the ellipsis is appended after the
slice rather than counted inside it. `isWellFormed()` is `true` and the UTF-8 encoding is 46 bytes of
valid text.

Two refinements worth knowing about. Truncating on code points is right for emoji but still wrong for a
combining accent, which is its own code point; if the text can contain those, `Intl.Segmenter` with
`granularity: "grapheme"` is the correct tool and is built into Node. And the ellipsis is appended
*after* the slice, so the result is one character longer than `limit`; if `limit` has to be a hard cap
on the result, reserve room for the ellipsis before slicing.
:::

:::pitfall Counting characters with `.length`, and iterating with `split("")`
Both mistakes come from the same wrong model, and both are silent.

<<BLOCK:reverse>>

The first line spreads the string, so it reverses code points and the emoji survives. The second splits
on code units, reverses the four halves, and rejoins them — which swaps the two halves of the pair and
leaves two orphaned surrogates. `JSON.stringify` shows the damage as `"b\udc4d\ud83da"`.

The counting version is the same bug in a different costume. A `maxlength="20"` check implemented as
`name.length <= 20` accepts 10 emoji where the user meant to allow 20 characters, and rejects 20
accented characters when the accent is stored as its own code point — the same text passes or fails
depending on how the input method encoded it. If you mean characters, count code points:
`[...name].length`. If you mean graphemes — what a reader would call a character, accents included —
reach for `Intl.Segmenter`.

And note that reversing by code point is not enough for accented text either: the accent is its own code
point, so reversing `"cafe\u0301"` moves it to the front and puts it on the wrong letter. The exercise
below prints the code points so you can see it happen.
:::

## Key takeaways

- **A string is a sequence of UTF-16 code units.** `length` counts those, not characters, so `"👍".length`
  is `2` while `[..."👍"].length` is `1`.
- **Indexing and `length` work in code units; spreading, `for..of` and `Array.from` work in code
  points.** Use the second group whenever you mean characters.
- **One character can have two encodings.** `"é"` as U+00E9 is not `===` to `"e"` plus U+0301;
  `normalize("NFC")` both sides before comparing.
- **Strings are immutable.** Every method returns a new string, and `s[0] = "X"` throws in strict mode
  but is silently ignored in a plain script.
- **`slice` counts negative indices from the end and returns `""` for a reversed range; `substring`
  clamps negatives to `0` and swaps the arguments.** Prefer `slice`.
- **`replace` replaces only the first match.** Use `replaceAll` or a `/g` regex.
- **`if (str.indexOf(x))` is always a bug** — `-1` is truthy, so the branch runs when the substring is
  missing. Use `includes`.
- **`<` compares code units, so capitals sort before lowercase and `"100" < "9"`.** Use `localeCompare`,
  with `{ numeric: true }` for numbers held as text.

## Practice

- [ ] Predict, before running anything: `"👍".length`, `[..."👍"].length`, `"é" === "e\u0301"`,
  `"Z" < "a"`, and `["10", "9", "100"].sort()`. Then check which predictions were wrong.
- [ ] Write `charCount(text)` and `byteLength(text)` and compare all three numbers — `length`, code
  points, UTF-8 bytes — for `"hello"`, `"héllo"` and `"hello👍"`. Say in one sentence when you would
  want each.
- [ ] Write `reverse(text)` that does not split characters, and show what it does to `"cafe\u0301"`.
  Explain why the result is still wrong even though no surrogate was split.
- [ ] Explain why `if (path.indexOf("/admin"))` runs when the path contains no `admin`, and write the
  same test correctly in two ways.
- [ ] Write `fold(text)` that compares two strings case-insensitively and ignoring accent encoding, and
  show one pair that still does not match afterwards.
- [ ] A field stores at most 40 characters. Write `truncate(text, limit)` that counts code points, never
  splits a character, and appends an ellipsis — then work out how many characters the result actually
  occupies and decide whether that is acceptable.

## Solutions

:::solution Exercise 1
Three of the five surprise people: `length` is `2` where the character count is `1`, the two spellings
of `"é"` are not equal, and the sort is in code-unit order.

<<BLOCK:sol1>>

`"Z" < "a"` is `true` because `Z` is code unit 90 and `a` is 97 — every capital sorts before every
lowercase letter. And `[ '10', '100', '9' ]` is the sort result, not the input: as text, `"100"` comes
before `"9"`.
:::

:::solution Exercise 2
Three numbers, and they only agree for ASCII.

<<BLOCK:sol2>>

`"héllo"` is 5 code units, 5 code points and 6 bytes, because the é is one unit stored as two UTF-8
bytes. `"hello👍"` is 7, 6 and 9 — the emoji costs two units, one code point and four bytes. `length` is
what a fixed-width buffer or a `maxlength` attribute cares about; code points are what a reader calls
characters; bytes are what storage and network limits are measured in.
:::

:::solution Exercise 3
Spread, reverse the array, join. No surrogate is split.

<<BLOCK:sol3>>

The last two lines are the point. `"cafe\u0301"` is five code points — `c`, `a`, `f`, `e`, and the
accent U+0301 — and reversing them puts the accent first, where it attaches to nothing and renders as a
stray mark. A surrogate pair cannot be split by code-point arithmetic, but a combining mark can still be
separated from its base letter. Grapheme clusters are the level at which a human would call this one
character, and `Intl.Segmenter` is the API that knows about them.
:::

:::solution Exercise 4
`indexOf` returns `-1` for a missing substring, and `-1` is truthy, so the branch runs exactly when the
test should fail.

<<BLOCK:sol4>>

`path.indexOf("/admin")` is `-1`, and `Boolean(-1)` is `true`. The two correct forms are
`path.includes("/admin")`, which reads best, and `path.indexOf("/admin") >= 0`, which is what you write
if you need the position anyway. The same trap applies to `search`, which also returns `-1` on failure.
:::

:::solution Exercise 5
Normalise, fold case, compare — in that order.

<<BLOCK:sol5>>

`fold("CAFÉ")` and `fold("cafe\u0301")` are equal because NFC first composes the accent into U+00E9 and
then `toLowerCase` gives the same result from both spellings. The eszett is the case that does not fold:
`"ß".toLowerCase()` is `"ß"`, so `"Straße"` and `"Strasse"` stay different — while `toUpperCase` would
have expanded it into `SS`, which is why uppercase and lowercase comparisons do not always agree.
Locale-aware folding has its own rules, and this is where `localeCompare` earns its keep.
:::

:::solution Exercise 6
Count code points, slice the array, append the ellipsis after.

The result of the scenario's `truncate(message, 40)` is 42 code units: 39 `a`s, the emoji (2 units, 1
code point) and the ellipsis. So the function honoured "40 characters" and returned 42 units — the right
trade, because the alternative is 40 units of corrupted text.

What it cannot do is promise a unit count. If the storage column is a fixed 40 units, the budget has to
leave room for the ellipsis, and since a single code point can cost two units the result's length
depends on the content — 40 code points of ASCII is 40 units, and 40 code points of emoji is 80. So
`limit` counts code points, the caller checks the encoded length afterwards if the column is fixed, and
the function returns `text` unchanged when it already fits. Chapter 5 turns to truthiness and equality,
where `-1` being truthy is one case among many.
:::
