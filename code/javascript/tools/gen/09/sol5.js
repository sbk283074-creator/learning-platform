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
