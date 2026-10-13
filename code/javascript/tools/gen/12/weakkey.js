// The pitfall: a cache keyed on an object misses every time *and* can never
// be collected.  A Map holds its keys strongly; a WeakMap does not.
const sep = (t) => console.log("\n-- " + t);

function memoizeStrong(fn) {
  const cache = new Map();
  const call = (key) => {
    if (cache.has(key)) {
      return cache.get(key);
    }
    const value = fn(key);
    cache.set(key, value);
    return value;
  };
  return { call, size: () => cache.size };
}

let calls = 0;
const heavy = (o) => {
  calls += 1;
  return Object.keys(o).length;
};

sep("a Map keyed on fresh objects misses every time and grows forever");
const strong = memoizeStrong(heavy);
for (let i = 0; i < 5; i++) {
  strong.call({ id: i });          // a brand-new object on every pass
}
console.log("5 new objects -> size", strong.size(), "underlying calls", calls);

sep("the same object twice would have hit -- identity is the key");
const strong2 = memoizeStrong(heavy);
const shared = { id: 1 };
strong2.call(shared);
strong2.call(shared);
console.log("same object twice -> size", strong2.size(), "(one entry, one hit)");

sep("a WeakMap holds the key weakly, so it cannot keep an object alive");
const wm = new WeakMap();
const target = { id: 1 };
wm.set(target, "value");
console.log("wm.get(target)  ", wm.get(target));
console.log("wm.size         ", wm.size, "(a WeakMap has no size)");
console.log("wm.keys         ", typeof wm.keys, "(and nothing to iterate)");

sep("and it refuses a primitive key outright");
try {
  wm.set("a string", 1);
} catch (err) {
  console.log("wm.set(string)  ", `${err.constructor.name}: ${err.message}`);
}
