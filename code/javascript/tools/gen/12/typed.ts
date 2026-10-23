// Typing the state a closure holds, and a generic memoize whose cache
// keeps the return type instead of widening to `unknown`.
interface Counter {
  inc(): number;
  readonly value: number;
}

function makeCounter(start = 0): Counter {
  let n = start;
  return {
    inc: () => ++n,
    get value(): number {
      return n;
    },
  };
}

const c = makeCounter(10);
c.inc();
console.log("counter", c.value);

// A generic memoize: the cache is a Map<K, V>, so the result keeps its type.
function memoize<K, V>(fn: (key: K) => V): (key: K) => V {
  const cache = new Map<K, V>();
  return (key: K): V => {
    const hit = cache.get(key);
    if (hit !== undefined) {
      return hit;
    }
    const value = fn(key);
    cache.set(key, value);
    return value;
  };
}

let calls = 0;
const square = memoize((n: number): number => {
  calls += 1;
  return n * n;
});
console.log("square 4 then 4:", square(4), square(4), "calls:", calls);

// `readonly` on the captured array stops the closure mutating it, and the
// checker enforces that inside the closure body.
function summer(values: readonly number[]): () => number {
  return () => values.reduce((acc, n) => acc + n, 0);
}
console.log("summer", summer([1, 2, 3])());

// A closure returned from a generic function keeps the type parameter.
function firstOf<T>(items: readonly T[]): () => T | undefined {
  return () => items[0];
}
const first = firstOf(["a", "b"]);
console.log("firstOf", first(), typeof first());
