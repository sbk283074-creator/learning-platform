// A bare `.js` file with no `"type": "module"` nearby is CommonJS.  The
// runtime wraps it in a function, and hands it these five names.
const path = require("node:path");

console.log("typeof require    ", typeof require);
console.log("typeof module     ", typeof module);
console.log("typeof exports    ", typeof exports);
console.log("exports === module.exports", exports === module.exports);
console.log("typeof __filename ", typeof __filename);
console.log("typeof __dirname  ", typeof __dirname);
console.log("__filename is absolute ", path.isAbsolute(__filename));
console.log("its basename ends in .js", path.basename(__filename).endsWith(".js"));

console.log("exports starts empty", JSON.stringify(module.exports));
console.log("proto of exports  ", Object.getPrototypeOf(module.exports) === Object.prototype);

// The module body runs once, and the result is cached by resolved path --
// which is why the entry is already there while the body is still running.
console.log("require.cache has this file", Boolean(require.cache[__filename]));
