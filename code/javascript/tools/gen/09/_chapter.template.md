---
chapter: 9
part: 1
title: Objects
summary: Learn object literals and the shorthand, how key lookup walks the prototype chain, destructuring with defaults and rest, the real order of Object.keys, how shallow freeze is, and the merge that polluted every object in the process.
minutes: 60
tags: [objects, destructuring, prototype-chain, freeze, prototype-pollution]
---

An object in JavaScript is a map with a prototype attached, and almost every surprise in this chapter
comes from the second half of that sentence. A lookup is not a search of the object you wrote — it is
a walk up a chain. `Object.keys` does not return what you inserted. `delete` can report success and
change nothing. And a merge that copies keys blindly can write to `Object.prototype` and change every
object in the process, which is the bug this chapter ends on.

## Object literals

<<BLOCK:literal>>

Shorthand is the first thing worth knowing: `{ name, age }` is `{ name: name, age: age }`, and a
computed key `[key]: value` evaluates an expression to produce the key name. The output line shows all
four features at once, and the last two keys — `is_role` and `role` — came from the same variable used
in two different ways.

The second group is a real difference between the three method spellings from chapter 7. `obj.a` and
`obj.b` have a `prototype` property, because a shorthand method and a function expression are
constructible functions. `obj.c`, an arrow, reports `undefined` for `typeof obj.c.prototype` — an
arrow is not constructible at all. If a method might be `new`ed, it cannot be an arrow.

The third group is the one that causes bugs. Spread copies **own enumerable properties, one level
deep**, so `copy.nested === base.nested` is `true` and writing through the copy changes the original:
`base.nested.deep` becomes `false`. The last group shows that `structuredClone` is the real answer
when you need depth — and that spread's other two rules are the ordinary ones: later keys win, and
inherited keys are ignored entirely, which is why `{ ...Object.create({ inherited: 1 }), own: 2 }` has
only `own`.

## Reading a key

<<BLOCK:access>>

Dot access is for a name you know; brackets are for anything else, including a computed key. `obj[3]`
and `obj[1 + 2]` are the same lookup, because the key `3` was stored as the string `"3"` — every
object key is a string (or a symbol), and the number is converted.

The second group is the difference between "absent" and "unreachable". `obj.missing` is `undefined`
rather than an error, and `obj.a?.b` is also `undefined` because the optional chain short-circuits.
But `obj.missing.b` throws `TypeError: Cannot read properties of undefined (reading 'b')` — the chain
only saves you where you wrote the `?.`. This is the single most common runtime error in JavaScript,
and the fix is either optional chaining or a default, chosen deliberately rather than sprinkled.

The third group is the question that decides whether a lookup is safe. `"a" in obj` and
`"toString" in obj` are both `true`, because `in` walks the prototype chain and every object inherits
`toString`. `Object.hasOwn(obj, "a")` is `true` and `Object.hasOwn(obj, "toString")` is `false`,
because `hasOwn` asks only about the object itself. Chapter 6's dispatch table was exactly this
mistake: `COMMANDS[key]` is an `in`-style lookup, and it found `constructor`.

The last two groups are `delete`, which has a surprising amount of nuance. `delete obj.a` returns
`true` and the key is gone from `Object.keys(obj)`, which now reports only `["3","two words"]` — note
that the integer-like key comes first, which is the next section. And `delete child.inherited` also
returns `true`, while `child.inherited` is still `1` afterwards. `delete` reports success for a
property it did not remove, because the property was never on `child` in the first place. A `true`
return from `delete` means "the property is not there now", not "I removed it".

## Destructuring

<<BLOCK:destructure>>

Renaming is `{ age: years }` — read it as "the `age` property, into a variable called `years`". A
default is `= "n/a"` and fires on `undefined`, which is chapter 7's rule for parameters, and it is the
same rule because a destructuring pattern is a parameter list in disguise.

The second and third groups are the two traps. A nested pattern like `{ address: { city } }` requires
`address` to exist; the version with a whole-object default, `{ phone: { number } = { number: "none" } }`,
gives `"none"` because the default applies to `phone`, not to `number`. And `{ nickname = "anon" }`
against `{ nickname: null }` gives `null` — a default does not fire for `null`, only for `undefined`.
If `null` should also fall back, the default cannot express it and you need `??` in the body.

Rest is the fourth group: `{ name: renamed, ...rest }` collects everything not named, and `rest` is a
*new* object — but a shallow one, so `rest.address` is still the same object as `person.address`.
Destructuring copies references, exactly like spread.

The last groups are the array form, which works by position rather than by name. A hole in the pattern
skips a position, `...tail` collects the remainder, and `[x, y] = [y, x]` is the swap idiom — which
works because the right-hand array is built completely before the assignment happens. And the final
function shows the pattern being used as a signature: `greet()` with no arguments works because the
whole parameter has a `= {}` default, giving `undefined (?)` rather than a `TypeError`.

