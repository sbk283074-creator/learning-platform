// A module decides what it exports.  Everything else stays private.
export default function greet(name) {
  return `hello ${name}`;
}

export const VERSION = "2.0";

export function shout(s) {
  return s.toUpperCase();
}

const hidden = "not exported";
export function peek() {
  return hidden;
}
