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

```js run
// A JavaScript string is a sequence of UTF-16 code units. `length` counts
// those -- not characters, and not Unicode code points.
const ascii = "hello";
const emoji = "👍";

console.log(ascii.length);
console.log(emoji.length);

// The emoji is one character to you and one code point to Unicode. It is
// two code units, because its code point is above U+FFFF.
console.log(emoji.codePointAt(0) > 0xffff);
console.log([...emoji].length);

// So `length` is the wrong number for a character counter, and `split("")`
// is the wrong way to walk a string.
console.log(emoji.split("").length);
```

```text
5
2
true
1
2
```

For `"hello"` the answer is the obvious one, because every ASCII character is one code unit. For `"👍"`
it is `2` — not because the string holds two characters, but because the one character it holds needs two
units. Unicode assigns the emoji code point U+1F44D, which is above U+FFFF, and UTF-16 has no single unit
for anything above U+FFFF. It uses a **surrogate pair**: two units whose values are reserved for exactly
this purpose.

So `length` is a count of code units, `[..."👍"].length` is a count of code points, and `split("")`
returns the two halves of the pair as if they were characters.

The two accessors make the same distinction. `charCodeAt` returns a code *unit*, `codePointAt` reads the
pair and returns the real code point.

```js run
const rocket = "🚀";

// Indexing and charCodeAt read code units, so the "first character" is
// really the first half of one.
console.log(rocket.length);
console.log(rocket.charCodeAt(0).toString(16));
console.log(rocket.charCodeAt(1).toString(16));

// codePointAt reads the pair and returns the real code point.
console.log(rocket.codePointAt(0).toString(16));

// Spreading and for..of iterate code points, not code units.
console.log([...rocket].length);

let count = 0;
for (const ch of rocket) {
  count += 1;
  console.log(ch === rocket, ch.codePointAt(0).toString(16));
}
console.log(count);
```

```text
2
d83d
de80
1f680
1
true 1f680
1
```

`charCodeAt(0)` gives `d83d` and `charCodeAt(1)` gives `de80` — the two halves. `codePointAt(0)` gives
`1f680`, the actual character. And the loop at the end runs once, because `for..of` iterates code
points. That is the rule to remember: **indexing and `length` work in code units; spreading, `for..of`
and `Array.from` work in code points.** When you want characters, use one of the last three.

## Two spellings of the same character

There is a second trap, and it is not about size at all.

```js run
// "é" can be written two ways: one code point (U+00E9), or "e" followed by
// a combining acute accent (U+0301). They look identical and are not equal.
const composed = "\u00e9";
const decomposed = "e\u0301";

console.log(composed.length, decomposed.length);
console.log(composed === decomposed);

// normalize() puts both into the same form, and then they are equal.
// NFC composes, NFD decomposes; the rule is to normalise both sides.
console.log(composed.normalize("NFC") === decomposed.normalize("NFC"));
console.log(decomposed.normalize("NFC").length);
console.log(composed.normalize("NFD").length);

// Case conversion is not length-preserving either: the German eszett
// uppercases into two characters.
console.log("ß".toUpperCase(), "ß".toUpperCase().length);
```

```text
1 2
false
true
1
2
SS 2
```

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

```js run
// Strings are immutable. Every method that looks like it changes one
// returns a new string and leaves the original alone.
const original = "hello";
const upper = original.toUpperCase();

console.log(original, upper);

// Padding, replacing and slicing all behave the same way.
const padded = original.padEnd(8, "!");
console.log(original, padded);

const replaced = original.replace("l", "L");
console.log(original, replaced);

// replace() takes the first match only, so a second call moves on.
console.log(replaced.replace("l", "L"));
```

```text
hello HELLO
hello hello!!!
hello heLlo
heLLo
```

`original` is still `hello` on each of the first three lines. `toUpperCase`, `padEnd` and `replace` each
built a new string and left the old one untouched — which is also why `replace` looks like it does
nothing when you forget to keep the result. The fourth line is a different variable: `replaced` was
`heLlo`, and replacing the next `l` gives `heLLo`.

Because a string cannot change, writing into one is not possible either. In strict mode it is an error
rather than a silent no-op:

