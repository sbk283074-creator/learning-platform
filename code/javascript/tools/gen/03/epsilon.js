// The error in 0.1 + 0.2 is one unit in the last place, roughly. So the
// test for "these are the same number" is "are they closer together than
// the noise floor", not "are they equal".
const sum = 0.1 + 0.2;
const expected = 0.3;

console.log(sum - expected);
console.log(Math.abs(sum - expected) < Number.EPSILON);

// Number.EPSILON is the gap between 1 and the next double up. It is the
// smallest relative difference two doubles can have at that magnitude.
console.log(Number.EPSILON);
console.log(1 + Number.EPSILON > 1);
console.log(1 + Number.EPSILON / 2 > 1);
