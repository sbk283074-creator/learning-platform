// Exercise 1: what each declaration keyword scopes to.
const sep = (t) => console.log("\n-- " + t);

sep("var is function-scoped, let and const are block-scoped");
function fnScoped() {
  if (true) {
    var inFn = "var";
    let inBlock = "let";
  }
  return typeof inFn + " / " + typeof inBlock;
}
console.log("inside a function ", fnScoped());
try {
  inBlock;
} catch (err) {
  console.log("outside the block ", err.constructor.name);
}

sep("a bare block is a scope too");
{
  var leaked = "var";
  let kept = "let";
}
console.log("var escaped       ", leaked);
try {
  kept;
} catch (err) {
  console.log("let did not       ", err.constructor.name);
}

sep("const prevents reassignment, not mutation");
const arr = [1];
arr.push(2);
console.log("arr after push    ", JSON.stringify(arr));
try {
  arr = [3];
} catch (err) {
  console.log("arr = [3]         ", `${err.constructor.name}: ${err.message}`);
}

sep("and a loop creates a scope per iteration for let, but not for var");
let varCount = 0;
for (var i = 0; i < 3; i++) varCount += 1;
console.log("var i after loop  ", i, "iterations:", varCount);
let letCount = 0;
for (let j = 0; j < 3; j++) letCount += 1;
console.log("let j after loop  ", typeof j, "iterations:", letCount);

sep("a switch body is one block, so two cases cannot both declare the same let");
function pick(n) {
  switch (n) {
    case 1: {
      const label = "one";
      return label;
    }
    case 2: {
      const label = "two";
      return label;
    }
    default:
      return "other";
  }
}
console.log("pick(1) pick(2)   ", pick(1), pick(2));
