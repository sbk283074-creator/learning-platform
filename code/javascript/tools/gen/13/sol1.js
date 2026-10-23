// Exercise 1: an object that is iterable, and what that buys.
const sep = (t) => console.log("\n-- " + t);

function makeRange(from, to, step = 1) {
  return {
    from,
    to,
    step,
    [Symbol.iterator]() {
      let current = from;
      const last = to;
      const stride = step;
      return {
        next() {
          const past = stride > 0 ? current > last : current < last;
          if (past) {
            return { value: undefined, done: true };
          }
          const value = current;
          current += stride;
          return { value, done: false };
        },
        [Symbol.iterator]() {
          return this;
        },
      };
    },
  };
}

sep("for..of, spread, Array.from and destructuring all work");
console.log("[...range]      ", JSON.stringify([...makeRange(1, 4)]));
console.log("Array.from      ", JSON.stringify(Array.from(makeRange(1, 4))));
const [a, b] = makeRange(5, 9);
console.log("destructuring   ", a, b);

sep("a step is just arithmetic inside the iterator");
console.log("step 2          ", JSON.stringify([...makeRange(0, 6, 2)]));
console.log("step -1         ", JSON.stringify([...makeRange(3, 1, -1)]));

sep("each iteration asks for a fresh iterator, so nothing is used up");
console.log("first pass      ", JSON.stringify([...makeRange(1, 3)]));
console.log("second pass     ", JSON.stringify([...makeRange(1, 3)]));

sep("but a stored iterator is a cursor, and a cursor moves");
const cursor = makeRange(1, 3)[Symbol.iterator]();
console.log("next()          ", JSON.stringify(cursor.next()));
console.log("next()          ", JSON.stringify(cursor.next()));
console.log("spread the rest ", JSON.stringify([...cursor]), "(it continued)");

sep("an iterator must be iterable itself, or for..of cannot use it");
const it = makeRange(1, 2)[Symbol.iterator]();
console.log("it[Symbol.iterator]() === it", it[Symbol.iterator]() === it);
