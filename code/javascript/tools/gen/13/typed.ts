// Typing iterators and generators: the yielded type, the returned type
// and the type the caller sends in are three separate parameters.
function* range(from: number, to: number): Generator<number, string, void> {
  for (let n = from; n <= to; n++) {
    yield n;
  }
  return "exhausted";
}

const it = range(1, 3);
console.log("first next()", JSON.stringify(it.next()));
const all: number[] = [...range(1, 3)];
console.log("spread", all.join(" "));

// `Iterable<T>` is the interface a `for..of` needs, so a function can
// accept an array, a Set or a generator without caring which.
function sum(values: Iterable<number>): number {
  let total = 0;
  for (const v of values) {
    total += v;
  }
  return total;
}
console.log("sum array", sum([1, 2, 3]));
console.log("sum set", sum(new Set([1, 1, 2])));
console.log("sum generator", sum(range(1, 4)));

// A generator that never returns is typed `Generator<T, never, void>`.
function* repeat<T>(value: T): Generator<T, never, void> {
  while (true) {
    yield value;
  }
}

function take<T>(source: Iterable<T>, n: number): T[] {
  const out: T[] = [];
  for (const v of source) {
    if (out.length >= n) break;
    out.push(v);
  }
  return out;
}
console.log("take from an infinite generator", take(repeat("x"), 3).join(""));
console.log("take from an array", take([1, 2, 3, 4], 2).join(" "));

// A readonly array is still iterable, so it satisfies Iterable<number>.
const frozen: readonly number[] = [10, 20];
console.log("sum readonly", sum(frozen));

// And the generator's return value has its own type, which the checker
// only gives you when you drive it by hand.
const driven = range(1, 1);
driven.next();
const finished: IteratorResult<number, string> = driven.next();
console.log("finished", finished.done, finished.value);
