"use strict";
// Exercise 2: what is hoisted, and what is only declared.
const sep = (t) => console.log("\n-- " + t);

sep("a function declaration is hoisted with its body");
console.log("called above its line:", declared());
function declared() {
  return "the whole function";
}

sep("a function expression assigned to var is not");
console.log("typeof expressed before:", typeof expressed);
try {
  expressed();
} catch (err) {
  console.log("expressed() before     ", err.constructor.name);
}
var expressed = function () {
  return "the value";
};
console.log("expressed() after      ", expressed());

sep("a let binding exists but cannot be read yet");
try {
  console.log(typeof later);
} catch (err) {
  console.log("typeof later           ", `${err.constructor.name}: ${err.message}`);
}
let later = 1;
console.log("later after its line   ", later);

sep("a class declaration is in the dead zone too");
try {
  new Widget();
} catch (err) {
  console.log("new Widget() before    ", `${err.constructor.name}: ${err.message}`);
}
class Widget {}

sep("and a function declaration inside a block is block-scoped in strict mode");
{
  function inner() {
    return "block only";
  }
  console.log("inside the block       ", inner());
}
try {
  inner();
} catch (err) {
  console.log("outside the block      ", `${err.constructor.name}: ${err.message}`);
}

sep("var hoists the binding, so the dead zone does not apply to it");
console.log("typeof v before        ", typeof v);
var v = "assigned";
console.log("v after                ", v);
