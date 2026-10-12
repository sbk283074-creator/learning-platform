// The same mistake, caught before the program ever runs. TypeScript knows
// bigint and number are different types and refuses the operator outright.
const total: bigint = 1n + 1;
console.log(total);
