const samples = [
  ["a number", 42],
  ["a string", "text"],
  ["a boolean", true],
  ["undefined", undefined],
  ["null", null],
  ["a BigInt", 42n],
  ["a symbol", Symbol("tag")],
];

for (const [label, value] of samples) {
  console.log(`${label.padEnd(12)} typeof -> ${typeof value}`);
}
