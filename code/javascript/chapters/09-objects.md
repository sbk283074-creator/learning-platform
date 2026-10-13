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

```js run
// Object literals: shorthand, computed keys, methods and spread.
const sep = (t) => console.log("\n-- " + t);
const show = (label, v) => console.log(label.padEnd(30), JSON.stringify(v));

const name = "Ada";
const age = 36;
const key = "role";

sep("shorthand and computed keys");
const person = { name, age, [key]: "admin", [`is_${key}`]: true };
show("person", person);

sep("three ways to write a method");
const obj = {
  a() {
    return "shorthand";
  },
  b: function () {
    return "expression";
  },
  c: () => "arrow",
};
show("[a(), b(), c()]", [obj.a(), obj.b(), obj.c()]);
show("obj.a has a prototype", typeof obj.a.prototype);
show("obj.c has one", typeof obj.c.prototype);

sep("spread copies own enumerable properties, and only one level");
const base = { a: 1, nested: { deep: true } };
const copy = { ...base, b: 2 };
show("copy", copy);
copy.nested.deep = false;
show("base.nested.deep", base.nested.deep);
show("copy.nested === base.nested", copy.nested === base.nested);

sep("later keys win, and Object.assign follows the same rule");
show("{ ...base, a: 9 }", { ...base, a: 9 });
show("Object.assign({}, base, { a: 9 })", Object.assign({}, base, { a: 9 }));
show("spread ignores inherited keys", { ...Object.create({ inherited: 1 }), own: 2 });
```

```text

-- shorthand and computed keys
person                         {"name":"Ada","age":36,"role":"admin","is_role":true}

-- three ways to write a method
[a(), b(), c()]                ["shorthand","expression","arrow"]
obj.a has a prototype          "undefined"
obj.c has one                  "undefined"

-- spread copies own enumerable properties, and only one level
copy                           {"a":1,"nested":{"deep":true},"b":2}
base.nested.deep               false
copy.nested === base.nested    true

-- later keys win, and Object.assign follows the same rule
{ ...base, a: 9 }              {"a":9,"nested":{"deep":false}}
Object.assign({}, base, { a: 9 }) {"a":9,"nested":{"deep":false}}
spread ignores inherited keys  {"own":2}
```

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

```js run
// Reading a key: dot, brackets, `in`, and the two questions they answer.
const sep = (t) => console.log("\n-- " + t);
const show = (label, v) => console.log(label.padEnd(38), String(v));

const obj = { a: 1, "two words": 2, 3: "three" };

sep("dot for a name you know, brackets for anything else");
show("obj.a", obj.a);
show('obj["two words"]', obj["two words"]);
show("obj[3]", obj[3]);
show("obj[1 + 2]", obj[1 + 2]);
show('obj["a"] === obj.a', obj["a"] === obj.a);

sep("a missing key is undefined, not an error");
show("obj.missing", obj.missing);
show("obj.a?.b", obj.a?.b);
try {
  obj.missing.b;
} catch (err) {
  show("obj.missing.b", `${err.constructor.name}: ${err.message}`);
}

sep("in walks the prototype chain; Object.hasOwn does not");
show('"a" in obj', "a" in obj);
show('"toString" in obj', "toString" in obj);
show('Object.hasOwn(obj, "a")', Object.hasOwn(obj, "a"));
show('Object.hasOwn(obj, "toString")', Object.hasOwn(obj, "toString"));

sep("delete removes an own property and reports success");
show("delete obj.a", delete obj.a);
show("Object.keys(obj)", JSON.stringify(Object.keys(obj)));
show('"a" in obj after delete', "a" in obj);

sep("deleting an inherited property does nothing at all");
const child = Object.create({ inherited: 1 });
show("child.inherited", child.inherited);
show("delete child.inherited", delete child.inherited);
show("child.inherited after", child.inherited);
```

```text

-- dot for a name you know, brackets for anything else
obj.a                                  1
obj["two words"]                       2
obj[3]                                 three
obj[1 + 2]                             three
obj["a"] === obj.a                     true

-- a missing key is undefined, not an error
obj.missing                            undefined
obj.a?.b                               undefined
obj.missing.b                          TypeError: Cannot read properties of undefined (reading 'b')

-- in walks the prototype chain; Object.hasOwn does not
"a" in obj                             true
"toString" in obj                      true
Object.hasOwn(obj, "a")                true
Object.hasOwn(obj, "toString")         false

-- delete removes an own property and reports success
delete obj.a                           true
Object.keys(obj)                       ["3","two words"]
"a" in obj after delete                false

-- deleting an inherited property does nothing at all
child.inherited                        1
delete child.inherited                 true
child.inherited after                  1
```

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

