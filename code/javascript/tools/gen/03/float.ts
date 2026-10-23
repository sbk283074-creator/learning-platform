// TypeScript's number type is JavaScript's number type. It cannot tell
// you that this comparison is false, because both sides are number and
// the type is the same on both sides. Types catch the wrong *kind* of
// value, never the wrong *representation* of the right kind.
const sum: number = 0.1 + 0.2;
const expected: number = 0.3;

console.log(sum);
console.log(sum === expected);
console.log(Number.isInteger(sum));
