// 2^53 - 1 is the largest integer a double can hold with every integer
// below it also representable. Past it the gaps between representable
// numbers become wider than 1.
console.log(Number.MAX_SAFE_INTEGER);
console.log(2 ** 53);
console.log(Number.isSafeInteger(Number.MAX_SAFE_INTEGER));
console.log(Number.isSafeInteger(2 ** 53));

// So these two different expressions are the same number. The addition
// did not overflow; it rounded to the nearest representable value, which
// is the value it already had.
console.log(Number.MAX_SAFE_INTEGER + 1);
console.log(Number.MAX_SAFE_INTEGER + 2);
console.log(Number.MAX_SAFE_INTEGER + 1 === Number.MAX_SAFE_INTEGER + 2);

// And this literal cannot be stored at all. It is not a syntax error and
// it is not Infinity. It is quietly the wrong number.
console.log(9007199254740993);
console.log(9007199254740993 === 9007199254740992);