```js run
// Destructuring: renaming, defaults, nesting and rest.
const sep = (t) => console.log("\n-- " + t);
const show = (label, v) => console.log(label.padEnd(34), JSON.stringify(v));

const person = { name: "Ada", age: 36, address: { city: "London", zip: "E1" } };

sep("the basics, with renaming and a default");
const { name, age: years, missing = "n/a" } = person;
show("[name, years, missing]", [name, years, missing]);

sep("nested, and a default on the whole object");
const { address: { city, country = "UK" } } = person;
show("[city, country]", [city, country]);
const { phone: { number } = { number: "none" } } = person;
show("phone.number", number);

sep("a default fires on undefined, so null still comes through");
const { nickname = "anon", note = "none" } = { nickname: null };
show("[nickname, note]", [nickname, note]);

sep("rest collects what you did not name");
const { name: renamed, ...rest } = person;
show("[renamed, rest]", [renamed, rest]);

sep("destructuring in a parameter list");
function greet({ name: who, age = "?" } = {}) {
  return `${who} (${age})`;
}
show("greet(person)", greet(person));
show("greet()", greet());
show("greet({ name: 'Bob' })", greet({ name: "Bob" }));

sep("arrays destructure by position, and can swap in place");
let x = 1;
let y = 2;
[x, y] = [y, x];
show("after the swap", [x, y]);
const [first, , third, ...tail] = [10, 20, 30, 40, 50];
show("[first, third, tail]", [first, third, tail]);
```

```text

-- the basics, with renaming and a default
[name, years, missing]             ["Ada",36,"n/a"]

-- nested, and a default on the whole object
[city, country]                    ["London","UK"]
phone.number                       "none"

-- a default fires on undefined, so null still comes through
[nickname, note]                   [null,"none"]

-- rest collects what you did not name
[renamed, rest]                    ["Ada",{"age":36,"address":{"city":"London","zip":"E1"}}]

-- destructuring in a parameter list
greet(person)                      "Ada (36)"
greet()                            "undefined (?)"
greet({ name: 'Bob' })             "Bob (?)"

-- arrays destructure by position, and can swap in place
after the swap                     [2,1]
[first, third, tail]               [10,30,[40,50]]
```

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

```js run
// Key order, and the three views of an object.
const sep = (t) => console.log("\n-- " + t);
const show = (label, v) => console.log(label.padEnd(30), JSON.stringify(v));

const obj = { b: 2, a: 1, 2: "two", 1: "one" };

sep("integer-like keys come first, in ascending numeric order");
show("Object.keys", Object.keys(obj));
show("Object.values", Object.values(obj));
show("Object.entries", Object.entries(obj));

sep("everything else keeps insertion order");
const m = {};
m.z = 1;
m.y = 2;
m.x = 3;
show("keys", Object.keys(m));
m.z = 99;
show("after re-assigning z", Object.keys(m));

sep("a Map keeps insertion order for every key type");
const map = new Map([["b", 2], ["a", 1], [2, "two"], [1, "one"]]);
show("[...map.keys()]", [...map.keys()]);
show("map.get(1) / map.get('1')", [map.get(1), map.get("1")]);

sep("fromEntries reverses entries -- the way to build a lookup");
const pairs = [["a", 1], ["b", 2]];
show("Object.fromEntries(pairs)", Object.fromEntries(pairs));
show("Object.fromEntries(map)", Object.fromEntries(map));

sep("and entries round-trips through a transform");
const doubled = Object.fromEntries(
  Object.entries({ a: 1, b: 2 }).map(([k, v]) => [k, v * 2])
);
show("doubled", doubled);
```

```text

-- integer-like keys come first, in ascending numeric order
Object.keys                    ["1","2","b","a"]
Object.values                  ["one","two",2,1]
Object.entries                 [["1","one"],["2","two"],["b",2],["a",1]]

-- everything else keeps insertion order
keys                           ["z","y","x"]
after re-assigning z           ["z","y","x"]

-- a Map keeps insertion order for every key type
[...map.keys()]                ["b","a",2,1]
map.get(1) / map.get('1')      ["one",null]

-- fromEntries reverses entries -- the way to build a lookup
Object.fromEntries(pairs)      {"a":1,"b":2}
Object.fromEntries(map)        {"1":"one","2":"two","b":2,"a":1}

-- and entries round-trips through a transform
doubled                        {"a":2,"b":4}
```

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