```js bad
"use strict";

// A string is immutable, and in strict mode an attempt to write through an
// index is an error rather than a silent no-op.
const s = "abc";
s[0] = "X";
console.log(s);
```

```text
TypeError: Cannot assign to read only property '0' of string 'abc'
```

`TypeError: Cannot assign to read only property '0' of string 'abc'`. The `"use strict"` at the top
matters: without it the assignment is silently ignored and `s` is still `abc`. ES modules and class
bodies are always strict, so in modern code you get the error — but a plain script does not, and that
difference is worth knowing when you meet code that mysteriously "does not stick".

## Reading one character

Three ways to read a character, with three different edge behaviours.

```js run
const s = "abc";

// Three ways to read a character, with three different edge behaviours.
console.log(s[0], s[3]);
console.log(s.charAt(0), JSON.stringify(s.charAt(3)));
console.log(s.at(0), s.at(-1), s.at(3));

// Bracket notation and charAt() cannot count from the end. at() can.
console.log(s[s.length - 1], s.at(-1));
```

```text
a undefined
a ""
a c undefined
c c
```

`s[3]` is `undefined` and `s.charAt(3)` is the empty string, so a bracket read and a `charAt` read
disagree about what "nothing there" means. `at()` fixes the more common complaint: it accepts a negative
index counted from the end, so `s.at(-1)` is the last character without the `s.length - 1` dance.

One warning that belongs with this section rather than the last one: indexing returns a **code unit**,
so `rocket[0]` from the previous section is half a character. `at()` has the same problem — it is a
convenience over indexing, not a fix for Unicode.

## Slicing

`slice` and `substring` look interchangeable and are not.

```js run
const s = "abcdef";

// slice() accepts negative indices, counted from the end.
console.log(s.slice(2), s.slice(2, 4), s.slice(-2));

// substring() does not: a negative index is clamped to 0.
console.log(s.substring(2), s.substring(2, 4), s.substring(-2));

// And when the arguments are the wrong way round the two disagree
// completely: slice returns nothing, substring swaps them.
console.log(JSON.stringify(s.slice(4, 2)), JSON.stringify(s.substring(4, 2)));
```

```text
cdef cd ef
cdef cd abcdef
"" "cd"
```

`slice` counts negative indices from the end, so `s.slice(-2)` is the last two characters. `substring`
clamps a negative index to `0`, so `s.substring(-2)` returns the whole string — a difference that turns
a "last two characters" bug into a "the entire input" bug.

The last line is worse. When the start is after the end, `slice` returns `""` and `substring` silently
**swaps the arguments** and returns the characters in between. Neither is wrong; they are different
functions that happen to share a calling convention. Prefer `slice`, which is also the one that works on
arrays, and treat `substring` as the one you read rather than write.

## Searching

```js run
const path = "/api/v1/users/42";

// Position, presence, and the two ends.
console.log(path.indexOf("v1"), path.indexOf("v2"));
console.log(path.includes("users"), path.includes("admin"));
console.log(path.startsWith("/api"), path.endsWith("42"));

// lastIndexOf searches backwards from the end.
console.log(path.lastIndexOf("/"));

// A missing substring gives -1, which is truthy -- so this branch runs.
console.log(path.indexOf("admin"), Boolean(path.indexOf("admin")));
if (path.indexOf("admin")) console.log("this runs, and it should not");
```

```text
5 -1
true false
true true
13
-1 true
this runs, and it should not
```

`indexOf` returns a position or `-1`; `includes` returns a boolean; `startsWith` and `endsWith` test the
ends. For "is this substring present", `includes` is the right answer and reads better.

The last two lines are a bug worth recognising on sight. `path.indexOf("admin")` is `-1` because
`"/api/v1/users/42"` does not contain `admin` — and `-1` is truthy, so the branch runs. **Every
`if (str.indexOf(x))` is wrong**; it is true exactly when the substring is missing. Write
`if (str.includes(x))` or compare against `-1` explicitly.

## Padding, repeating and trimming

