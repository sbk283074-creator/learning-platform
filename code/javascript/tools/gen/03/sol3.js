// Exercise 3: the integer that does not fit in a double, and the type
// that holds it exactly.
const asNumber = 9007199254740993;
const asBigInt = 9007199254740993n;

console.log(asNumber);
console.log(asBigInt);

// Converting the rounded double back to a BigInt does not recover the
// digits that were lost on the way in.
console.log(BigInt(asNumber) === asBigInt);
console.log(asBigInt - 1n);

console.log(Number.isSafeInteger(asNumber));
console.log(Number.isSafeInteger(Number(asBigInt)));