```js run
// A recursive merge of user-supplied JSON.  It is the standard shape of
// a config loader, and it is where prototype pollution lives.
const sep = (t) => console.log("\n-- " + t);
const show = (label, v) => console.log(label.padEnd(44), String(v));

function deepMerge(target, source) {
  for (const key of Object.keys(source)) {
    const value = source[key];
    if (typeof value === "object" && value !== null) {
      target[key] = deepMerge(target[key] ?? {}, value);
    } else {
      target[key] = value;
    }
  }
  return target;
}

sep("the ordinary case works");
const defaults = { retries: 1, nested: { a: 1, b: 2 } };
const loaded = deepMerge(structuredClone(defaults), { nested: { b: 9 }, extra: true });
show("merged", JSON.stringify(loaded));
show("defaults untouched", JSON.stringify(defaults));

sep("now the same function with attacker-supplied JSON");
const payload = '{"__proto__": {"polluted": true}}';
const parsed = JSON.parse(payload);
show("Object.keys(parsed)", JSON.stringify(Object.keys(parsed)));
show("hasOwn(parsed, __proto__)", Object.hasOwn(parsed, "__proto__"));

deepMerge({}, parsed);

sep("and every object in the process now has the key");
show("({}).polluted", ({}).polluted);
show("Object.hasOwn({}, 'polluted')", Object.hasOwn({}, "polluted"));
show('"polluted" in {}', "polluted" in {});
show("JSON.stringify({})", JSON.stringify({}));
delete Object.prototype.polluted;
```

```text

-- the ordinary case works
merged                                       {"retries":1,"nested":{"a":1,"b":9},"extra":true}
defaults untouched                           {"retries":1,"nested":{"a":1,"b":2}}

-- now the same function with attacker-supplied JSON
Object.keys(parsed)                          ["__proto__"]
hasOwn(parsed, __proto__)                    true

-- and every object in the process now has the key
({}).polluted                                true
Object.hasOwn({}, 'polluted')                false
"polluted" in {}                             true
JSON.stringify({})                           {}
```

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

```js run
// The fix: never write a key you did not intend to own, and never
// recurse into a prototype.
const sep = (t) => console.log("\n-- " + t);
const show = (label, v) => console.log(label.padEnd(44), String(v));

const BLOCKED = new Set(["__proto__", "constructor", "prototype"]);

function deepMerge(target, source) {
  for (const key of Object.keys(source)) {
    if (BLOCKED.has(key)) {
      continue;
    }
    const value = source[key];
    if (typeof value === "object" && value !== null) {
      const child = Object.hasOwn(target, key) ? target[key] : {};
      target[key] = deepMerge(child, value);
    } else {
      target[key] = value;
    }
  }
  return target;
}

sep("the ordinary case still works");
const defaults = { retries: 1, nested: { a: 1, b: 2 } };
const loaded = deepMerge(structuredClone(defaults), { nested: { b: 9 }, extra: true });
show("merged", JSON.stringify(loaded));

sep("and the attack is now a no-op");
const parsed = JSON.parse('{"__proto__": {"polluted": true}}');
deepMerge({}, parsed);
show("({}).polluted", ({}).polluted);
show("Object.hasOwn({}, 'polluted')", Object.hasOwn({}, "polluted"));
show("Object.keys(parsed) is untouched", JSON.stringify(Object.keys(parsed)));

sep("a null-prototype target makes the mistake impossible");
const safe = Object.create(null);
show("Object.getPrototypeOf(safe)", Object.getPrototypeOf(safe));
deepMerge(safe, { a: 1 });
show("safe.a", safe.a);
show("JSON.stringify(safe)", JSON.stringify(safe));
```

```text

-- the ordinary case still works
merged                                       {"retries":1,"nested":{"a":1,"b":9},"extra":true}

-- and the attack is now a no-op
({}).polluted                                undefined
Object.hasOwn({}, 'polluted')                false
Object.keys(parsed) is untouched             ["__proto__"]

-- a null-prototype target makes the mistake impossible
Object.getPrototypeOf(safe)                  null
safe.a                                       1
JSON.stringify(safe)                         {"a":1}
```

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

