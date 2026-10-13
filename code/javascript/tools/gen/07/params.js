// Parameters: defaults, rest, and the difference between an array and
// something that merely looks like one.
const sep = (t) => console.log("\n-- " + t);

function withDefaults(a, b = a * 2, c = 0) {
  return JSON.stringify([a, b, c]);
}

sep("a default may refer to an earlier parameter");
console.log("withDefaults(3)".padEnd(30), withDefaults(3));
console.log("withDefaults(3, 9)".padEnd(30), withDefaults(3, 9));
console.log("withDefaults(3, undefined, 7)".padEnd(30), withDefaults(3, undefined, 7));
console.log("withDefaults(3, null, 7)".padEnd(30), withDefaults(3, null, 7));

sep("a default fires on undefined, not on any falsy value");
function f(x = "default") {
  return x;
}
console.log("f(undefined)".padEnd(30), f(undefined));
console.log("f(null)".padEnd(30), f(null));
console.log("f(0)".padEnd(30), f(0));
console.log('f("")'.padEnd(30), JSON.stringify(f("")));
console.log("f(NaN)".padEnd(30), f(NaN));

sep("rest collects the tail into a real array");
function sum(...nums) {
  return nums.reduce((acc, n) => acc + n, 0);
}
console.log("sum()".padEnd(30), sum());
console.log("sum(1, 2, 3)".padEnd(30), sum(1, 2, 3));
console.log("sum.length".padEnd(30), sum.length);
console.log("Array.isArray(inside)".padEnd(30), Array.isArray([]));

sep("arguments is array-like, not an array");
function old() {
  console.log("typeof arguments".padEnd(30), typeof arguments);
  console.log("Array.isArray(arguments)".padEnd(30), Array.isArray(arguments));
  console.log("has .map".padEnd(30), typeof arguments.map);
  return Array.from(arguments).join(",");
}
console.log("old(1, 2, 3)".padEnd(30), old(1, 2, 3));

sep("a destructured parameter is a pattern, not a list");
function distance({ x: x1, y: y1 }, { x: x2, y: y2 } = { x: 0, y: 0 }) {
  return Math.hypot(x2 - x1, y2 - y1);
}
console.log("distance(a)".padEnd(30), distance({ x: 3, y: 4 }));
console.log("distance(a, b)".padEnd(30), distance({ x: 0, y: 0 }, { x: 3, y: 4 }));
