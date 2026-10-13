// Destructuring: renaming, defaults, nesting and rest.
const sep = (t) => console.log("\n-- " + t);
const show = (label, v) => console.log(label.padEnd(34), JSON.stringify(v));

const person = { name: "Ada", age: 36, address: { city: "London", zip: "E1" } };

sep("the basics, with renaming and a default");
const { name, age: years, missing = "n/a" } = person;
show("[name, years, missing]", [name, years, missing]);

sep("nested, and a default on the whole object");
const { address: { city, country = "UK" } } = person;
show("[city, country]", [city, country]);
const { phone: { number } = { number: "none" } } = person;
show("phone.number", number);

sep("a default fires on undefined, so null still comes through");
const { nickname = "anon", note = "none" } = { nickname: null };
show("[nickname, note]", [nickname, note]);

sep("rest collects what you did not name");
const { name: renamed, ...rest } = person;
show("[renamed, rest]", [renamed, rest]);

sep("destructuring in a parameter list");
function greet({ name: who, age = "?" } = {}) {
  return `${who} (${age})`;
}
show("greet(person)", greet(person));
show("greet()", greet());
show("greet({ name: 'Bob' })", greet({ name: "Bob" }));

sep("arrays destructure by position, and can swap in place");
let x = 1;
let y = 2;
[x, y] = [y, x];
show("after the swap", [x, y]);
const [first, , third, ...tail] = [10, 20, 30, 40, 50];
show("[first, third, tail]", [first, third, tail]);
