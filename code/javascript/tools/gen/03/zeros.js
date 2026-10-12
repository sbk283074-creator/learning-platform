// The three values that are not ordinary numbers.
console.log(1 / 0, -1 / 0, 0 / 0);
console.log(Number.isFinite(Infinity), Number.isFinite(1 / 0));

// There are two zeros. They compare equal but behave differently, and
// Object.is is the only built-in test that separates them.
console.log(0 === -0);
console.log(Object.is(0, -0));
console.log(1 / 0 === Infinity, 1 / -0 === -Infinity);

// Both of these produce the negative zero that === cannot see.
console.log(Object.is(-1 * 0, -0), Object.is(Math.round(-0.5), -0));

// Infinity absorbs anything finite, so Infinity + 1 is still Infinity.
// NaN contaminates instead: subtracting two infinities yields a NaN.
console.log(Infinity + 1, Infinity - Infinity, Infinity * 0);
