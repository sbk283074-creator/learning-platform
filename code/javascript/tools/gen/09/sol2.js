// Exercise 2: three ways to ask about a key, and they answer different
// questions.
const sep = (t) => console.log("\n-- " + t);

const obj = { a: 1, toString: "mine" };
const bare = { a: 1 };

sep("a plain lookup cannot tell a value from an inherited one");
console.log("bare.toString      ", typeof bare.toString);
console.log("bare.a             ", bare.a);
console.log("bare.missing       ", bare.missing);

sep("`in` walks the prototype chain");
console.log('"a" in bare         ', "a" in bare);
console.log('"toString" in bare  ', "toString" in bare);
console.log('"missing" in bare   ', "missing" in bare);

sep("Object.hasOwn asks only about the object itself");
console.log('hasOwn(bare, "a")   ', Object.hasOwn(bare, "a"));
console.log('hasOwn(bare, "toString")', Object.hasOwn(bare, "toString"));
console.log('hasOwn(obj, "toString") ', Object.hasOwn(obj, "toString"));

sep("an own property shadows the inherited one");
console.log("obj.toString       ", obj.toString);
console.log("typeof it          ", typeof obj.toString);

sep("so the existence test depends on the question you meant");
for (const key of ["a", "toString", "missing"]) {
  console.log(
    key.padEnd(10),
    "in:", String(key in bare).padEnd(6),
    "hasOwn:", Object.hasOwn(bare, key)
  );
}

sep("and `in` on an array sees the indices, not the values");
const arr = ["x", "y"];
console.log("0 in arr           ", 0 in arr);
console.log('"0" in arr         ', "0" in arr);
console.log('"x" in arr         ', "x" in arr);
console.log('hasOwn(arr, "length")', Object.hasOwn(arr, "length"), "(own, but not enumerable)");
console.log("Object.keys(arr)   ", JSON.stringify(Object.keys(arr)));
