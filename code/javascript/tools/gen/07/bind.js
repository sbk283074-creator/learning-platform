"use strict";
// bind fixes arguments in order, which is what makes partial application
// work -- and also what limits it.
const sep = (t) => console.log("\n-- " + t);

function tag(prefix, glue, ...parts) {
  return prefix + parts.join(glue);
}

sep("bind with no arguments just fixes this");
const plain = tag.bind(null);
console.log("plain('a-', '-', 1, 2)".padEnd(30), plain("a-", "-", 1, 2));

sep("bind with leading arguments fixes them, left to right");
const log = tag.bind(null, "[app] ", " ");
console.log("log(1, 2, 3)".padEnd(30), log(1, 2, 3));
console.log("log('x')".padEnd(30), log("x"));

sep("you cannot leave a hole in the middle");
const glued = tag.bind(null, "P");
console.log("glued('-', 'x', 'y')".padEnd(30), glued("-", "x", "y"));

sep("so the hole goes last, and the wrapper fills it");
function partial(fn, ...fixed) {
  return (...rest) => fn(...fixed, ...rest);
}
const dashed = partial(tag, "[log] ", " | ");
console.log("dashed(1, 2)".padEnd(30), dashed(1, 2));
console.log("dashed()".padEnd(30), dashed());

sep("a bound function reports a smaller length");
console.log("tag.length".padEnd(30), tag.length);
console.log("log.length".padEnd(30), log.length);
console.log("tag.name / log.name".padEnd(30), tag.name, log.name);
