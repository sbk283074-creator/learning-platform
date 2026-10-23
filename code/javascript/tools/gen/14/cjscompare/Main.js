const counter = require("./counter.js");

console.log("initial          ", counter.count);
counter.inc();
counter.inc();
console.log("after two incs   ", counter.count, "<- the exported copy never moved");
console.log("the getter knows ", counter.peek());
console.log("so the object and its own field disagree");

// Re-requiring returns the same cached object, so it is the same snapshot.
const again = require("./counter.js");
console.log("require twice    ", again === counter);
console.log("and still        ", again.count);
