"use strict";
// The fix: keep the state in the closure, so no method needs `this` at
// all and detaching one is harmless.
const sep = (t) => console.log("\n-- " + t);

function makeRegistry() {
  const plugins = new Map();
  const api = {
    register(plugin) {
      plugins.set(plugin.name, plugin);
      return api;
    },
    runAll(input) {
      const out = [];
      for (const [name, plugin] of plugins) {
        out.push(`${name}: ${plugin.run(input)}`);
      }
      return out;
    },
    names() {
      return [...plugins.keys()];
    },
  };
  return api;
}

const registry = makeRegistry()
  .register({ name: "upper", run: (s) => s.toUpperCase() })
  .register({ name: "length", run: (s) => s.length });

sep("the same calls, the same results");
console.log("names()".padEnd(24), registry.names().join(", "));
for (const line of registry.runAll("hello")) console.log("  " + line);

sep("and detaching is now harmless, because there is no this");
const runAll = registry.runAll;
console.log("detached runAll".padEnd(24), runAll("hello").join(" | "));
const names = registry.names;
console.log("detached names".padEnd(24), names().join(", "));

sep("private state stays private");
console.log("Object.keys(api)".padEnd(24), Object.keys(registry).join(", "));
console.log('typeof registry.plugins'.padEnd(24), typeof registry.plugins);
