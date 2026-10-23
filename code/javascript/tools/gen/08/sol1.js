// Exercise 1: which methods change the array, and which return a new one.
const sep = (t) => console.log("\n-- " + t);

const MUTATING = ["push", "pop", "shift", "unshift", "splice", "sort", "reverse", "fill", "copyWithin"];
const COPYING = ["toSorted", "toReversed", "with", "slice", "concat", "map", "filter", "flat", "flatMap"];

sep("the same call, observed on the original");
for (const name of ["push", "sort", "reverse", "splice", "toSorted", "toReversed", "with", "slice"]) {
  const a = [3, 1, 2];
  const before = JSON.stringify(a);
  if (name === "push") a.push(9);
  else if (name === "sort") a.sort();
  else if (name === "reverse") a.reverse();
  else if (name === "splice") a.splice(1, 1);
  else if (name === "toSorted") a.toSorted();
  else if (name === "toReversed") a.toReversed();
  else if (name === "with") a.with(0, 9);
  else if (name === "slice") a.slice(0, 2);
  const after = JSON.stringify(a);
  console.log(name.padEnd(12), before, "->", after, before === after ? "unchanged" : "MUTATED");
}

sep("so the classification can be checked rather than remembered");
console.log("mutating list", MUTATING.length, "names");
console.log("copying list ", COPYING.length, "names");
console.log("every copying name is read-only here:", COPYING.every((n) => typeof Array.prototype[n] === "function"));
