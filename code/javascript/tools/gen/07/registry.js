"use strict";
// A plugin registry.  It stores state on `this`, chains with `this`, and
// works perfectly -- until a method is handed to something else.
const sep = (t) => console.log("\n-- " + t);

function makeRegistry() {
  return {
    plugins: new Map(),
    register(plugin) {
      this.plugins.set(plugin.name, plugin);
      return this;
    },
    runAll(input) {
      const out = [];
      for (const [name, plugin] of this.plugins) {
        out.push(`${name}: ${plugin.run(input)}`);
      }
      return out;
    },
    names() {
      return [...this.plugins.keys()];
    },
  };
}

const registry = makeRegistry()
  .register({ name: "upper", run: (s) => s.toUpperCase() })
  .register({ name: "length", run: (s) => s.length });

sep("called on the object, everything works");
console.log("names()".padEnd(24), registry.names().join(", "));
for (const line of registry.runAll("hello")) console.log("  " + line);

sep("handed to something that calls it bare, it does not");
const runAll = registry.runAll;
try {
  runAll("hello");
} catch (err) {
  console.log("detached runAll".padEnd(24), `${err.constructor.name}: ${err.message}`);
}

sep("the same method, correctly bound, works again");
const bound = registry.runAll.bind(registry);
console.log("bound('hi')".padEnd(24), bound("hi").join(" | "));
