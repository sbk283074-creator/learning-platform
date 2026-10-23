// Exercise 4: the order Object.keys returns, and why it is not
// insertion order.
const sep = (t) => console.log("\n-- " + t);

sep("integer-like keys come first, in ascending numeric order");
const obj = { b: 2, a: 1, 10: "ten", 2: "two", "-1": "minus", "01": "leading zero" };
console.log("Object.keys      ", JSON.stringify(Object.keys(obj)));
console.log("values           ", JSON.stringify(Object.values(obj)));
console.log("entries          ", JSON.stringify(Object.entries(obj)));

sep("which keys count as integer-like, tested beside an ordinary key");
for (const key of ["1", "01", "-1", "1.5", "1e2", " 1", "1 "]) {
  const o = { z: 0, [key]: 1 };
  const keys = Object.keys(o);
  console.log(`  ${JSON.stringify(key).padEnd(8)}`, JSON.stringify(keys), keys[0] === key ? "integer-like" : "ordinary");
}

sep("everything else keeps insertion order, and re-assigning does not move it");
const m = {};
m.z = 1;
m.y = 2;
m.x = 3;
console.log("after three adds ", JSON.stringify(Object.keys(m)));
m.z = 99;
console.log("after re-assign  ", JSON.stringify(Object.keys(m)));
delete m.y;
m.y = 4;
console.log("after delete+add ", JSON.stringify(Object.keys(m)));

sep("a Map keeps insertion order for every key type, integers included");
const map = new Map([["b", 1], ["a", 2], [10, 3], [2, 4]]);
console.log("[...map.keys()]  ", JSON.stringify([...map.keys()]));
console.log("map.get(2)       ", map.get(2));
console.log('map.get("2")     ', map.get("2"));
console.log("so a Map is the ordered one; an object is the sorted-ish one");