## Key order, and the three views

<<BLOCK:entries>>

`Object.keys(obj)` reports `["1","2","b","a"]` for an object written as `{ b: 2, a: 1, 2: "two", 1: "one" }`.
That is not insertion order. The rule has two halves: **integer-like keys come first, in ascending
numeric order**, and everything else keeps insertion order. So `"1"` and `"2"` sort numerically to the
front, and `"b"` and `"a"` follow in the order they were written.

The second group is the other half, and the last line of it is the detail worth keeping: after
re-assigning `m.z`, the order is unchanged, because assigning to an existing key does not move it.
Only a *new* key appends. Deleting and re-adding a key moves it to the end, which is a good reason
never to rely on key order for anything that matters.

A `Map` has none of this. The fourth group shows `[...map.keys()]` reporting `["b","a",2,1]` — pure
insertion order, for every key type — and, more importantly, `map.get(1)` and `map.get("1")` returning
different things, because a `Map` key can be a number and an object key cannot. That is the difference
between "a mapping" and "a record with string keys", and it is worth choosing deliberately.

`Object.fromEntries` is the inverse of `Object.entries`, and it accepts anything iterable of pairs —
including a `Map`, which is the last group. `entries` → transform → `fromEntries` is the round trip
for "change every value in an object", and it is how you write that operation without mutating the
original.

## A config loader with a key it never expected

:::scenario The setting that changed every object in the process

A configuration loader merges user-supplied JSON over a set of defaults. The merge is recursive, which
is the normal thing to write, and it is tested with ordinary configuration.

<<BLOCK:merge>>

The first group is the happy path: the defaults are merged with the loaded file, `nested.b` is
overridden to `9`, `extra` is added, and — importantly — `defaults` is untouched, because the code
used `structuredClone` before merging. Nothing here is wrong.

The second group is the same function with a payload an attacker chose. `JSON.parse` creates
`__proto__` as a genuine own property, which is why `Object.keys(parsed)` reports it and
`Object.hasOwn(parsed, "__proto__")` is `true`. The merge then iterates that key like any other, and
`target["__proto__"]` is not a slot in `target` — it is the accessor that sets `target`'s prototype.
So the merge recursed into `Object.prototype` and wrote `polluted` onto it.

The third group is the result, and it is worse than it looks. `({}).polluted` is `true` for every
object in the process, `"polluted" in {}` is `true`, and yet `Object.hasOwn({}, "polluted")` is
`false` and `JSON.stringify({})` is `{}`. The property is inherited, not owned — so it is invisible to
`Object.keys`, invisible to JSON, and visible to every `if (obj.polluted)` in the codebase. That is
what makes prototype pollution a security bug rather than a curiosity: it is a global write with no
local trace.

:::solution

Two independent fixes, and the second is the stronger one.

<<BLOCK:merge_fix>>

The first is to refuse the keys that can reach a prototype: `__proto__`, `constructor` and
`prototype`. A `Set` of three names, checked before the assignment, and `({}).polluted` is `undefined`
again. The middle group confirms the payload's own keys are untouched — the guard rejects the *write*,
not the input — which matters because the same parsed object is often used elsewhere.

The second fix is to remove the thing being attacked. `Object.create(null)` makes an object with no
prototype at all, so `Object.getPrototypeOf(safe)` is `null`, there is no `__proto__` accessor to
trigger, and the mistake becomes impossible rather than guarded against. It still serialises normally
— `JSON.stringify(safe)` is `{"a":1}` — and the merge is unaffected, so the ordinary case in the last
group produces exactly the same result as before.

The rule to take away: **a merge target for untrusted input should be a `Map`, a null-prototype object,
or an object whose keys you have validated.** Never a plain `{}` with a recursive `for..in` or
`Object.keys` loop and no guard.
:::

:::pitfall Freezing is one level deep

`Object.freeze` sounds like immutability. It is immutability of *this object's own properties*, and
nothing more.

<<BLOCK:freeze>>

The first group works exactly as advertised: `Object.isFrozen` is `true`, and the write, the addition
and the deletion each throw a `TypeError` — because the module is strict. In sloppy mode all three
would fail *silently*, which is the same trap chapter 10's getters have.

The second group is `Object.seal`, which is the weaker operation: existing properties can be written,
but no property can be added or deleted. So `sealed.a` becomes `2`, `delete sealed.a` throws, and
`Object.isSealed` is `true` while `Object.isFrozen` is `false`. The two are related — frozen implies
sealed, not the reverse.

