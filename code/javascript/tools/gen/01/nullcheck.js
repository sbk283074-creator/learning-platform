function isPlainObject(value) {
  return value !== null && typeof value === "object";
}

const samples = [
  ["null", null],
  ["{}", {}],
  ["[]", []],
  ["'text'", "text"],
];

for (const [label, value] of samples) {
  console.log(`${label.padEnd(8)} -> ${isPlainObject(value)}`);
}
