// Exercise 4: a labelled search that stops as soon as it finds a match.
const grid = [
  ["a", "b", "c"],
  ["d", "e", "f"],
  ["g", "h", "i"],
];

function find(target) {
  let at = null;
  search: for (let r = 0; r < grid.length; r += 1) {
    for (let c = 0; c < grid[r].length; c += 1) {
      if (grid[r][c] === target) {
        at = { row: r, col: c };
        break search;
      }
    }
  }
  return at;
}

for (const t of ["a", "e", "i", "z"]) {
  console.log(t.padEnd(4), "->", JSON.stringify(find(t)));
}
