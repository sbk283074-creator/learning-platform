import { status, history, start, stop } from "./state.js";

console.log("initial        ", status);
start();
console.log("after start    ", status, "history:", JSON.stringify(history));
stop();
console.log("after stop     ", status, "history:", JSON.stringify(history));

// A snapshot opts out of liveness, which is how you keep an old value.
const snap = { status };
start();
console.log("the binding now", status);
console.log("the snapshot   ", snap.status, "(taken before the start)");

// The binding is live but read-only from this side.
try {
  status = "nope";
} catch (err) {
  console.log("write refused  ", `${err.constructor.name}: ${err.message}`);
}

// A const array is live *and* mutable -- the binding cannot be replaced,
// but the array it points at can still be pushed to.
console.log("history length ", history.length);
console.log("same array     ", history === (await import("./state.js")).history);
