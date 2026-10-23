// Exercise 3: destructuring, from the simple case to the one that is
// hard to read.
const sep = (t) => console.log("\n-- " + t);

const person = { name: "Ada", age: 36, address: { city: "London", zip: "E1" }, tags: ["x", "y", "z"] };

sep("rename, default, and a missing key");
const { name: who, age: years, nickname = "none" } = person;
console.log("who, years, nickname", JSON.stringify([who, years, nickname]));

sep("a default fires on undefined, so null passes through");
const { note = "none", flag = false } = { note: null, flag: undefined };
console.log("note, flag          ", JSON.stringify([note, flag]));

sep("nested patterns need the whole path to exist");
try {
  const { phone: { number } } = person;
  console.log("number", number);
} catch (err) {
  console.log("without a guard     ", `${err.constructor.name}: ${err.message}`);
}
const { phone: { number } = { number: "n/a" } } = person;
console.log("with a default      ", number);

sep("rest collects the leftovers into a new object");
const { name: renamed, ...rest } = person;
console.log("renamed             ", renamed);
console.log("rest keys           ", JSON.stringify(Object.keys(rest)));
console.log("rest shares address ", rest.address === person.address);

sep("arrays destructure by position, and can swap in place");
const [first, , third, ...tail] = person.tags;
console.log("first, third, tail  ", JSON.stringify([first, third, tail]));
let a = 1;
let b = 2;
[a, b] = [b, a];
console.log("after the swap      ", JSON.stringify([a, b]));

sep("and a destructured parameter is a pattern, not a list");
function describe({ name: n, age: y = "?" } = {}) {
  return `${n} (${y})`;
}
console.log("describe(person)    ", describe(person));
console.log("describe()          ", describe());
console.log("describe({name:'B'})", describe({ name: "B" }));
