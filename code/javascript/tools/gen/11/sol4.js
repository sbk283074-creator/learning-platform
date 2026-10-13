// Exercise 4: how many bindings a loop creates, and the workaround for
// when the loop variable has to be var.
const sep = (t) => console.log("\n-- " + t);

sep("var: one binding, so every closure sees the final value");
const varFns = [];
for (var i = 0; i < 3; i++) {
  varFns.push(() => i);
}
console.log("varFns()          ", JSON.stringify(varFns.map((f) => f())));
console.log("i afterwards      ", i);

sep("let: one binding per iteration, so each closure keeps its own");
const letFns = [];
for (let j = 0; j < 3; j++) {
  letFns.push(() => j);
}
console.log("letFns()          ", JSON.stringify(letFns.map((f) => f())));
console.log("typeof j after    ", typeof j, "(not declared out here)");

sep("the workaround when the variable must be var: a wrapper call");
const wrapped = [];
for (var k = 0; k < 3; k++) {
  wrapped.push(
    (function (n) {
      return function () {
        return n;
      };
    })(k)
  );
}
console.log("wrapped()         ", JSON.stringify(wrapped.map((f) => f())));

sep("or an arrow wrapper, which is the modern spelling of the same thing");
const arrowed = [];
for (var m = 0; m < 3; m++) {
  arrowed.push(((n) => () => n)(m));
}
console.log("arrowed()         ", JSON.stringify(arrowed.map((f) => f())));

sep("and for..of creates a fresh binding per iteration even with const");
const ofFns = [];
for (const item of ["a", "b", "c"]) {
  ofFns.push(() => item);
}
console.log("ofFns()           ", JSON.stringify(ofFns.map((f) => f())));

sep("which is why the bug is now rare, and still worth recognising");
const counters = [];
for (let n = 0; n < 3; n++) {
  counters.push(() => ++n);
}
console.log("first pass        ", JSON.stringify(counters.map((f) => f())));
console.log("second pass       ", JSON.stringify(counters.map((f) => f())));
