const primitives = [
  ["string", "text"],
  ["number", 42],
  ["bigint", 42n],
  ["boolean", true],
  ["undefined", undefined],
  ["symbol", Symbol("tag")],
  ["null", null],
];

for (const [name, value] of primitives) {
  console.log(`${name.padEnd(10)} typeof ${typeof value}`);
}
