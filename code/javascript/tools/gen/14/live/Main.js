import { count, inc, reset, peek } from "./counter.js";

console.log("initial          ", count);
inc();
inc();
console.log("after two incs   ", count);
console.log("peek() agrees    ", peek());
reset();
console.log("after reset      ", count);

// The binding is live, but it is read-only from this side.
try {
  count = 99;
} catch (err) {
  console.log("count = 99       ", `${err.constructor.name}: ${err.message}`);
}

// And a destructured copy is a snapshot, which is the way to opt out.
const snapshot = { count };
inc();
console.log("the binding now  ", count);
console.log("the snapshot     ", snapshot.count, "(taken before the inc)");
