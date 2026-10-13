// Functions are values: they can be stored, passed, returned and named.
const sep = (t) => console.log("\n-- " + t);

const nums = [3, 1, 4, 1, 5, 9, 2, 6];
const isEven = (n) => n % 2 === 0;
const double = (n) => n * 2;
const add = (a, b) => a + b;

sep("named steps read better than one long chain of inline arrows");
console.log("filter -> map -> reduce".padEnd(28), nums.filter(isEven).map(double).reduce(add, 0));

sep("a comparator is just a function you supply");
console.log("default sort".padEnd(28), [...nums].sort().join(" "));
console.log("numeric sort".padEnd(28), [...nums].sort((a, b) => a - b).join(" "));
console.log("descending".padEnd(28), [...nums].sort((a, b) => b - a).join(" "));

sep("a function can return a function");
function multiplier(factor) {
  return (n) => n * factor;
}
const triple = multiplier(3);
console.log("triple(7)".padEnd(28), triple(7));
console.log("multiplier(10)(5)".padEnd(28), multiplier(10)(5));

sep("and it can be stored in a data structure");
const ops = {
  "+": (a, b) => a + b,
  "-": (a, b) => a - b,
  "*": (a, b) => a * b,
};
function calc(a, op, b) {
  const fn = Object.hasOwn(ops, op) ? ops[op] : null;
  return fn === null ? "unknown operator" : fn(a, b);
}
for (const op of ["+", "-", "*", "/"]) {
  console.log(`calc(7, "${op}", 3)`.padEnd(28), calc(7, op, 3));
}

sep("compose applies right to left");
const compose = (...fns) => (x) => fns.reduceRight((acc, fn) => fn(acc), x);
const inc = (n) => n + 1;
console.log("compose(inc, double)(5)".padEnd(28), compose(inc, double)(5));
console.log("double(inc(5))".padEnd(28), double(inc(5)));
