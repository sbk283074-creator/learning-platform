// Exercise 5: flatten a nested structure, then dedupe it, then decide
// what "the same element" means.
const sep = (t) => console.log("\n-- " + t);

const nested = [1, [2, [3, [4, 4]]], [[2]], 1];

sep("flat with a depth, and flat with no limit");
console.log("flat()        ", JSON.stringify(nested.flat()));
console.log("flat(2)       ", JSON.stringify(nested.flat(2)));
console.log("flat(Infinity)", JSON.stringify(nested.flat(Infinity)));

sep("dedupe with a Set, which is the one-liner");
const flat = nested.flat(Infinity);
console.log("flat          ", JSON.stringify(flat));
console.log("[...new Set]  ", JSON.stringify([...new Set(flat)]));
console.log("lengths       ", flat.length, "->", new Set(flat).size);

sep("a Set uses SameValueZero, so the edge cases are the interesting ones");
console.log("new Set([NaN, NaN]).size", new Set([NaN, NaN]).size, "(NaN is one value)");
console.log("new Set([0, -0]).size   ", new Set([0, -0]).size, "(0 and -0 are one value)");
console.log("new Set([[1], [1]]).size", new Set([[1], [1]]).size, "(two different arrays)");

sep("so deduping objects needs a key, and the key is a design decision");
const records = [{ id: 1, n: "a" }, { id: 1, n: "b" }, { id: 2, n: "c" }];
const byId = [...new Map(records.map((r) => [r.id, r])).values()];
console.log("by id, last wins ", JSON.stringify(byId));
const firstWins = [];
const seen = new Set();
for (const r of records) {
  if (seen.has(r.id)) continue;
  seen.add(r.id);
  firstWins.push(r);
}
console.log("by id, first wins", JSON.stringify(firstWins));

sep("and flatMap is map plus a one-level flat, in a single pass");
console.log("[1,2].flatMap(x => [x, x])", JSON.stringify([1, 2].flatMap((x) => [x, x])));
console.log("with an empty array it drops the element", JSON.stringify([1, 2, 3].flatMap((x) => (x === 2 ? [] : [x]))));
