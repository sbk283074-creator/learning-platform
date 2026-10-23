// A barrel file re-exports names from another module.  The default export
// has no name to re-export, so it has to be given one.
export { default as greet, VERSION, shout } from "./mod.js";
