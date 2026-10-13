// Exercise 1: predict which branch each value takes.
function classify(n) {
  if (n) return "truthy";
  return "falsy";
}
const cases = [
  ["0", 0],
  ["-0", -0],
  ["NaN", NaN],
  ['""', ""],
  ['"0"', "0"],
  ['" "', " "],
  ["[]", []],
  ["{}", {}],
  ["null", null],
  ["undefined", undefined],
  ["false", false],
];
for (const [label, v] of cases) {
  console.log(label.padEnd(12), classify(v));
}
