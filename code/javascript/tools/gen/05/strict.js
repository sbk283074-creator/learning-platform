// === and Object.is agree on everything except NaN and -0.  Those two
// exceptions are the entire difference between them.
const rows = [
  ["NaN === NaN", NaN === NaN],
  ["Object.is(NaN, NaN)", Object.is(NaN, NaN)],
  ["0 === -0", 0 === -0],
  ["Object.is(0, -0)", Object.is(0, -0)],
  ["1 / 0", 1 / 0],
  ["1 / -0", 1 / -0],
];

for (const [label, value] of rows) {
  console.log(label.padEnd(22), String(value));
}
