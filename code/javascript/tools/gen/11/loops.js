// The loop-variable question: how many bindings does a loop create?
// Nothing here depends on timing, so the answer is fixed.
const sep = (t) => console.log("\n-- " + t);

sep("var: one binding, shared by every closure the loop creates");
const varFns = [];
for (var i = 0; i < 3; i++) {
  varFns.push(() => i);
}
console.log("varFns()      ", JSON.stringify(varFns.map((f) => f())));
console.log("i after loop  ", i);

sep("let: one binding per iteration, so each closure keeps its own");
const letFns = [];
for (let j = 0; j < 3; j++) {
  letFns.push(() => j);
}
console.log("letFns()      ", JSON.stringify(letFns.map((f) => f())));
try {
  console.log(j);
} catch (err) {
  console.log("j after loop  ", err.constructor.name);
}

sep("each of those bindings is genuinely separate, and can be mutated");
const counters = [];
for (let k = 0; k < 3; k++) {
  counters.push(() => ++k);
}
console.log("first pass    ", JSON.stringify(counters.map((f) => f())));
console.log("second pass   ", JSON.stringify(counters.map((f) => f())));

sep("for..of and for..in also create a fresh binding per iteration");
const ofFns = [];
for (const item of ["a", "b", "c"]) {
  ofFns.push(() => item);
}
console.log("ofFns()       ", JSON.stringify(ofFns.map((f) => f())));

const inFns = [];
const obj = { a: 1, b: 2 };
for (const key in obj) {
  inFns.push(() => key);
}
console.log("inFns()       ", JSON.stringify(inFns.map((f) => f())));

sep("the classic workaround, for when the loop variable must be var");
const wrapped = [];
for (var m = 0; m < 3; m++) {
  wrapped.push(((n) => () => n)(m));
}
console.log("wrapped()     ", JSON.stringify(wrapped.map((f) => f())));

sep("and the same bug written with let is simply gone");
const direct = [];
for (let n = 0; n < 3; n++) {
  direct.push(() => n);
}
console.log("direct()      ", JSON.stringify(direct.map((f) => f())));
