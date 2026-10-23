// Key order, and the three views of an object.
const sep = (t) => console.log("\n-- " + t);
const show = (label, v) => console.log(label.padEnd(30), JSON.stringify(v));

const obj = { b: 2, a: 1, 2: "two", 1: "one" };

sep("integer-like keys come first, in ascending numeric order");
show("Object.keys", Object.keys(obj));
show("Object.values", Object.values(obj));
show("Object.entries", Object.entries(obj));

sep("everything else keeps insertion order");
const m = {};
m.z = 1;
m.y = 2;
m.x = 3;
show("keys", Object.keys(m));
m.z = 99;
show("after re-assigning z", Object.keys(m));

sep("a Map keeps insertion order for every key type");
const map = new Map([["b", 2], ["a", 1], [2, "two"], [1, "one"]]);
show("[...map.keys()]", [...map.keys()]);
show("map.get(1) / map.get('1')", [map.get(1), map.get("1")]);

sep("fromEntries reverses entries -- the way to build a lookup");
const pairs = [["a", 1], ["b", 2]];
show("Object.fromEntries(pairs)", Object.fromEntries(pairs));
show("Object.fromEntries(map)", Object.fromEntries(map));

sep("and entries round-trips through a transform");
const doubled = Object.fromEntries(
  Object.entries({ a: 1, b: 2 }).map(([k, v]) => [k, v * 2])
);
show("doubled", doubled);
