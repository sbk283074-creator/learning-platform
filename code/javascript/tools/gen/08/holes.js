// A hole in an array is not the same as an element holding undefined,
// and the difference shows up in map, forEach and JSON.
const sep = (t) => console.log("\n-- " + t);
const show = (label, v) => console.log(label.padEnd(34), String(v));

const sparse = [1, , 3];

sep("a hole has a length but no element");
show("sparse.length", sparse.length);
show("1 in sparse", 1 in sparse);
show("sparse[1]", sparse[1]);
show("sparse[1] === undefined", sparse[1] === undefined);

sep("the methods disagree about holes");
show("sparse.map(x => x * 2)", JSON.stringify(sparse.map((x) => x * 2)));
show("sparse.filter(() => true)", JSON.stringify(sparse.filter(() => true)));
show("Array.from(sparse)", JSON.stringify(Array.from(sparse)));
show("[...sparse]", JSON.stringify([...sparse]));
show("sparse.flat()", JSON.stringify(sparse.flat()));

sep("delete makes a hole; splice removes the element");
const a = [1, 2, 3];
delete a[1];
show("after delete a[1]", JSON.stringify(a));
show("a.length", a.length);
show("1 in a", 1 in a);

const b = [1, 2, 3];
b.splice(1, 1);
show("after splice(1, 1)", JSON.stringify(b));
show("b.length", b.length);

sep("and an explicit undefined is a real element");
const filled = [1, undefined, 3];
show("1 in filled", 1 in filled);
show("filled.map(x => x * 2)", JSON.stringify(filled.map((x) => x * 2)));
show("filled.filter(() => true)", JSON.stringify(filled.filter(() => true)));

sep("JSON shows null for NaN and for undefined alike, so it is a poor probe");
const text = (arr) => arr.map((v) => String(v)).join(" ");
show("sparse.map(x => x * 2) as text", text(Array.from(sparse.map((x) => x * 2))));
show("filled.map(x => x * 2) as text", text(filled.map((x) => x * 2)));
show("Array.from(sparse) as text", text(Array.from(sparse)));
show("Array.from(filled) as text", text(Array.from(filled)));
