// A label names a loop, so break and continue can target the outer one.
const sep = (t) => console.log("\n-- " + t);

const grid = [
  [1, 2, 3],
  [4, 5, 6],
  [7, 8, 9],
];

sep("break only leaves the inner loop");
const visited = [];
for (const row of grid) {
  for (const cell of row) {
    visited.push(cell);
    if (cell === 5) break;
  }
}
console.log("stopped at 5".padEnd(16), visited.join(" "));

sep("a label leaves both");
const untilFive = [];
outer: for (const row of grid) {
  for (const cell of row) {
    untilFive.push(cell);
    if (cell === 5) break outer;
  }
}
console.log("break outer".padEnd(16), untilFive.join(" "));

sep("continue with a label skips the rest of the outer body");
const skipped = [];
rows: for (const row of grid) {
  for (const cell of row) {
    if (cell % 5 === 0) continue rows;
  }
  skipped.push(row.join(""));
}
console.log("rows with no multiple of 5".padEnd(30), JSON.stringify(skipped));