```js run
// padStart and padEnd fill to a target length. A string that is already
// long enough is returned unchanged.
console.log("7".padStart(3, "0"));
console.log("42".padStart(5, "0"));
console.log("42".padEnd(5, "."));
console.log("12345".padStart(3, "0"));

// repeat, and the three trims.
console.log("ab".repeat(3));
console.log(JSON.stringify("  hi  ".trim()));
console.log(JSON.stringify("  hi  ".trimStart()), JSON.stringify("  hi  ".trimEnd()));
```

```text
007
00042
42...
12345
ababab
"hi"
"hi  " "  hi"
```

`padStart` and `padEnd` fill to a target *length*, not by a number of repetitions, and a string that is
already long enough comes back unchanged — the `"12345"` line. That makes `padStart` the right tool for
zero-padded identifiers and timestamps, where `"7".padStart(3, "0")` gives `"007"`.

`repeat` takes a count, and there are three trims. `trimStart` and `trimEnd` matter when you are
stripping indentation from one side only; `trim` removes whitespace from both, including newlines and
tabs, which is why it is the usual first step for user input.

## Splitting, joining and replacing

```js run
// split and join are inverses for a simple separator. Note the empty
// string between the two commas -- split does not drop empty fields.
console.log("a,b,,c".split(","));
console.log("a,b,,c".split(",").join("|"));

// A second argument caps the number of pieces, not the length.
console.log("a,b,,c".split(",", 2));

// replace() takes a string or a regex and replaces the FIRST match.
// replaceAll() replaces every one, and a /g regex does the same.
console.log("a-b-c".replace("-", "+"));
console.log("a-b-c".replaceAll("-", "+"));
console.log("a1b2".replace(/\d/g, "#"));
```

```text
[ 'a', 'b', '', 'c' ]
a|b||c
[ 'a', 'b' ]
a+b-c
a+b+c
a#b#
```

`split` does not drop empty fields, so `"a,b,,c".split(",")` has four elements and the third is `""`.
That is usually what you want for CSV-shaped data and occasionally a surprise. Its second argument caps
the number of pieces returned, not their length.

`replace` takes the **first** match only. This is the single most common string bug in JavaScript:
`"a-b-c".replace("-", "+")` gives `"a+b-c"`, and the fix is `replaceAll` or a `/g` regex. Before
`replaceAll` existed the `g` flag was the idiom, and you will still see it in older code.

## Template literals

```js run
const name = "Ada";
const n = 3;

// A template literal interpolates any expression and can span lines.
const greeting = `Hello, ${name}. You have ${n * 2} messages.`;
console.log(greeting);

const report = `
name: ${name}
count: ${n}
`;
console.log(JSON.stringify(report));

// A tagged template receives the literal parts and the values separately.
// That split is how a library escapes or formats interpolated input,
// and it is what makes template tags safe for SQL and HTML.
function tag(strings, ...values) {
  return strings
    .map((part, i) => (i < values.length ? part + `<${values[i]}>` : part))
    .join("");
}
console.log(tag`Hello, ${name}. You have ${n * 2} messages.`);
```

```text
Hello, Ada. You have 6 messages.
"\nname: Ada\ncount: 3\n"
Hello, <Ada>. You have <6> messages.
```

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

```js run
// < and > compare UTF-16 code units, which is not alphabetical order for
// anything outside ASCII: every capital sorts before every lowercase.
console.log("Z" < "a");
console.log("apple" < "banana");
console.log("apple" < "Apple");

// localeCompare compares the way a reader would.
console.log("apple".localeCompare("banana", "en"));
console.log("Z".localeCompare("a", "en"));

// The default sort uses code-unit order, so it is wrong for numbers held
// as text. A numeric collation is the fix.
console.log(["10", "9", "100"].sort());
console.log(["10", "9", "100"].sort((a, b) => a.localeCompare(b, "en", { numeric: true })));
```

```text
true
true
false
-1
1
[ '10', '100', '9' ]
[ '9', '10', '100' ]
```

`<` and `>` compare UTF-16 code units. For ASCII that is not alphabetical order: `"Z" < "a"` is `true`,
because `Z` is code unit 90 and `a` is 97. Capital letters sort before lowercase ones, always.

