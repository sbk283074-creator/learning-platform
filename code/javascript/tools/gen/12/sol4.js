// Exercise 4: a closure used as a cache.  Every problem with memoisation
// is a cache problem rather than a closure problem.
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
const slowLen = (s) => {
  calls += 1;
  return s.length;
};
const fastLen = memoize(slowLen);

sep("a repeated argument does the work once");
console.log("fastLen('ab') ", fastLen("ab"), "calls:", calls);
console.log("fastLen('ab') ", fastLen("ab"), "calls:", calls);
console.log("fastLen('abc')", fastLen("abc"), "calls:", calls);
console.log("stats         ", JSON.stringify(fastLen.stats()));

sep("the key is whatever you pass, and Map compares objects by identity");
const byObj = memoize((o) => Object.keys(o).length);
console.log("byObj({a:1})  ", byObj({ a: 1 }));
console.log("byObj({a:1})  ", byObj({ a: 1 }), "(a new object, so a miss)");
console.log("stats         ", JSON.stringify(byObj.stats()));

sep("canonicalising the key first turns those into one entry");
const byKey = memoize((s) => s.length);
const canon = (o) => JSON.stringify(o, Object.keys(o).sort());
console.log("byKey(canon)  ", byKey(canon({ a: 1 })));
console.log("byKey(canon)  ", byKey(canon({ a: 1 })), "(a hit now)");
console.log("stats         ", JSON.stringify(byKey.stats()));

sep("the cache never shrinks, which is the half that bites in production");
const unbounded = memoize((n) => n);
for (let i = 0; i < 100; i++) unbounded(i);
console.log("100 distinct keys -> size", unbounded.stats().size);
console.log("a real cache needs a bound and an eviction policy");

sep("and the wrapped function is a different function");
console.log("fastLen === slowLen", fastLen === slowLen);
console.log("fastLen.name      ", JSON.stringify(fastLen.name));