The third group is the pitfall. `deep` is frozen, and `Object.isFrozen(deep)` is `true` — but
`deep.inner.n = 99` succeeds, and `Object.isFrozen(deep.inner)` is `false`. Freezing an object does
not freeze the objects it points to. A frozen config with a nested object is a config you can still
mutate, and any function that trusts `Object.freeze` to make its input safe is wrong.

The last group adds the second thing a frozen object does not protect: accessors. `box` has a getter
and a setter, and `box.value = -5` runs the setter, which clamps to `0`. A getter is not a stored
value, so it is not a data property — and `Object.keys(box)` reports `["_v","value"]`, which reveals
the private-looking `_v` that the getter was supposed to hide. A closure over a variable is the only
thing that actually hides state; a naming convention is not.
:::

## What the checker knows about object shapes

<<BLOCK:typed_records>>

`User` declares two properties, and the code reads `ada.email`. The checker rejects it with `TS2339`,
"Property `email` does not exist on type `User`" — a misspelled or forgotten key becomes a compile
error instead of an `undefined` that propagates into a template string.

Note that the emitted JavaScript still runs, and prints `undefined`. That is the honest picture of what
TypeScript is: the type error is reported and the program is emitted anyway, because the checker's
opinion is not a runtime guard. Turning a type error into a failed build is a configuration choice,
and it is the subject of a later chapter.

<<BLOCK:typed_run>>

The passing version shows what the type layer buys. `label` takes a `User` with an optional `email`,
and the two calls exercise both branches: `Ada` when the property is absent and `Ada <ada@example.com>`
when it is present — with the checker narrowing `user.email` to `string` inside the branch that
checked for `undefined`. `Record<string, number>` is the type for a lookup whose keys are not known in
advance, and `Object.entries(counts)` gives `north=3 south=5` with both the key and the value typed.

The last line is `noUncheckedIndexedAccess` at work: `counts["north"]` has type `number | undefined`,
not `number`, because an index signature cannot promise the key exists. That is why the code writes
`const first: number | undefined`. It is the same discipline the array chapter's `at()` has, applied
to an object.

## Key takeaways

- **Shorthand is `{ name }` for `{ name: name }`, and `[expr]: v` computes the key.** A method written
  as an arrow has no `prototype` and cannot be constructed.
- **Spread copies own enumerable properties one level deep.** Nested objects are shared, so a write
  through the copy changes the original; `structuredClone` is the deep version.
- **`in` walks the prototype chain; `Object.hasOwn` does not.** `"toString" in {}` is `true`, which is
  why a plain-object lookup table inherits keys.
- **`delete` returns `true` even when it removed nothing.** `delete child.inherited` succeeds while
  `child.inherited` is unchanged.
- **A destructuring default fires on `undefined` only.** `{ x = 1 }` against `{ x: null }` gives
  `null`; use `??` in the body if `null` should also fall back.
- **A nested pattern throws if the path is missing** — `{ a: { b } }` on `{}` is a `TypeError`, while
  `{ a: { b } = {} }` is not.
- **`Object.keys` puts integer-like keys first in ascending order**, then the rest in insertion order.
  Re-assigning an existing key does not move it; deleting and re-adding does.
- **A `Map` key can be a number; an object key cannot.** `map.get(1)` and `map.get("1")` differ.
- **`Object.freeze` is shallow.** Nested objects stay mutable, and a getter's backing variable is
  still visible through `Object.keys`.
- **`Object.seal` is weaker than `freeze`:** existing properties can be written, none added or deleted.
- **Never merge untrusted input into a plain `{}`.** `__proto__` in parsed JSON is an own property, and
  a recursive merge will write to `Object.prototype` — invisible to `Object.keys` and to JSON, but
  visible to every `if (obj.x)`.

## Practice

- [ ] Build an object with shorthand, a computed key and three method spellings. Show that spread is
  one level deep, then make a real deep copy and prove the nested object is no longer shared.
- [ ] For a given key, print a plain lookup, `key in obj` and `Object.hasOwn(obj, key)` side by side.
  Then explain which one the scenario's dispatch table in chapter 6 needed.
- [ ] Destructure an object with a rename, a default, a nested pattern and rest. Show that a default
  does not fire for `null`, and that the nested pattern throws without a whole-object default.
- [ ] Enumerate the keys of an object written with mixed integer and string keys. Predict the order
  before running, then test `"1"`, `"01"`, `"-1"` and `"1.5"` to find which ones count as integer-like.
- [ ] Write a recursive merge, pollute `Object.prototype` with it, and show that the result is
  invisible to `Object.keys` and to `JSON.stringify`. Then fix it twice: a blocked-key set, and a
  null-prototype target.
- [ ] Freeze an object with a nested object, then mutate the nested one. Explain why `Object.freeze`
  did not prevent it, and say what you would use instead.

