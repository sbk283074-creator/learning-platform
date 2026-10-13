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
