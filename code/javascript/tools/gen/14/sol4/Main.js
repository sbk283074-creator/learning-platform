// `import.meta` is the ESM replacement for the CommonJS globals, and the
// CommonJS globals are simply not defined in a module.
console.log("import.meta.url is a string", typeof import.meta.url);
console.log("it ends with Main.js       ", import.meta.url.endsWith("Main.js"));
console.log("it is a file: URL          ", import.meta.url.startsWith("file:"));

console.log("typeof __dirname           ", typeof __dirname, "(not defined in ESM)");
console.log("typeof __filename          ", typeof __filename);
console.log("typeof require             ", typeof require);
console.log("typeof module              ", typeof module);
console.log("typeof exports             ", typeof exports);

// A dynamic import is the ESM way to reach a builtin module.
const os = await import("node:os");
console.log("dynamic import of a builtin", typeof os.platform);
