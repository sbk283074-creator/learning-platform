// Exercise 2: reduce is not just a sum.  The same method builds a
// grouping, a maximum and a count.
const sep = (t) => console.log("\n-- " + t);

const rows = [
  { region: "north", units: 12 },
  { region: "south", units: 0 },
  { region: "north", units: 3 },
  { region: "east", units: 7 },
];

sep("group by a key");
const byRegion = rows.reduce((acc, r) => {
  (acc[r.region] ??= []).push(r.units);
  return acc;
}, {});
console.log("byRegion   ", JSON.stringify(byRegion));

sep("sum into the grouping in the same pass");
const totals = rows.reduce((acc, r) => {
  acc[r.region] = (acc[r.region] ?? 0) + r.units;
  return acc;
}, {});
console.log("totals     ", JSON.stringify(totals));

sep("a maximum needs an explicit seed, or the empty case throws");
const max = rows.reduce((best, r) => (r.units > best ? r.units : best), -Infinity);
console.log("max        ", max);
console.log("max of []  ", [].reduce((b, n) => (n > b ? n : b), -Infinity));
try {
  [].reduce((b, n) => (n > b ? n : b));
} catch (err) {
  console.log("without a seed", `${err.constructor.name}: ${err.message}`);
}

sep("and a count is a reduce with a predicate");
const zero = rows.reduce((n, r) => n + (r.units === 0 ? 1 : 0), 0);
console.log("zero rows  ", zero);

sep("the shape to avoid: reduce that mutates its accumulator argument");
const bad = rows.reduce((acc, r) => {
  acc.push(r.units);
  return acc;
}, []);
console.log("a fresh seed is safe", JSON.stringify(bad));
