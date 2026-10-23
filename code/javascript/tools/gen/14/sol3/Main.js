const store = require("./store.js");

console.log("add            ", store.add("a"), store.add("b"));
console.log("list           ", JSON.stringify(store.list()));
console.log("count          ", store.count, "(a snapshot, never updated)");
console.log("list again     ", JSON.stringify(store.list()));

// require caches by resolved path, so the second call returns the very
// same object rather than re-running the module body.
const again = require("./store.js");
console.log("require twice  ", again === store);
console.log("and still      ", again.count);
console.log("but the closure sees the real list", JSON.stringify(again.list()));

// The fix for a live count is a function, not a property.
console.log("so expose a function instead", again.list().length);
