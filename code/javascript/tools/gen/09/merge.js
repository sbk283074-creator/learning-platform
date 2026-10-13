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
