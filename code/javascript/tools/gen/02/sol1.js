const samples = [
  ["0", 0],
  ["'0'", "0"],
  ["false", false],
  ["[]", []],
  ["{}", {}],
  ["null", null],
  ["undefined", undefined],
  ["NaN", NaN],
];

for (const [label, value] of samples) {
  console.log(`${label.padEnd(10)} -> ${typeof value}`);
}