`localeCompare` compares the way a reader would, and it returns a negative number, zero or a positive
number — the contract `sort` wants. The last two lines show why this matters for data rather than
theory: the default sort puts `"100"` before `"9"`, because it compares text. A numeric collation sorts
them as numbers, which is almost always what a table of counts wants.

## What the checker knows about a string

TypeScript's `string` is JavaScript's `string`, and the checker's knowledge stops at the same place.

```ts bad
// Indexing a string can be undefined, because the string might be empty.
// --noUncheckedIndexedAccess makes the checker say so instead of assuming
// that every index holds a character.
const s: string = "abc";
const c: string = s[0];
console.log(c);
```

```text
Main.ts(5,7): error TS2322: Type 'string | undefined' is not assignable to type 'string'.
  Type 'undefined' is not assignable to type 'string'.
```

Indexing a string can be `undefined`, because the string might be empty — `"".at(0)` and `"".charCodeAt(0)`
have no sensible answer either. `--noUncheckedIndexedAccess` makes the checker say so instead of
assuming every index holds a character, which is the flag that catches the largest class of real
JavaScript bugs. The fix is to narrow: check the value, or use `?? ""`, or handle the empty case
explicitly.

What the checker *is* good at is the wrong kind of value.

```ts bad
// Types catch the wrong kind of value. This is a number method on a string,
// and the checker names the mistake before the program runs.
const raw: string = "42";
console.log(raw.toFixed(2));
```

```text
Main.ts(4,17): error TS2551: Property 'toFixed' does not exist on type 'string'. Did you mean 'fixed'?
```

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

```js run
// A notification preview is capped at 40 characters before it is stored.
const message = "a".repeat(39) + "👍" + " and the rest";
const preview = message.slice(0, 40);

console.log(message.length);
console.log(preview.length);

// The last code unit is a high surrogate with no partner. It is not a
// character, and the string is not valid text any more.
console.log(preview.charCodeAt(39).toString(16));
console.log(preview.isWellFormed());
console.log(JSON.stringify(preview));

// Encoding it to UTF-8 replaces the orphan with three bytes of U+FFFD.
console.log(Buffer.from(preview, "utf8").length);
```

```text
54
40
d83d
false
"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa\ud83d"
42
```

The message is 54 code units long. The preview is 40, as asked. The trouble is the last one: it is
`d83d`, the high half of the emoji's surrogate pair, with nothing following it. The preview is no longer
valid text — `isWellFormed()` is `false`, `JSON.stringify` has to escape the orphan as `\ud83d`, and
encoding it to UTF-8 substitutes three bytes of U+FFFD. In a browser it renders as `�`; in a database
that rejects invalid UTF-8 it is a write error; in a log it is a mystery.

Nothing threw. `slice` did exactly what it promises, on the unit it was told to count.

:::solution
Count code points, not code units. Spreading gives an array of code points, and slicing that array
cannot land in the middle of a character.

```js run
// Count code points, not code units. Spreading gives an array of code
// points, and slicing that array cannot split a character in half.
const message = "a".repeat(39) + "👍" + " and the rest";

function truncate(text, limit) {
  const points = [...text];
  if (points.length <= limit) return text;
  return points.slice(0, limit).join("") + "…";
}

const preview = truncate(message, 40);

console.log(preview.length);
console.log(preview.isWellFormed());
console.log(JSON.stringify(preview));
console.log(Buffer.from(preview, "utf8").length);
```

```text
42
true
"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa👍…"
46
```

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

```js run
// The classic "reverse a string" one-liner splits on code units.
const s = "a👍b";

// Spreading gives code points, so the emoji survives.
console.log([...s].reverse().join(""));

// split("") gives code units, so the two halves are swapped and the result
// is two lone surrogates that no longer form a character.
console.log(JSON.stringify(s.split("").reverse().join("")));
```

```text
b👍a
"b\udc4d\ud83da"
```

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

```js run
// Exercise 1: five expressions, predicted first and then measured.
console.log("👍".length);
console.log([..."👍"].length);
console.log("é" === "e\u0301");
console.log("Z" < "a");
console.log(["10", "9", "100"].sort());
```