## Solutions

:::solution Exercise 1
Four features in one literal, and the depth of spread.

<<BLOCK:sol1>>

The keys come back as `["3","name","admin","is_role","two words"]` — the integer-like `"3"` first,
which is the next section's rule arriving early, then insertion order. The three methods all return
their own string, and both `shorthand.prototype` and `arrow.prototype` are `undefined` — the arrow
because it is not constructible, and the shorthand because a method defined in an object literal is
not a constructor either.

The spread groups are the point. `copy.nested === base.nested` is `true`, so `copy.nested.deep = false`
changes `base` as well. `structuredClone` gives a genuinely independent copy, and the last line
confirms the nested objects are no longer the same object.
:::

:::solution Exercise 2
Three questions, three answers.

<<BLOCK:sol2>>

A plain lookup on `bare.toString` finds the inherited function, so it cannot distinguish a real value
from a method every object has. `"toString" in bare` is `true` for the same reason — `in` walks the
chain. `Object.hasOwn(bare, "toString")` is `false`, and that is the only one of the three that
answers "did this object define this key".

The table makes the split explicit: `a` is `true` for both, `toString` is `true` for `in` and `false`
for `hasOwn`, and `missing` is `false` for both. An own property *shadows* the inherited one — which
is why `obj.toString` is the string `"mine"` and `typeof` reports `string`.

The array rows add a twist: `0 in arr` and `"0" in arr` are both `true`, because array indices are
string keys like any other. And `Object.hasOwn(arr, "length")` is `true` while `Object.keys(arr)` is
`["0","1"]` — `length` is an own property that is simply not enumerable, which is why `for..in` and
`Object.keys` do not report it.
:::

:::solution Exercise 3
Destructuring, and the two places it throws.

<<BLOCK:sol3>>

`["Ada",36,"none"]` covers rename and default in one line. The second group is the rule: `note` is
`null` because the default does not fire for `null`, while `flag` is `false` because the default does
fire for `undefined`. That is chapter 7's parameter rule, unchanged.

The nested pattern is where it bites. `const { phone: { number } } = person` throws
`TypeError: Cannot read properties of undefined (reading 'number')` because `person.phone` is absent.
Adding `= { number: "n/a" }` after the nested pattern supplies a default for the *whole* `phone` value,
so it works — the default is attached to the outer property, not to the inner one.

Rest gives a new object, but a shallow one: `rest.address === person.address` is `true`. And the last
group is the array form: `["x","z",[]]` shows the hole skipping the second element and `tail` collecting
nothing because there was nothing left. `greet()` with no arguments works because the parameter has a
`= {}` default, which is the pattern that keeps a destructured signature callable with no arguments at
all.
:::

:::solution Exercise 4
Predict the order, then find which keys are integer-like.

<<BLOCK:sol4>>

The object was written `{ b: 2, a: 1, 10: "ten", 2: "two", "-1": "minus", "01": "leading zero" }`, and
the keys come back `["2","10","b","a","-1","01"]`. The integer-like keys `"2"` and `"10"` are first in
ascending *numeric* order — `2` before `10`, not `"10"` before `"2"` — and then everything else in
insertion order.

The second group is the definition. `"1"` sorts to the front, so it is integer-like. `"01"` does not,
because a canonical integer index has no leading zero. `"-1"` does not, because indices are
non-negative. `"1.5"` and `"1e2"` are not integers. And `" 1"` and `"1 "` are not, because the string
must be exactly the digits.

The last groups are the consequences. Re-assigning `z` does not move it, deleting and re-adding `y`
does, and a `Map` ignores the whole rule in favour of pure insertion order — `["b","a",10,2]` — while
keeping the number `10` distinct from the string `"10"`, which an object cannot.
:::

:::solution Exercise 5
The pollution, and both fixes.

<<BLOCK:sol5>>

`JSON.parse` gives `__proto__` as an own property, so the merge iterates it. Afterwards `({}).isAdmin`
is `true` and `"isAdmin" in {}` is `true` — but `JSON.stringify({})` is still `{}`, because the
property is on the prototype and JSON only serialises own enumerable properties. That gap is the whole
danger: the property is real enough to affect every `if` in the program and invisible to every
inspection tool.

The first fix is the `BLOCKED` set, checked before each write, and `({}).isAdmin` becomes `undefined`.
The second is `Object.create(null)`, which removes the attack surface instead of guarding it: there is
no prototype to reach, so `Object.getPrototypeOf(safe)` is `null`, and the nested objects stay
null-prototype too because the merge creates children with the parent's prototype.

The last group is the regression check — the ordinary merge still produces
`{"retries":1,"nested":{"a":1,"b":9},"extra":true}`. A fix that breaks the happy path is not a fix.
:::
