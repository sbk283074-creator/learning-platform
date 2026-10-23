// The rate is stored in micro-dollars -- millionths of a dollar -- so
// every value in the pipeline stays a whole number.
const rateMicros = 8575; // $0.008575
const units = 1000;

const totalMicros = rateMicros * units;
console.log(totalMicros);

// One conversion, one rounding rule, applied exactly once. Adding 5,000
// micros before the floor is half-up written in integers.
const cents = Math.floor((totalMicros + 5000) / 10000);
console.log(cents);
console.log((cents / 100).toFixed(2));

// The same loop, in cents, lands exactly where it should.
let acc = 0;
for (let i = 0; i < 10; i += 1) acc += 1;

console.log(acc, acc === 10);
