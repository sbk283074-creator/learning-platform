// The complete list of falsy values.  There are exactly eight, and no
// object is among them -- not even an empty one.
const falsy = [
  ["false", false],
  ["0", 0],
  ["-0", -0],
  ["0n", 0n],
  ['""', ""],
  ["null", null],
  ["undefined", undefined],
  ["NaN", NaN],
];

for (const [label, value] of falsy) {
  console.log(`Boolean(${label})`.padEnd(20), Boolean(value));
}
console.log("how many".padEnd(20), falsy.length);
