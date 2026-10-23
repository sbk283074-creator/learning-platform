// The fix: `let` turns the same typo into a crash, and the crash names
// the problem.  Then the correct version.
const sep = (t) => console.log("\n-- " + t);

const LIMIT = 100;

sep("with let, the typo is a dead-zone error instead of a wrong answer");
function checkLet(n) {
  if (n > limit) {
    return "too big";
  }
  let limit = LIMIT;
  return "ok";
}
try {
  checkLet(1000);
} catch (err) {
  console.log("checkLet(1000)", `${err.constructor.name}: ${err.message}`);
}

sep("with the name spelled correctly, both versions work");
function checkRight(n) {
  if (n > LIMIT) {
    return "too big";
  }
  return "ok";
}
console.log("checkRight(50)   ", checkRight(50));
console.log("checkRight(1000) ", checkRight(1000));

sep("and the declaration belongs above the guard it feeds");
function checkOrdered(n) {
  const limit = LIMIT;
  if (n > limit) {
    return "too big";
  }
  return "ok";
}
console.log("checkOrdered(50) ", checkOrdered(50));
console.log("checkOrdered(1000)", checkOrdered(1000));

sep("a linter catches the typo statically; the runtime only catches the let version");
console.log("no-undef would flag `limit` as an undeclared global reference");
