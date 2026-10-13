import greetDefault, { VERSION, shout, peek } from "./mod.js";
import * as ns from "./mod.js";
import { greet as greetAgain } from "./barrel.js";

console.log("default          ", greetDefault("Ada"));
console.log("named VERSION    ", VERSION);
console.log("shout            ", shout("hi"));
console.log("peek             ", peek());

console.log("typeof ns.default", typeof ns.default);
console.log("namespace keys   ", JSON.stringify(Object.keys(ns).sort()));

console.log("re-exported      ", greetAgain("Ada"));
console.log("same function    ", greetAgain === greetDefault);
console.log("private stays    ", "hidden" in ns);
