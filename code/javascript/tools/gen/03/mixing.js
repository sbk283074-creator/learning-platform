// BigInt and number are separate types with separate arithmetic. There is
// no implicit conversion in either direction, because either conversion
// would silently lose information in some cases.
const total = 1n + 1;
console.log(total);
