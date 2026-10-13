// Reading a key: dot, brackets, `in`, and the two questions they answer.
const sep = (t) => console.log("\n-- " + t);
const show = (label, v) => console.log(label.padEnd(38), String(v));

const obj = { a: 1, "two words": 2, 3: "three" };

sep("dot for a name you know, brackets for anything else");
show("obj.a", obj.a);
show('obj["two words"]', obj["two words"]);
show("obj[3]", obj[3]);
show("obj[1 + 2]", obj[1 + 2]);
show('obj["a"] === obj.a', obj["a"] === obj.a);

sep("a missing key is undefined, not an error");
show("obj.missing", obj.missing);
show("obj.a?.b", obj.a?.b);
try {
  obj.missing.b;
} catch (err) {
  show("obj.missing.b", `${err.constructor.name}: ${err.message}`);
}

sep("in walks the prototype chain; Object.hasOwn does not");
show('"a" in obj', "a" in obj);
show('"toString" in obj', "toString" in obj);
show('Object.hasOwn(obj, "a")', Object.hasOwn(obj, "a"));
show('Object.hasOwn(obj, "toString")', Object.hasOwn(obj, "toString"));

sep("delete removes an own property and reports success");
show("delete obj.a", delete obj.a);
show("Object.keys(obj)", JSON.stringify(Object.keys(obj)));
show('"a" in obj after delete', "a" in obj);

sep("deleting an inherited property does nothing at all");
const child = Object.create({ inherited: 1 });
show("child.inherited", child.inherited);
show("delete child.inherited", delete child.inherited);
show("child.inherited after", child.inherited);
