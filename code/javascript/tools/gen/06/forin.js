// for..in walks keys -- including inherited ones.  for..of walks values.
const sep = (t) => console.log("\n-- " + t);

const arr = ["a", "b", "c"];

sep("for..in over an array gives the indices, as strings");
const inKeys = [];
for (const k in arr) inKeys.push(`${k}:${typeof k}`);
console.log("for..in".padEnd(12), inKeys.join(" "));

sep("for..of gives the values");
const ofValues = [];
for (const v of arr) ofValues.push(v);
console.log("for..of".padEnd(12), ofValues.join(" "));

sep("for..in also sees inherited enumerable properties");
Object.prototype.extra = "inherited";
const obj = { a: 1, b: 2 };
const seen = [];
for (const k in obj) seen.push(k);
console.log("for..in".padEnd(12), seen.join(" "));
console.log("Object.keys".padEnd(12), Object.keys(obj).join(" "));
console.log("hasOwn(extra)".padEnd(12), Object.hasOwn(obj, "extra"));
delete Object.prototype.extra;

sep("a sparse array is not the same as an array of undefined");
const sparse = [1, , 3];
console.log("sparse.length".padEnd(12), sparse.length);
console.log("hole === undefined".padEnd(12), sparse[1] === undefined);
console.log("1 in sparse".padEnd(12), 1 in sparse);
const keys = [];
for (const k in sparse) keys.push(k);
console.log("for..in keys".padEnd(12), keys.join(" "));
console.log("for..of values".padEnd(12), [...sparse].map((v) => String(v)).join(" "));
console.log("JSON of it".padEnd(12), JSON.stringify(sparse));
