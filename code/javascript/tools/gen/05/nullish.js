// The one comparison where == is the right tool: it is true for exactly
// null and undefined, and for nothing else -- not even for 0 or "".
function describe(value) {
  if (value == null) return "absent";
  if (typeof value === "string") return `text, length ${value.length}`;
  return `present: ${String(value)}`;
}

const cases = [
  ["null", null],
  ["undefined", undefined],
  ['""', ""],
  ["0", 0],
  ["NaN", NaN],
  ["false", false],
];

for (const [label, value] of cases) {
  console.log(label.padEnd(14), "->", describe(value));
}
console.log("(no argument)".padEnd(14), "->", describe());

console.log("null === undefined".padEnd(24), null === undefined);
console.log("null == undefined".padEnd(24), null == undefined);
