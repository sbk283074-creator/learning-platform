// `nope` is not exported by lib.js.  This is not a runtime `undefined`:
// the module graph is linked before anything runs, so the whole program
// fails to start.
import { nope } from "./lib.js";

console.log("this line never runs", nope);
