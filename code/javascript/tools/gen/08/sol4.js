// Exercise 4: find returns the element or undefined, and the caller has
// to decide what "not found" means.
const sep = (t) => console.log("\n-- " + t);

const users = [
  { id: 1, name: "Ada", active: true },
  { id: 2, name: "Bob", active: false },
  { id: 3, name: "Cid", active: true },
];

sep("find gives the element, findIndex gives the position");
console.log("find active      ", JSON.stringify(users.find((u) => u.active)));
console.log("findIndex active ", users.findIndex((u) => u.active));
console.log("find inactive    ", JSON.stringify(users.find((u) => !u.active)));
console.log("find missing     ", String(users.find((u) => u.id === 99)));

sep("the not-found value is undefined, which is also a legal absence");
const found = users.find((u) => u.id === 99);
console.log("typeof found     ", typeof found);
console.log("found?.name      ", String(found?.name));
console.log("the caller must decide: throw, default, or propagate");
function requireUser(id) {
  const u = users.find((x) => x.id === id);
  if (u === undefined) throw new Error(`no user ${id}`);
  return u;
}
try {
  requireUser(99);
} catch (err) {
  console.log("requireUser(99)  ", `${err.constructor.name}: ${err.message}`);
}
console.log("requireUser(1)   ", requireUser(1).name);

sep("filter is the version that returns all of them, including none");
console.log("filter active    ", users.filter((u) => u.active).map((u) => u.name).join(" "));
console.log("filter none      ", JSON.stringify(users.filter((u) => u.id === 99)));

sep("and the boolean predicates answer a different question");
console.log("some active      ", users.some((u) => u.active));
console.log("every active     ", users.every((u) => u.active));
console.log("some on []       ", [].some(() => true));
console.log("every on []      ", [].every(() => false));
