// Exercise 1: shorthand, computed keys, methods, and the depth of spread.
const sep = (t) => console.log("\n-- " + t);

const name = "Ada";
const role = "admin";
const field = "role";

sep("shorthand pulls the variable name, computed keys evaluate an expression");
const person = {
  name,
  [role]: true,
  [`is_${field}`]: true,
  "two words": 1,
  3: "three",
};
console.log("person          ", JSON.stringify(person));
console.log("keys            ", JSON.stringify(Object.keys(person)));

sep("three ways to write a method, and what each one has");
const obj = {
  shorthand() {
    return "shorthand";
  },
  expression: function () {
    return "expression";
  },
  arrow: () => "arrow",
};
console.log("all three       ", [obj.shorthand(), obj.expression(), obj.arrow()].join(", "));
console.log("shorthand.prototype", typeof obj.shorthand.prototype);
console.log("arrow.prototype    ", typeof obj.arrow.prototype);

sep("spread is one level deep");
const base = { a: 1, nested: { deep: true } };
const copy = { ...base, b: 2 };
console.log("copy            ", JSON.stringify(copy));
console.log("nested is shared", copy.nested === base.nested);
copy.nested.deep = false;
console.log("base.nested.deep now", base.nested.deep, "(it was true)");

sep("so a deep copy needs a real one");
const deep = structuredClone(base);
deep.nested.deep = "changed";
console.log("base after clone", JSON.stringify(base));
console.log("clone           ", JSON.stringify(deep));
console.log("nested still shared?", deep.nested === base.nested);
