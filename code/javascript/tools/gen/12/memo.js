// Memoisation: a closure holding a cache.  The cache is the whole design,
// and every problem with memoisation is a cache problem.
const sep = (t) => console.log("\n-- " + t);

function memoize(fn) {
  const cache = new Map();
  let hits = 0;
  let misses = 0;
  const wrapped = (key) => {
    if (cache.has(key)) {
      hits += 1;
      return cache.get(key);
    }
    misses += 1;
    const value = fn(key);
    cache.set(key, value);
    return value;
  };
  wrapped.stats = () => ({ hits, misses, size: cache.size });
  return wrapped;
}

let calls = 0;
const slowSquare = (n) => {
  calls += 1;
  return n * n;
};
const square = memoize(slowSquare);

sep("the first call does the work, the second does not");
console.log("square(4) ", square(4), "underlying calls:", calls);
console.log("square(4) ", square(4), "underlying calls:", calls);
console.log("square(5) ", square(5), "underlying calls:", calls);
console.log("stats     ", JSON.stringify(square.stats()));

sep("the cache key is whatever you pass, so an object is a bad key");
const byObject = memoize((k) => `value for ${JSON.stringify(k)}`);
console.log("byObject({a:1})  ", byObject({ a: 1 }));
console.log("byObject({a:1})  ", byObject({ a: 1 }), "(a different object, so a miss)");
console.log("stats            ", JSON.stringify(byObject.stats()));

sep("a Map keyed on objects can be fixed by keying on a canonical string");
const byKey = memoize((k) => `value for ${JSON.stringify(k)}`);
const canonical = (o) => JSON.stringify(o, Object.keys(o).sort());
console.log("byKey(canonical) ", byKey(canonical({ a: 1 })));
console.log("byKey(canonical) ", byKey(canonical({ a: 1 })), "(now a hit)");
console.log("stats            ", JSON.stringify(byKey.stats()));

sep("and a cache never shrinks, which is the other half of the problem");
const unbounded = memoize((n) => n);
for (let i = 0; i < 5; i++) unbounded(i);
console.log("after 5 distinct keys, size", unbounded.stats().size);
console.log("there is no eviction here; a real cache needs a bound and a policy");

sep("a memoized function is not the same function, which matters for identity");
console.log("square === slowSquare", square === slowSquare);
console.log("square.name          ", JSON.stringify(square.name));
