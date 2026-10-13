// if / else if / else, and the fact that the chain stops at the first true
// test -- which makes the order of the tests a design decision.
const sep = (t) => console.log("\n-- " + t);

function classify(n) {
  if (n < 0) return "negative";
  if (n === 0) return "zero";
  if (n < 10) return "small";
  return "large";
}

sep("classify");
for (const n of [-5, 0, 3, 42]) {
  console.log(String(n).padEnd(6), classify(n));
}

// The same tests, reordered.  42 is unaffected; 3 is not.
function classifyWrong(n) {
  if (n < 0) return "negative";
  if (n < 10) return "small";
  if (n === 0) return "zero";
  return "large";
}

sep("the same tests, one clause moved");
for (const n of [-5, 0, 3, 42]) {
  console.log(String(n).padEnd(6), classify(n).padEnd(10), classifyWrong(n));
}

sep("a guard clause instead of nesting");
function greet(user) {
  if (user == null) return "hello, guest";
  if (user.name === "") return "hello, nameless";
  return `hello, ${user.name}`;
}
console.log(greet(null));
console.log(greet({ name: "" }));
console.log(greet({ name: "Ada" }));
