// Strings are immutable. Every method that looks like it changes one
// returns a new string and leaves the original alone.
const original = "hello";
const upper = original.toUpperCase();

console.log(original, upper);

// Padding, replacing and slicing all behave the same way.
const padded = original.padEnd(8, "!");
console.log(original, padded);

const replaced = original.replace("l", "L");
console.log(original, replaced);

// replace() takes the first match only, so a second call moves on.
console.log(replaced.replace("l", "L"));
