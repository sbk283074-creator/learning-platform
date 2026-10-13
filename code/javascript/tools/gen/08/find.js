// Searching: the strict-equality methods and the predicate methods.
const sep = (t) => console.log("\n-- " + t);
const show = (label, v) => console.log(label.padEnd(34), String(v));

const nums = [3, 1, 4, 1, 5, NaN];

sep("by value, with === underneath");
show("indexOf(1)", nums.indexOf(1));
show("lastIndexOf(1)", nums.lastIndexOf(1));
show("indexOf(9)", nums.indexOf(9));
show("indexOf(NaN)", nums.indexOf(NaN));
show("includes(NaN)", nums.includes(NaN));

sep("by predicate, which returns the element or undefined");
show("find(x => x > 3)", nums.find((x) => x > 3));
show("findLast(x => x > 3)", nums.findLast((x) => x > 3));
show("find(x => x > 99)", nums.find((x) => x > 99));
show("findIndex(x => x > 99)", nums.findIndex((x) => x > 99));
show("findLastIndex(x => x > 3)", nums.findLastIndex((x) => x > 3));

sep("the boolean predicates");
show("some(x => x > 4)", nums.some((x) => x > 4));
show("every(x => x > 0)", nums.every((x) => x > 0));
show("some(x => x > 99)", nums.some((x) => x > 99));
show("every(x => x > 99)", nums.every((x) => x > 99));

sep("and the empty-array defaults, which are chosen to be useful");
show("[].some(x => true)", [].some(() => true));
show("[].every(x => false)", [].every(() => false));
show("[].find(x => true)", [].find(() => true));
