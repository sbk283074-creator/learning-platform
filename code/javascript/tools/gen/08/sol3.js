// Exercise 3: a comparator for numbers, one for strings, and one for a
// record with two keys where the tie-break is the point.
const sep = (t) => console.log("\n-- " + t);

const nums = [10, 9, 100, 1, 9];

sep("the default comparison is on the string form");
console.log("default      ", [...nums].sort().join(" "));
console.log("numeric      ", [...nums].sort((a, b) => a - b).join(" "));
console.log("descending   ", [...nums].sort((a, b) => b - a).join(" "));

sep("localeCompare is the comparator for text");
const words = ["b", "A", "a", "B", "ä"];
console.log("default      ", [...words].sort().join(" "));
console.log("localeCompare", [...words].sort((a, b) => a.localeCompare(b)).join(" "));
console.log("so use a key extractor when the case should not matter");
console.log("by lowercased", [...words].sort((a, b) => a.toLowerCase().localeCompare(b.toLowerCase())).join(" "));

sep("a two-key comparator, and the tie-break is why it exists");
const people = [
  { name: "Cid", age: 36 },
  { name: "Ada", age: 36 },
  { name: "Bob", age: 25 },
];
const byAgeThenName = (a, b) => a.age - b.age || a.name.localeCompare(b.name);
console.log("age, then name", people.map((p) => `${p.name}:${p.age}`).sort().join(" "));
const sorted = [...people].sort(byAgeThenName);
console.log("byAgeThenName ", sorted.map((p) => `${p.name}:${p.age}`).join(" "));
console.log("without a tie-break, the order of equals is whatever the engine did");
console.log("age only      ", [...people].sort((a, b) => a.age - b.age).map((p) => p.name).join(" "));
