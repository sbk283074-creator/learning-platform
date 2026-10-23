// The pitfall: a generator function is still a function.  Passing one as a
// callback does not yield values into the caller -- it returns an iterator.
const sep = (t) => console.log("\n-- " + t);

const items = [1, 2, 3];

sep("a generator passed to map produces generators, not values");
const wrong = items.map(function* (n) {
  yield n * 2;
});
console.log("typeof wrong[0]", typeof wrong[0]);
console.log("wrong.length   ", wrong.length, "(three iterators, not three values)");
console.log("JSON sees      ", JSON.stringify(wrong), "(an iterator has no properties)");

sep("the values are inside those iterators, one spread away");
console.log("spread each    ", JSON.stringify(wrong.map((g) => [...g])));
console.log("spread again   ", JSON.stringify(wrong.map((g) => [...g])), "(used up)");

sep("yield in an ordinary callback is a parse error, not a runtime bug");
console.log("items.forEach(function (n) { yield n; })  // SyntaxError, before anything runs");

sep("a for..of inside the generator body is the shape that works");
function* doubled(list) {
  for (const n of list) {
    yield n * 2;
  }
}
console.log("doubled        ", JSON.stringify([...doubled(items)]));
