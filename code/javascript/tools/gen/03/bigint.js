// A BigInt is an arbitrary-precision integer. Write it with a trailing n,
// or call BigInt(). It is a different type, not a bigger double.
const huge = 9007199254740993n;

console.log(huge);
console.log(huge + 1n);
console.log(typeof huge);
console.log(2n ** 64n);
console.log(2n ** 128n);

// Comparison against a number works, because there is nothing to lose.
console.log(huge > Number.MAX_SAFE_INTEGER);

// A double can hold 2^53 exactly. Add one as a BigInt and you reach the
// value a double cannot.
console.log(BigInt(9007199254740992) + 1n);
console.log(Number(huge));
