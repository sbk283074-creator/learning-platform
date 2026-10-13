// Object literals: shorthand, computed keys, methods and spread.
const sep = (t) => console.log("\n-- " + t);
const show = (label, v) => console.log(label.padEnd(30), JSON.stringify(v));

const name = "Ada";
const age = 36;
const key = "role";

sep("shorthand and computed keys");
const person = { name, age, [key]: "admin", [`is_${key}`]: true };
show("person", person);

sep("three ways to write a method");
const obj = {
  a() {
    return "shorthand";
  },
  b: function () {
    return "expression";
  },
  c: () => "arrow",
};
show("[a(), b(), c()]", [obj.a(), obj.b(), obj.c()]);
show("obj.a has a prototype", typeof obj.a.prototype);
show("obj.c has one", typeof obj.c.prototype);

sep("spread copies own enumerable properties, and only one level");
const base = { a: 1, nested: { deep: true } };
const copy = { ...base, b: 2 };
show("copy", copy);
copy.nested.deep = false;
show("base.nested.deep", base.nested.deep);
show("copy.nested === base.nested", copy.nested === base.nested);

sep("later keys win, and Object.assign follows the same rule");
show("{ ...base, a: 9 }", { ...base, a: 9 });
show("Object.assign({}, base, { a: 9 })", Object.assign({}, base, { a: 9 }));
show("spread ignores inherited keys", { ...Object.create({ inherited: 1 }), own: 2 });
