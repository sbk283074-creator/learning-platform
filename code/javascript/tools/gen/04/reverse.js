// The classic "reverse a string" one-liner splits on code units.
const s = "a👍b";

// Spreading gives code points, so the emoji survives.
console.log([...s].reverse().join(""));

// split("") gives code units, so the two halves are swapped and the result
// is two lone surrogates that no longer form a character.
console.log(JSON.stringify(s.split("").reverse().join("")));
