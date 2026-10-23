// Which array methods change the array and which return a new one.
const sep = (t) => console.log("\n-- " + t);
const show = (label, v) => console.log(label.padEnd(30), JSON.stringify(v));

sep("these change the array they are called on");
const a = [1, 2, 3];
show("push(4) returns", a.push(4));
show("a", a);
show("pop() returns", a.pop());
show("a", a);
show("shift() returns", a.shift());
show("a", a);
show("unshift(0) returns", a.unshift(0));
show("a", a);
show("splice(1, 1, 'x') returns", a.splice(1, 1, "x"));
show("a", a);

const b = [3, 1, 2];
show("b.reverse() returns b", b.reverse());
show("b", b);
show("b.sort() returns b", b.sort());
show("b", b);

sep("these return a new array and leave the original alone");
const c = [3, 1, 2];
show("c", c);
show("c.toSorted()", c.toSorted());
show("c.toReversed()", c.toReversed());
show("c.with(0, 9)", c.with(0, 9));
show("c.slice(0, 2)", c.slice(0, 2));
show("c.concat([4])", c.concat([4]));
show("c.map(x => x * 2)", c.map((x) => x * 2));
show("c", c);

sep("fill and copyWithin do mutate, despite the name looking harmless");
const d = [1, 2, 3, 4];
show("d.fill(0, 2) returns", d.fill(0, 2));
show("d", d);
