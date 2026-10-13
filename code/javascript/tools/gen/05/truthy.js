// Everything not on the previous list is truthy, including values people
// expect to be false.
const truthy = [
  ["[]", []],
  ["{}", {}],
  ['"0"', "0"],
  ['" "', " "],
  ['"false"', "false"],
  ["-1", -1],
  ["Infinity", Infinity],
  ["new Boolean(false)", new Boolean(false)],
  ["() => {}", () => {}],
  ['Symbol("x")', Symbol("x")],
];

for (const [label, value] of truthy) {
  console.log(`Boolean(${label})`.padEnd(28), Boolean(value));
}
