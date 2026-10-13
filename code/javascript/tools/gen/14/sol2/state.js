// Exported bindings are live: reassigning one here is visible to every
// importer, and a `const` array can still be mutated.
export let status = "idle";
export const history = [];

export function start() {
  status = "running";
  history.push("start");
}

export function stop() {
  status = "idle";
  history.push("stop");
}
