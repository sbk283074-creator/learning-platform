// An exported binding is live.  When the exporting module reassigns it,
// the importer sees the new value -- not a copy taken at import time.
export let count = 0;

export function inc() {
  count += 1;
  return count;
}

export function reset() {
  count = 0;
}

export function peek() {
  return count;
}
