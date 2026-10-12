// A metered service bills 1,000 units at $0.008575 each. The exact line
// total is $8.575, which rounds half-up to $8.58 -- 858 cents.
const rate = 0.008575;
const units = 1000;

// The double nearest to 0.008575 is a hair below it, and multiplying by
// 1,000 does not repair that. The product prints as 8.575; it is not.
const lineTotal = rate * units;
console.log(lineTotal);
console.log(lineTotal * 100);

// So the customer is charged 857 cents. One cent short, on every invoice,
// for as long as nobody reconciles the two systems.
console.log(Math.round(lineTotal * 100));

// Adding a cent ten times does not reach ten cents either.
let cents = 0;
for (let i = 0; i < 10; i += 1) cents += 0.01;

console.log(cents);
console.log(cents === 0.1);
