// The four iteration methods, and what each one is for.
const sep = (t) => console.log("\n-- " + t);
const show = (label, v) => console.log(label.padEnd(32), String(v));

const nums = [3, 1, 4, 1, 5];

sep("map: one output per input, same length");
show("nums.map(x => x * 2)", JSON.stringify(nums.map((x) => x * 2)));
show("length unchanged", nums.map((x) => x * 2).length === nums.length);

sep("filter: fewer or equal, never more");
show("nums.filter(x => x > 2)", JSON.stringify(nums.filter((x) => x > 2)));
show("nums.filter(x => false)", JSON.stringify(nums.filter(() => false)));

sep("reduce: many in, one out");
show("with a seed", nums.reduce((acc, n) => acc + n, 0));
show("without a seed", nums.reduce((acc, n) => acc + n));
show("as a max", nums.reduce((best, n) => (n > best ? n : best), -Infinity));
show("as a count", nums.reduce((acc, n) => acc + (n > 2 ? 1 : 0), 0));

sep("forEach returns undefined, and that is the point");
show("nums.forEach(...)", nums.forEach(() => {}));
show("map returns", JSON.stringify([1].map((x) => x)));

sep("reduce on an empty array without a seed throws");
try {
  [].reduce((acc, n) => acc + n);
} catch (err) {
  show("[].reduce(...)", `${err.constructor.name}: ${err.message}`);
}
show("[].reduce(..., 0)", [].reduce((acc, n) => acc + n, 0));

sep("map does not skip holes, but forEach does -- see the pitfall");
show("[1, , 3].map(x => x * 2)", JSON.stringify([1, , 3].map((x) => x * 2)));
show("[1, , 3].filter(x => true)", JSON.stringify([1, , 3].filter(() => true)));
