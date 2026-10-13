// Imports are resolved before any of this runs, and they are hoisted,
// so the order of these lines does not matter.
import { add, area, PI } from "./math.js";
import { add as plus } from "./math.js";
import * as math from "./math.js";

console.log("add(2, 3)        ", add(2, 3));
console.log("plus(2, 3)       ", plus(2, 3));
console.log("add === plus     ", add === plus);
console.log("PI               ", PI);
console.log("area(1)          ", area(1).toFixed(2));

console.log("namespace keys   ", JSON.stringify(Object.keys(math).sort()));
console.log("math.version     ", math.version);
console.log("math.helper()    ", math.helper());
console.log("'internal' in it ", "internal" in math);

// The namespace object is a strange object.  It has no prototype, it
// reports as sealed, and it refuses every write -- but Object.isFrozen
// is false, because the property descriptors claim `writable: true`.
console.log("getPrototypeOf   ", Object.getPrototypeOf(math));
console.log("isSealed         ", Object.isSealed(math));
console.log("isFrozen         ", Object.isFrozen(math));
console.log("descriptor of PI ", JSON.stringify(Object.getOwnPropertyDescriptor(math, "PI")));
try {
  math.PI = 0;
} catch (err) {
  console.log("writing PI       ", `${err.constructor.name}: ${err.message}`);
}
try {
  math.extra = 1;
} catch (err) {
  console.log("adding a key     ", `${err.constructor.name}: ${err.message}`);
}
console.log("PI is still      ", math.PI);
