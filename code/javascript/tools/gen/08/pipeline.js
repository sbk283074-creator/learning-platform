// A sales report built by chaining array methods.  The chain is correct;
// one method in it is not the one the author thought.
const sep = (t) => console.log("\n-- " + t);
const show = (label, v) => console.log(label.padEnd(30), v);

const rows = [
  { region: "north", units: 12, price: 4.5 },
  { region: "south", units: 0, price: 9 },
  { region: "north", units: 3, price: 4.5 },
  { region: "east", units: 7, price: 2 },
];

const revenue = (r) => r.units * r.price;

sep("the chain, read left to right");
const total = rows
  .filter((r) => r.units > 0)
  .map(revenue)
  .reduce((acc, r) => acc + r, 0);
show("total revenue", total.toFixed(2));

sep("grouped by region");
const byRegion = {};
for (const row of rows) {
  byRegion[row.region] = (byRegion[row.region] ?? 0) + revenue(row);
}
show("byRegion", JSON.stringify(byRegion));

sep("now sort the rows for the report");
const sorted = rows.sort((a, b) => revenue(b) - revenue(a));
show("sorted === rows", sorted === rows);
show("sorted order", sorted.map((r) => r.region).join(" "));
show("rows order now", rows.map((r) => r.region).join(" "));

sep("and the grouping above was computed before the sort");
const regrouped = {};
for (const row of rows) {
  regrouped[row.region] = (regrouped[row.region] ?? 0) + revenue(row);
}
show("regrouped", JSON.stringify(regrouped));
show("byRegion is unaffected", JSON.stringify(byRegion));