```js run
"use strict";
// freeze, seal, and the fact that all of them are one level deep.
const sep = (t) => console.log("\n-- " + t);
const show = (label, v) => console.log(label.padEnd(34), String(v));

sep("freeze stops writes, additions and deletions");
const frozen = Object.freeze({ a: 1 });
show("Object.isFrozen", Object.isFrozen(frozen));
try {
  frozen.a = 2;
} catch (err) {
  show("frozen.a = 2", err.constructor.name);
}
try {
  frozen.b = 2;
} catch (err) {
  show("frozen.b = 2", err.constructor.name);
}
try {
  delete frozen.a;
} catch (err) {
  show("delete frozen.a", err.constructor.name);
}
show("frozen", JSON.stringify(frozen));

sep("seal allows writes, but not additions or deletions");
const sealed = Object.seal({ a: 1 });
sealed.a = 2;
show("sealed.a after a write", sealed.a);
try {
  delete sealed.a;
} catch (err) {
  show("delete sealed.a", err.constructor.name);
}
show("Object.isSealed", Object.isSealed(sealed));
show("Object.isFrozen(sealed)", Object.isFrozen(sealed));

sep("all three are shallow");
const deep = Object.freeze({ inner: { n: 1 } });
deep.inner.n = 99;
show("deep.inner.n", deep.inner.n);
show("Object.isFrozen(deep.inner)", Object.isFrozen(deep.inner));

sep("getters and setters are accessors, not data properties");
const box = {
  _v: 1,
  get value() {
    return this._v;
  },
  set value(next) {
    this._v = Math.max(0, next);
  },
};
box.value = -5;
show("after setting -5", box.value);
show("Object.keys(box)", JSON.stringify(Object.keys(box)));
show("getOwnPropertyNames(box)", JSON.stringify(Object.getOwnPropertyNames(box)));
```

```text

-- freeze stops writes, additions and deletions
Object.isFrozen                    true
frozen.a = 2                       TypeError
frozen.b = 2                       TypeError
delete frozen.a                    TypeError
frozen                             {"a":1}

-- seal allows writes, but not additions or deletions
sealed.a after a write             2
delete sealed.a                    TypeError
Object.isSealed                    true
Object.isFrozen(sealed)            false

-- all three are shallow
deep.inner.n                       99
Object.isFrozen(deep.inner)        false

-- getters and setters are accessors, not data properties
after setting -5                   0
Object.keys(box)                   ["_v","value"]
getOwnPropertyNames(box)           ["_v","value"]
```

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

```ts bad
// A record type names its keys, so a misspelled one is a compile error
// rather than an undefined at runtime.
type User = { name: string; age: number };

const ada: User = { name: "Ada", age: 36 };

console.log(ada.email);
```

```text
Main.ts(7,17): error TS2339: Property 'email' does not exist on type 'User'.
```

`User` declares two properties, and the code reads `ada.email`. The checker rejects it with `TS2339`,
"Property `email` does not exist on type `User`" — a misspelled or forgotten key becomes a compile
error instead of an `undefined` that propagates into a template string.

Note that the emitted JavaScript still runs, and prints `undefined`. That is the honest picture of what
TypeScript is: the type error is reported and the program is emitted anyway, because the checker's
opinion is not a runtime guard. Turning a type error into a failed build is a configuration choice,
and it is the subject of a later chapter.

```ts run
// Interfaces, optional properties and Record -- the object shapes the
// checker can actually enforce.
interface User {
  readonly id: number;
  name: string;
  email?: string;
}

function label(user: User): string {
  return user.email === undefined ? user.name : `${user.name} <${user.email}>`;
}

const ada: User = { id: 1, name: "Ada" };
console.log(label(ada));
console.log(label({ ...ada, email: "ada@example.com" }));

// An object literal is checked for excess properties at the point it is
// written, which catches the typo the misspelling above would not.
const bob: User = { id: 2, name: "Bob" };
console.log(label(bob));

// Record is for a lookup whose keys you do not know in advance.
const counts: Record<string, number> = { north: 3, south: 5 };
console.log(
  Object.entries(counts)
    .map(([region, n]) => `${region}=${n}`)
    .join(" ")
);

// And an index signature keeps the element type once you index it.
const first: number | undefined = counts["north"];
console.log("first", first);
```

```text
Ada
Ada <ada@example.com>
Bob
north=3 south=5
first 3
```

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

