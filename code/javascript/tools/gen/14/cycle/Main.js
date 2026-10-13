// a.js imports b.js, and b.js imports a.js.  This works, because every
// cross-reference is inside a function body, so nothing is read until
// both modules have finished evaluating.
import { fromA, askB } from "./a.js";
import { fromB } from "./b.js";

console.log("fromA()  ", fromA());
console.log("fromB()  ", fromB());
console.log("askB()   ", askB());
