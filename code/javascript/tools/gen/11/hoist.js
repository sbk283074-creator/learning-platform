"use strict";
// What is hoisted, and what is not.  This file is deliberately arranged
// so every call appears before its declaration.  Strict mode matters for
// the last section: in sloppy mode a block-level function leaks out of
// its block through Annex B, and the demonstration would not throw.
const sep = (t) => console.log("\n-- " + t);

sep("a function declaration is hoisted whole, so this call works");
console.log("declared(2)      ", declared(2));

function declared(n) {
  return n * 2;
}

sep("a var is hoisted but its assignment is not, so it reads undefined");
console.log("before, typeof v ", typeof v);
var v = "assigned";
console.log("after, v         ", v);

sep("a function expression assigned to var is not callable early either");
console.log("typeof expressed ", typeof expressed);
var expressed = function (n) {
  return n + 1;
};
console.log("expressed(1)     ", expressed(1));

sep("a let or const is hoisted too, but sits in a dead zone until its line");
try {
  console.log(blocked);
} catch (err) {
  console.log("blocked          ", `${err.constructor.name}: ${err.message}`);
}
let blocked = "now alive";
console.log("blocked after    ", blocked);

sep("typeof does not save you from the dead zone -- unlike an undeclared name");
console.log("typeof undeclared", typeof neverDeclared);
try {
  console.log("typeof in TDZ    ", typeof blockedBefore);
} catch (err) {
  console.log("typeof in TDZ    ", `${err.constructor.name}: ${err.message}`);
}
let blockedBefore = 1;

sep("a class declaration is in the dead zone too, unlike a function");
try {
  new Widget();
} catch (err) {
  console.log("new Widget()     ", `${err.constructor.name}: ${err.message}`);
}
class Widget {}

sep("and a function declaration inside a block is block-scoped in strict mode");
{
  function inner() {
    return "block only";
  }
  console.log("inside the block ", inner());
}
try {
  console.log(inner());
} catch (err) {
  console.log("outside it       ", `${err.constructor.name}: ${err.message}`);
}
