import * as ns from "./mod.js";
import { bump } from "./mod.js";

console.log("keys            ", JSON.stringify(Object.keys(ns).sort()));
console.log("proto is null   ", Object.getPrototypeOf(ns) === null);
console.log("isSealed        ", Object.isSealed(ns));
console.log("isFrozen        ", Object.isFrozen(ns), "(yet every write fails)");

try {
  ns.PI = 0;
} catch (err) {
  console.log("write refused   ", `${err.constructor.name}: ${err.message}`);
}
try {
  ns.extra = 1;
} catch (err) {
  console.log("extend refused  ", `${err.constructor.name}: ${err.message}`);
}
try {
  delete ns.PI;
} catch (err) {
  console.log("delete refused  ", `${err.constructor.name}: ${err.message}`);
}

console.log("PI is still     ", ns.PI);
console.log("hasOwn PI       ", Object.hasOwn(ns, "PI"));

// The binding is still live: bump() changes what the namespace reports.
console.log("counter before  ", ns.counter);
bump();
console.log("counter after   ", ns.counter, "(the namespace is a live view)");
