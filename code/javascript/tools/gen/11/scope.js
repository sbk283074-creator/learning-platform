// var is function-scoped; let and const are block-scoped.  The difference
// is visible from outside the block.
const sep = (t) => console.log("\n-- " + t);

sep("var escapes a block, let does not");
{
  var leaked = "var";
  let kept = "let";
  console.log("inside, both  ", leaked, kept);
}
console.log("outside, var  ", leaked);
try {
  console.log(kept);
} catch (err) {
  console.log("outside, let  ", `${err.constructor.name}: ${err.message}`);
}

sep("so a var inside an if is visible after it");
function check(n) {
  if (n > 0) {
    var positive = true;
  }
  return positive;          // no error, because var is hoisted out
}
console.log("check(1)      ", check(1));

sep("and a let inside a loop is a new binding each pass");
for (let i = 0; i < 3; i++) {
  // i is recreated here; the copy below does not survive the iteration
  const doubled = i * 2;
  if (i === 2) console.log("last doubled  ", doubled);
}

sep("a var in a loop is one binding for the whole loop");
var seen = [];
for (var k = 0; k < 3; k++) {
  seen.push(k);
}
console.log("seen          ", JSON.stringify(seen));
console.log("k after loop  ", k);

sep("const means the binding cannot be reassigned, not that the value is frozen");
const arr = [1, 2];
arr.push(3);
console.log("arr after push", JSON.stringify(arr));
try {
  arr = [];
} catch (err) {
  console.log("arr = []      ", `${err.constructor.name}: ${err.message}`);
}

sep("a switch body is one block, so two cases cannot both declare the same let");
function pick(n) {
  switch (n) {
    case 1: {
      let v = "one";
      return v;
    }
    case 2: {
      let v = "two";
      return v;
    }
    default:
      return "other";
  }
}
console.log("pick(1) pick(2) pick(9)", pick(1), pick(2), pick(9));

sep("and a catch parameter is scoped to its own block");
try {
  throw new Error("boom");
} catch (err) {
  console.log("inside catch  ", err.message);
}
try {
  console.log(err);
} catch (err2) {
  console.log("outside catch ", `${err2.constructor.name}: ${err2.message}`);
}
