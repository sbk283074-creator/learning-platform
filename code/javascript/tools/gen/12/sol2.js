// Exercise 2: what a closure captures, and when a copy is needed.
const sep = (t) => console.log("\n-- " + t);

sep("the closure sees the variable, so a later write is visible");
let mode = "light";
const readMode = () => mode;
console.log("now            ", readMode());
mode = "dark";
console.log("after the write", readMode());

sep("a snapshot copies the value at creation time instead");
let theme = "light";
const snapshot = ((v) => () => v)(theme);
theme = "dark";
console.log("variable now   ", theme);
console.log("snapshot says  ", snapshot(), "(it kept the old value)");

sep("an object is captured by reference, so the caller can still change it");
function sumOf(nums) {
  return () => nums.reduce((a, b) => a + b, 0);
}
const nums = [1, 2];
const shared = sumOf(nums);
console.log("sum()          ", shared());

sep("copying inside the factory is the fix");
function sumOfCopy(nums) {
  const own = [...nums];
  return () => own.reduce((a, b) => a + b, 0);
}
const nums2 = [1, 2];
const shared2 = sumOf(nums2);
const copied = sumOfCopy(nums2);
nums2.push(3);
console.log("nums2 is now   ", JSON.stringify(nums2));
console.log("shared2        ", shared2(), "(the array changed under it)");
console.log("copied         ", copied(), "(the snapshot did not)");

sep("a `const` binding stops reassignment, not the change of a field");
const cfg = { debug: false };
const isDebug = () => cfg.debug;
cfg.debug = true;
console.log("isDebug()      ", isDebug(), "(the field changed)");
console.log("const forbids `cfg = ...`, not `cfg.debug = ...`");