```js run
// Exercise 1: shorthand, computed keys, methods, and the depth of spread.
const sep = (t) => console.log("\n-- " + t);

const name = "Ada";
const role = "admin";
const field = "role";

sep("shorthand pulls the variable name, computed keys evaluate an expression");
const person = {
  name,
  [role]: true,
  [`is_${field}`]: true,
  "two words": 1,
  3: "three",
};
console.log("person          ", JSON.stringify(person));
console.log("keys            ", JSON.stringify(Object.keys(person)));

sep("three ways to write a method, and what each one has");
const obj = {
  shorthand() {
    return "shorthand";
  },
  expression: function () {
    return "expression";
  },
  arrow: () => "arrow",
};
console.log("all three       ", [obj.shorthand(), obj.expression(), obj.arrow()].join(", "));
console.log("shorthand.prototype", typeof obj.shorthand.prototype);
console.log("arrow.prototype    ", typeof obj.arrow.prototype);

sep("spread is one level deep");
const base = { a: 1, nested: { deep: true } };
const copy = { ...base, b: 2 };
console.log("copy            ", JSON.stringify(copy));
console.log("nested is shared", copy.nested === base.nested);
copy.nested.deep = false;
console.log("base.nested.deep now", base.nested.deep, "(it was true)");

sep("so a deep copy needs a real one");
const deep = structuredClone(base);
deep.nested.deep = "changed";
console.log("base after clone", JSON.stringify(base));
console.log("clone           ", JSON.stringify(deep));
console.log("nested still shared?", deep.nested === base.nested);
```

```text

-- shorthand pulls the variable name, computed keys evaluate an expression
person           {"3":"three","name":"Ada","admin":true,"is_role":true,"two words":1}
keys             ["3","name","admin","is_role","two words"]

-- three ways to write a method, and what each one has
all three        shorthand, expression, arrow
shorthand.prototype undefined
arrow.prototype     undefined

-- spread is one level deep
copy             {"a":1,"nested":{"deep":true},"b":2}
nested is shared true
base.nested.deep now false (it was true)

-- so a deep copy needs a real one
base after clone {"a":1,"nested":{"deep":false}}
clone            {"a":1,"nested":{"deep":"changed"}}
nested still shared? false
```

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

```js run
// Exercise 2: three ways to ask about a key, and they answer different
// questions.
const sep = (t) => console.log("\n-- " + t);

const obj = { a: 1, toString: "mine" };
const bare = { a: 1 };

sep("a plain lookup cannot tell a value from an inherited one");
console.log("bare.toString      ", typeof bare.toString);
console.log("bare.a             ", bare.a);
console.log("bare.missing       ", bare.missing);

sep("`in` walks the prototype chain");
console.log('"a" in bare         ', "a" in bare);
console.log('"toString" in bare  ', "toString" in bare);
console.log('"missing" in bare   ', "missing" in bare);

sep("Object.hasOwn asks only about the object itself");
console.log('hasOwn(bare, "a")   ', Object.hasOwn(bare, "a"));
console.log('hasOwn(bare, "toString")', Object.hasOwn(bare, "toString"));
console.log('hasOwn(obj, "toString") ', Object.hasOwn(obj, "toString"));

sep("an own property shadows the inherited one");
console.log("obj.toString       ", obj.toString);
console.log("typeof it          ", typeof obj.toString);

sep("so the existence test depends on the question you meant");
for (const key of ["a", "toString", "missing"]) {
  console.log(
    key.padEnd(10),
    "in:", String(key in bare).padEnd(6),
    "hasOwn:", Object.hasOwn(bare, key)
  );
}

sep("and `in` on an array sees the indices, not the values");
const arr = ["x", "y"];
console.log("0 in arr           ", 0 in arr);
console.log('"0" in arr         ', "0" in arr);
console.log('"x" in arr         ', "x" in arr);
console.log('hasOwn(arr, "length")', Object.hasOwn(arr, "length"), "(own, but not enumerable)");
console.log("Object.keys(arr)   ", JSON.stringify(Object.keys(arr)));
```

