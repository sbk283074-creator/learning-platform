// Building arrays: flat, flatMap, from, of, and the constructors that
// do not do what they look like.
const sep = (t) => console.log("\n-- " + t);
const show = (label, v) => console.log(label.padEnd(38), JSON.stringify(v));

sep("flattening");
show("[[1, 2], [3]].flat()", [[1, 2], [3]].flat());
show("[[[1]], [[2]]].flat()", [[[1]], [[2]]].flat());
show("[[[1]], [[2]]].flat(2)", [[[1]], [[2]]].flat(2));
show("[1, [2, [3, [4]]]].flat(Infinity)", [1, [2, [3, [4]]]].flat(Infinity));

sep("flatMap is map then flat, in one pass");
show("[1, 2].map(x => [x, x])", [1, 2].map((x) => [x, x]));
show("[1, 2].flatMap(x => [x, x])", [1, 2].flatMap((x) => [x, x]));
show("[[1, 2], [3]].flatMap(x => x)", [[1, 2], [3]].flatMap((x) => x));

sep("Array.from builds from anything iterable or array-like");
show("Array.from('abc')", Array.from("abc"));
show("Array.from(new Set([1, 1, 2]))", Array.from(new Set([1, 1, 2])));
show("Array.from({ length: 3 }, (_, i) => i * i)", Array.from({ length: 3 }, (_, i) => i * i));
show("Array.from({ 0: 'a', length: 1 })", Array.from({ 0: "a", length: 1 }));

sep("Array.of takes arguments; new Array takes a length");
show("Array.of(3)", Array.of(3));
show("new Array(3)", new Array(3));
show("new Array(3).fill(0)", new Array(3).fill(0));
show("Array(3) is the same as new Array(3)", Array(3));

sep("at() counts from the end, and works on strings too");
show("[1, 2, 3].at(-1)", [1, 2, 3].at(-1));
show("[1, 2, 3].at(0)", [1, 2, 3].at(0));
show("[1, 2, 3].at(9)", [1, 2, 3].at(9));
