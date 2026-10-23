// A static import is resolved and evaluated before this file runs at all.
// A dynamic import is a function call, so it happens when you reach it.
console.log("before the dynamic import");

const mod = await import("./lazy.js");

console.log("after the dynamic import");
console.log("mod.name   ", mod.name);
console.log("mod.greet()", mod.greet());

// The module registry caches by specifier, so the second call is free and
// returns the very same namespace object.
const again = await import("./lazy.js");
console.log("same object", again === mod);

// A failed import rejects, so it is catchable -- unlike a static import,
// which fails before any of your code has a chance to run.
try {
  await import("./missing.js");
} catch (err) {
  console.log("missing    ", `${err.constructor.name}: ${err.code}`);
}
