// Exercise 1: predict what each of these prints, then check.
const sep = (t) => console.log("\n-- " + t);

sep("hoisted");
console.log("declared()".padEnd(22), declared());
function declared() {
  return "the whole function";
}

sep("var-bound, before its assignment");
console.log("typeof expressed".padEnd(22), typeof expressed);
try {
  expressed();
} catch (err) {
  console.log("expressed()".padEnd(22), err.constructor.name);
}
var expressed = function () {
  return "the value";
};

sep("let-bound, before its declaration");
try {
  console.log(typeof later);
} catch (err) {
  console.log("typeof later".padEnd(22), `${err.constructor.name}: ${err.message}`);
}
let later = 1;
console.log("after".padEnd(22), later);
