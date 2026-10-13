// Declaration, expression, arrow -- and the one that is hoisted.
const sep = (t) => console.log("\n-- " + t);

sep("a declaration is hoisted with its body");
console.log("declared(2)".padEnd(20), declared(2));
function declared(n) {
  return n * 2;
}

sep("a var-bound expression is hoisted without its value");
try {
  console.log("expressed(2)".padEnd(20), expressed(2));
} catch (err) {
  console.log("expressed(2)".padEnd(20), `${err.constructor.name}: ${err.message}`);
}
var expressed = function (n) {
  return n * 2;
};
console.log("after the assignment".padEnd(20), expressed(2));

sep("three spellings, three names and arities");
function a(n) {
  return n + 1;
}
const b = function (n) {
  return n + 1;
};
const c = (n) => n + 1;
console.log("a(1) b(1) c(1)".padEnd(20), a(1), b(1), c(1));
console.log("typeof".padEnd(20), typeof a, typeof b, typeof c);
console.log("name".padEnd(20), a.name, b.name, c.name);
console.log("length".padEnd(20), a.length, b.length, c.length);
