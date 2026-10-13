// The four loops, and when each is the right one.
const sep = (t) => console.log("\n-- " + t);

sep("for: a counter you control");
const squares = [];
for (let i = 1; i <= 5; i += 1) squares.push(i * i);
console.log("squares".padEnd(12), squares.join(" "));

sep("while: a condition, evaluated before the body");
let n = 27;
let steps = 0;
while (n !== 1 && steps < 200) {
  n = n % 2 === 0 ? n / 2 : 3 * n + 1;
  steps += 1;
}
console.log("collatz(27) steps".padEnd(20), steps);

sep("do..while: the body runs at least once");
let tries = 0;
let ok = false;
do {
  tries += 1;
  ok = tries >= 3;
} while (!ok);
console.log("tries".padEnd(12), tries);

sep("break and continue");
const found = [];
for (const x of [1, 2, 3, 4, 5, 6]) {
  if (x % 2 === 0) continue;
  if (x > 4) break;
  found.push(x);
}
console.log("odd, <=4".padEnd(12), found.join(" "));

sep("the off-by-one that ends the loop early");
let total = 0;
for (let i = 0; i < 5; i += 1) total += i;
console.log("0..4".padEnd(12), total);
let wrong = 0;
for (let i = 0; i <= 5; i += 1) wrong += i;
console.log("0..5".padEnd(12), wrong);
