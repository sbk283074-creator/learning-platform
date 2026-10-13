// Exercise 3: one test for both absent values.
const isPresent = (x) => x != null;

const cases = [
  ["null", null],
  ["undefined", undefined],
  ["0", 0],
  ['""', ""],
  ["false", false],
  ["NaN", NaN],
];

for (const [label, value] of cases) {
  console.log(label.padEnd(12), isPresent(value));
}

console.log("null === undefined".padEnd(22), null === undefined);
console.log("null === null".padEnd(22), null === null);
