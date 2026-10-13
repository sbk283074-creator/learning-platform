// The fix: toSorted instead of sort, and one pass instead of three.
const sep = (t) => console.log("\n-- " + t);
const show = (label, v) => console.log(label.padEnd(30), v);

const rows = [
  { region: "north", units: 12, price: 4.5 },
  { region: "south", units: 0, price: 9 },
  { region: "north", units: 3, price: 4.5 },
  { region: "east", units: 7, price: 2 },
];

const revenue = (r) => r.units * r.price;

sep("one pass builds the total and the grouping together");
const { total, byRegion, skipped } = rows.reduce(
  (acc, row) => {
    const r = revenue(row);
    acc.total += r;
    acc.byRegion[row.region] = (acc.byRegion[row.region] ?? 0) + r;
    if (row.units === 0) acc.skipped += 1;
    return acc;
  },
  { total: 0, byRegion: {}, skipped: 0 }
);
show("total revenue", total.toFixed(2));
show("byRegion", JSON.stringify(byRegion));
show("zero-unit rows", skipped);

sep("toSorted leaves the input alone");
const sorted = rows.toSorted((a, b) => revenue(b) - revenue(a));
show("sorted[0].region", sorted[0].region);
show("rows[0].region", rows[0].region);
show("sorted === rows", sorted === rows);

sep("and the original order is still there for anything that needs it");
show("rows in input order", rows.map((r) => r.region).join(" "));
show("sorted order", sorted.map((r) => r.region).join(" "));
