// A limit check with a typo in the variable name.  `var` makes the typo
// harmless-looking and the answer wrong.
const sep = (t) => console.log("\n-- " + t);

const LIMIT = 100;

function check(n) {
  if (n > limit) {          // meant to be LIMIT
    return "too big";
  }
  var limit = LIMIT;        // hoisted to the top of check, so it is undefined up there
  return "ok";
}

sep("the guard is compared against undefined, so it never fires");
console.log("check(50)     ", check(50));
console.log("check(1000)   ", check(1000));
console.log("check(1e9)    ", check(1e9));

sep("and the declaration that should have caught it is below the guard");
console.log("the author expected a ReferenceError here, and got a wrong answer");

sep("the comparison is false for every number, because undefined coerces to NaN");
console.log("1000 > undefined        ", 1000 > undefined);
console.log("1000 > Number(undefined)", 1000 > Number(undefined));
console.log("NaN > anything is false ", NaN > 0, NaN > -1e9);
