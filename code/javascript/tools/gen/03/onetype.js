// JavaScript has exactly one number type. There is no int, no float,
// no double, no long. Every numeric literal you write is the same type.
console.log(typeof 42, typeof 42.5, typeof -0, typeof 1e100);

// So division is never integer division, and 7 / 2 is not 3.
console.log(7 / 2, 6 / 2, 1 / 3);

// 42.0 and 42 are the same value, and both are integers in the only
// sense that matters here: they have no fractional part.
console.log(Number.isInteger(42), Number.isInteger(42.5), Number.isInteger(42.0));

// Every numeric literal is a 64-bit IEEE 754 double, which means every
// whole number above 2^53 is a guess. A later section is about that gap.
console.log(2 ** 53, Number.MAX_SAFE_INTEGER);