```text

-- a plain lookup cannot tell a value from an inherited one
bare.toString       function
bare.a              1
bare.missing        undefined

-- `in` walks the prototype chain
"a" in bare          true
"toString" in bare   true
"missing" in bare    false

-- Object.hasOwn asks only about the object itself
hasOwn(bare, "a")    true
hasOwn(bare, "toString") false
hasOwn(obj, "toString")  true

-- an own property shadows the inherited one
obj.toString        mine
typeof it           string

-- so the existence test depends on the question you meant
a          in: true   hasOwn: true
toString   in: true   hasOwn: false
missing    in: false  hasOwn: false

-- and `in` on an array sees the indices, not the values
0 in arr            true
"0" in arr          true
"x" in arr          false
hasOwn(arr, "length") true (own, but not enumerable)
Object.keys(arr)    ["0","1"]
```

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

```js run
// Exercise 3: destructuring, from the simple case to the one that is
// hard to read.
const sep = (t) => console.log("\n-- " + t);

const person = { name: "Ada", age: 36, address: { city: "London", zip: "E1" }, tags: ["x", "y", "z"] };

sep("rename, default, and a missing key");
const { name: who, age: years, nickname = "none" } = person;
console.log("who, years, nickname", JSON.stringify([who, years, nickname]));

sep("a default fires on undefined, so null passes through");
const { note = "none", flag = false } = { note: null, flag: undefined };
console.log("note, flag          ", JSON.stringify([note, flag]));

sep("nested patterns need the whole path to exist");
try {
  const { phone: { number } } = person;
  console.log("number", number);
} catch (err) {
  console.log("without a guard     ", `${err.constructor.name}: ${err.message}`);
}
const { phone: { number } = { number: "n/a" } } = person;
console.log("with a default      ", number);

sep("rest collects the leftovers into a new object");
const { name: renamed, ...rest } = person;
console.log("renamed             ", renamed);
console.log("rest keys           ", JSON.stringify(Object.keys(rest)));
console.log("rest shares address ", rest.address === person.address);

sep("arrays destructure by position, and can swap in place");
const [first, , third, ...tail] = person.tags;
console.log("first, third, tail  ", JSON.stringify([first, third, tail]));
let a = 1;
let b = 2;
[a, b] = [b, a];
console.log("after the swap      ", JSON.stringify([a, b]));

sep("and a destructured parameter is a pattern, not a list");
function describe({ name: n, age: y = "?" } = {}) {
  return `${n} (${y})`;
}
console.log("describe(person)    ", describe(person));
console.log("describe()          ", describe());
console.log("describe({name:'B'})", describe({ name: "B" }));
```

```text

-- rename, default, and a missing key
who, years, nickname ["Ada",36,"none"]

-- a default fires on undefined, so null passes through
note, flag           [null,false]

-- nested patterns need the whole path to exist
without a guard      TypeError: Cannot read properties of undefined (reading 'number')
with a default       n/a

-- rest collects the leftovers into a new object
renamed              Ada
rest keys            ["age","address","tags"]
rest shares address  true

-- arrays destructure by position, and can swap in place
first, third, tail   ["x","z",[]]
after the swap       [2,1]

-- and a destructured parameter is a pattern, not a list
describe(person)     Ada (36)
describe()           undefined (?)
describe({name:'B'}) B (?)
```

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

```js run
// Exercise 4: the order Object.keys returns, and why it is not
// insertion order.
const sep = (t) => console.log("\n-- " + t);

sep("integer-like keys come first, in ascending numeric order");
const obj = { b: 2, a: 1, 10: "ten", 2: "two", "-1": "minus", "01": "leading zero" };
console.log("Object.keys      ", JSON.stringify(Object.keys(obj)));
console.log("values           ", JSON.stringify(Object.values(obj)));
console.log("entries          ", JSON.stringify(Object.entries(obj)));

sep("which keys count as integer-like, tested beside an ordinary key");
for (const key of ["1", "01", "-1", "1.5", "1e2", " 1", "1 "]) {
  const o = { z: 0, [key]: 1 };
  const keys = Object.keys(o);
  console.log(`  ${JSON.stringify(key).padEnd(8)}`, JSON.stringify(keys), keys[0] === key ? "integer-like" : "ordinary");
}

sep("everything else keeps insertion order, and re-assigning does not move it");
const m = {};
m.z = 1;
m.y = 2;
m.x = 3;
console.log("after three adds ", JSON.stringify(Object.keys(m)));
m.z = 99;
console.log("after re-assign  ", JSON.stringify(Object.keys(m)));
delete m.y;
m.y = 4;
console.log("after delete+add ", JSON.stringify(Object.keys(m)));

sep("a Map keeps insertion order for every key type, integers included");
const map = new Map([["b", 1], ["a", 2], [10, 3], [2, 4]]);
console.log("[...map.keys()]  ", JSON.stringify([...map.keys()]));
console.log("map.get(2)       ", map.get(2));
console.log('map.get("2")     ', map.get("2"));
console.log("so a Map is the ordered one; an object is the sorted-ish one");
```

