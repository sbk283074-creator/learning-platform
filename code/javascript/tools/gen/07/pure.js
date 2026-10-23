"use strict";
// A pure function returns the same value for the same arguments and
// changes nothing.  Everything else is a side effect you have to track.
const sep = (t) => console.log("\n-- " + t);

sep("impure: same call, different answer");
let calls = 0;
function next() {
  calls += 1;
  return calls;
}
console.log("next() next() next()".padEnd(28), next(), next(), next());

sep("pure: the state is an argument");
function increment(state) {
  return { ...state, calls: state.calls + 1 };
}
const s0 = { calls: 0 };
const s1 = increment(s0);
const s2 = increment(s1);
console.log("s0".padEnd(28), JSON.stringify(s0));
console.log("s2".padEnd(28), JSON.stringify(s2));
console.log("s0 unchanged".padEnd(28), s0.calls === 0);

sep("mutating an argument is a side effect the caller sees");
function addBad(list, x) {
  list.push(x);
  return list.length;
}
function addGood(list, x) {
  return [...list, x].length;
}
const base = [1, 2];
console.log("addBad(base, 3)".padEnd(28), addBad(base, 3), "base is now", JSON.stringify(base));
const base2 = [1, 2];
console.log("addGood(base2, 3)".padEnd(28), addGood(base2, 3), "base2 is now", JSON.stringify(base2));

sep("and freezing does not help a nested object");
const cfg = Object.freeze({ retries: 1, nested: { depth: 2 } });
try {
  cfg.retries = 99;
} catch (err) {
  console.log("top level write".padEnd(28), `${err.constructor.name}: ${err.message}`);
}
cfg.nested.depth = 99;
console.log("nested.depth after a write".padEnd(28), cfg.nested.depth);
console.log("Object.isFrozen(cfg.nested)".padEnd(28), Object.isFrozen(cfg.nested));