```text
2
1
false
true
[ '10', '100', '9' ]
```

`"Z" < "a"` is `true` because `Z` is code unit 90 and `a` is 97 — every capital sorts before every
lowercase letter. And `[ '10', '100', '9' ]` is the sort result, not the input: as text, `"100"` comes
before `"9"`.
:::

:::solution Exercise 2
Three numbers, and they only agree for ASCII.

```js run
// Exercise 2: code points against UTF-8 bytes. Three different numbers for
// the same string, and only one of them is what you usually want.
function charCount(text) {
  return [...text].length;
}
function byteLength(text) {
  return Buffer.byteLength(text, "utf8");
}

for (const s of ["hello", "héllo", "hello👍"]) {
  console.log(JSON.stringify(s), s.length, charCount(s), byteLength(s));
}
```

```text
"hello" 5 5 5
"héllo" 5 5 6
"hello👍" 7 6 9
```

`"héllo"` is 5 code units, 5 code points and 6 bytes, because the é is one unit stored as two UTF-8
bytes. `"hello👍"` is 7, 6 and 9 — the emoji costs two units, one code point and four bytes. `length` is
what a fixed-width buffer or a `maxlength` attribute cares about; code points are what a reader calls
characters; bytes are what storage and network limits are measured in.
:::

:::solution Exercise 3
Spread, reverse the array, join. No surrogate is split.

```js run
// Exercise 3: reverse without splitting characters.
function reverse(text) {
  return [...text].reverse().join("");
}

console.log(reverse("hello"));
console.log(reverse("a👍b"));

// Code points are not graphemes. A combining accent is its own code point,
// so reversing by code point moves it to the front of the word and the
// accent lands on the wrong letter. Printed as code points, because the
// broken form is hard to see in a terminal.
const accented = "cafe\u0301";
const hex = (t) => [...t].map((c) => c.codePointAt(0).toString(16)).join(" ");

console.log(hex(accented));
console.log(hex(reverse(accented)));
```

```text
olleh
b👍a
63 61 66 65 301
301 65 66 61 63
```

The last two lines are the point. `"cafe\u0301"` is five code points — `c`, `a`, `f`, `e`, and the
accent U+0301 — and reversing them puts the accent first, where it attaches to nothing and renders as a
stray mark. A surrogate pair cannot be split by code-point arithmetic, but a combining mark can still be
separated from its base letter. Grapheme clusters are the level at which a human would call this one
character, and `Intl.Segmenter` is the API that knows about them.
:::

:::solution Exercise 4
`indexOf` returns `-1` for a missing substring, and `-1` is truthy, so the branch runs exactly when the
test should fail.

```js run
// Exercise 4: the indexOf-in-an-if bug. A missing substring gives -1, and
// -1 is truthy, so the test passes exactly when it should fail.
const path = "/api/v1/users";

console.log(path.indexOf("/admin"), Boolean(path.indexOf("/admin")));

if (path.indexOf("/admin")) console.log("this runs, and it should not");

// Both of these are correct.
if (path.includes("/admin")) console.log("this does not run");
if (path.indexOf("/admin") >= 0) console.log("neither does this");
```

```text
-1 true
this runs, and it should not
```

`path.indexOf("/admin")` is `-1`, and `Boolean(-1)` is `true`. The two correct forms are
`path.includes("/admin")`, which reads best, and `path.indexOf("/admin") >= 0`, which is what you write
if you need the position anyway. The same trap applies to `search`, which also returns `-1` on failure.
:::

:::solution Exercise 5
Normalise, fold case, compare — in that order.

```js run
// Exercise 5: case- and accent-insensitive comparison. Normalise first,
// then fold case, then compare.
function fold(text) {
  return text.normalize("NFC").toLowerCase();
}

console.log(fold("Café") === fold("café"));
console.log(fold("CAFÉ") === fold("cafe\u0301"));

// Not everything folds. The eszett lowercases to itself, so "Straße" and
// "Strasse" stay different -- while toUpperCase() would have expanded it.
console.log(fold("Straße") === fold("strasse"));
console.log("Straße".toUpperCase());
```

```text
true
true
false
STRASSE
```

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