```text

-- integer-like keys come first, in ascending numeric order
Object.keys       ["2","10","b","a","-1","01"]
values            ["two","ten",2,1,"minus","leading zero"]
entries           [["2","two"],["10","ten"],["b",2],["a",1],["-1","minus"],["01","leading zero"]]

-- which keys count as integer-like, tested beside an ordinary key
  "1"      ["1","z"] integer-like
  "01"     ["z","01"] ordinary
  "-1"     ["z","-1"] ordinary
  "1.5"    ["z","1.5"] ordinary
  "1e2"    ["z","1e2"] ordinary
  " 1"     ["z"," 1"] ordinary
  "1 "     ["z","1 "] ordinary

-- everything else keeps insertion order, and re-assigning does not move it
after three adds  ["z","y","x"]
after re-assign   ["z","y","x"]
after delete+add  ["z","x","y"]

-- a Map keeps insertion order for every key type, integers included
[...map.keys()]   ["b","a",10,2]
map.get(2)        4
map.get("2")      undefined
so a Map is the ordered one; an object is the sorted-ish one
```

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

```js run
// Exercise 5: a config merge, the pollution it invites, and two fixes.
const sep = (t) => console.log("\n-- " + t);

sep("the vulnerable version, with a key that is not an ordinary key");
function mergeInto(target, source) {
  for (const key of Object.keys(source)) {
    const value = source[key];
    if (value !== null && typeof value === "object") {
      target[key] = mergeInto(target[key] ?? {}, value);
    } else {
      target[key] = value;
    }
  }
  return target;
}

const payload = JSON.parse('{"__proto__": {"isAdmin": true}}');
console.log("keys of payload   ", JSON.stringify(Object.keys(payload)));
console.log("hasOwn __proto__  ", Object.hasOwn(payload, "__proto__"));
mergeInto({}, payload);
console.log("({}).isAdmin      ", ({}).isAdmin);
console.log('"isAdmin" in {}   ', "isAdmin" in {});
console.log("JSON.stringify({})", JSON.stringify({}));
delete Object.prototype.isAdmin;

sep("fix 1: refuse the keys that reach a prototype");
const BLOCKED = new Set(["__proto__", "constructor", "prototype"]);
function mergeSafe(target, source) {
  for (const key of Object.keys(source)) {
    if (BLOCKED.has(key)) continue;
    const value = source[key];
    if (value !== null && typeof value === "object") {
      // A new child keeps the prototype *kind* of its parent, so a
      // null-prototype target stays null-prototype all the way down.
      const child = Object.hasOwn(target, key)
        ? target[key]
        : Object.create(Object.getPrototypeOf(target));
      target[key] = mergeSafe(child, value);
    } else {
      target[key] = value;
    }
  }
  return target;
}
mergeSafe({}, JSON.parse('{"__proto__": {"isAdmin": true}}'));
console.log("({}).isAdmin      ", ({}).isAdmin);

sep("fix 2: make the target have no prototype to pollute");
const safe = Object.create(null);
mergeSafe(safe, { a: 1, nested: { b: 2 } });
console.log("getPrototypeOf    ", Object.getPrototypeOf(safe));
console.log("safe.a            ", safe.a);
console.log("safe.nested.b     ", safe.nested.b);
console.log("nested is null-proto too", Object.getPrototypeOf(safe.nested));

sep("and the ordinary case is unaffected by either fix");
const merged = mergeSafe(structuredClone({ retries: 1, nested: { a: 1 } }), { nested: { b: 9 }, extra: true });
console.log("merged            ", JSON.stringify(merged));
```

```text

-- the vulnerable version, with a key that is not an ordinary key
keys of payload    ["__proto__"]
hasOwn __proto__   true
({}).isAdmin       true
"isAdmin" in {}    true
JSON.stringify({}) {}

-- fix 1: refuse the keys that reach a prototype
({}).isAdmin       undefined

-- fix 2: make the target have no prototype to pollute
getPrototypeOf     null
safe.a             1
safe.nested.b      2
nested is null-proto too null

-- and the ordinary case is unaffected by either fix
merged             {"retries":1,"nested":{"a":1,"b":9},"extra":true}
```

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
