// Exercise 2: the same dispatch without a switch.
const table = new Map([
  ["inc", (n) => n + 1],
  ["dec", (n) => n - 1],
  ["double", (n) => n * 2],
]);

function apply(op, n) {
  const fn = table.get(op);
  return fn === undefined ? null : fn(n);
}

for (const op of ["inc", "dec", "double", "toString", "__proto__"]) {
  console.log(op.padEnd(12), "->", apply(op, 10));
}
console.log("table.size".padEnd(12), table.size);
