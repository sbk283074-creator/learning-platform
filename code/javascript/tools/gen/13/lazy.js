// Generators are lazy, so an infinite one is usable as long as the
// consumer stops asking.
const sep = (t) => console.log("\n-- " + t);

let produced = 0;

function* naturals() {
  let n = 0;
  while (true) {
    produced += 1;
    yield n++;
  }
}

function* take(iterable, limit) {
  if (limit <= 0) return;
  let seen = 0;
  for (const value of iterable) {
    yield value;
    seen += 1;
    if (seen >= limit) return;      // stop before pulling one more
  }
}

sep("take asks for five and the infinite generator produces five");
console.log("take(naturals(), 5)", JSON.stringify([...take(naturals(), 5)]));
console.log("bodies run        ", produced);

sep("the same generator with a different limit costs a different amount");
produced = 0;
console.log("take(naturals(), 2)", JSON.stringify([...take(naturals(), 2)]));
console.log("bodies run        ", produced);

sep("a lazy pipeline does one element at a time, not one stage at a time");
produced = 0;
const pipeline = take(
  (function* () {
    for (const n of naturals()) {
      if (n % 2 === 0) yield n * 10;
    }
  })(),
  3
);
console.log("evens * 10        ", JSON.stringify([...pipeline]));
console.log("bodies run        ", produced, "(5 naturals for 3 evens)");

sep("by contrast, an eager version builds every intermediate array");
const eagerSource = Array.from({ length: 6 }, (_, i) => i);
const eager = eagerSource.filter((n) => n % 2 === 0).map((n) => n * 10).slice(0, 3);
console.log("eager result      ", JSON.stringify(eager));
console.log("and it had to know the length up front");

sep("takeWhile shows the other common shape");
function* takeWhile(iterable, keep) {
  for (const value of iterable) {
    if (!keep(value)) return;
    yield value;
  }
}
produced = 0;
console.log("takeWhile < 4     ", JSON.stringify([...takeWhile(naturals(), (n) => n < 4)]));
console.log("bodies run        ", produced, "(one extra, to discover the stop)");

sep("and a generator that is never consumed never runs at all");
produced = 0;
const unused = naturals();
console.log("bodies run        ", produced);
console.log("calling next() once makes it run once");
unused.next();
console.log("bodies run        ", produced);
