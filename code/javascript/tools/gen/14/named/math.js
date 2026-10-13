// A module decides what it exports.  Everything else is private.
const internal = "not exported";

export const PI = 3.14159;

export function add(a, b) {
  return a + b;
}

export function area(r) {
  return PI * r * r;
}

// A second way to export: collect the names at the end.
const version = "1.0.0";
function helper() {
  return internal;
}
export { version, helper };
