// sort compares strings by default and is stable, which makes the
// comparator the whole story.
const sep = (t) => console.log("\n-- " + t);
const show = (label, v) => console.log(label.padEnd(32), JSON.stringify(v));

const nums = [10, 9, 100, 1];

sep("the default comparison is on the string form");
show("[10,9,100,1].sort()", [...nums].sort());
show("with (a, b) => a - b", [...nums].sort((a, b) => a - b));
show("with (a, b) => b - a", [...nums].sort((a, b) => b - a));

sep("only the sign of the comparator's result matters");
show("(a, b) => a - b", [3, 1, 2].sort((a, b) => a - b));
show("(a, b) => 0", [3, 1, 2].sort(() => 0));
show("(a, b) => -1", [3, 1, 2].sort(() => -1));

sep("objects need a key extracted, and a total order");
const people = [
  { name: "Ada", age: 36 },
  { name: "Bob", age: 25 },
  { name: "Cid", age: 36 },
];
const byAge = people.slice().sort((a, b) => a.age - b.age);
show("by age", byAge.map((p) => `${p.name}:${p.age}`));
const byName = people.slice().sort((a, b) => a.name.localeCompare(b.name));
show("by name", byName.map((p) => p.name));

sep("sort is stable, so equal keys keep their input order");
show("input order", people.map((p) => p.name));
show("after sorting by age", byAge.map((p) => p.name));
