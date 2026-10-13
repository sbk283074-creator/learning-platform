// A memo that caches a falsy result.  The bug is invisible until the
// cached value is 0, and then the cache silently stops working for it.
const cache = new Map();
let computed = 0;

function wordCount(text) {
  if (cache.get(text)) {
    return cache.get(text);
  }
  computed += 1;
  const n = text.trim().split(/\s+/).filter(Boolean).length;
  cache.set(text, n);
  return n;
}

for (const text of ["one two", "   ", "one two", "   "]) {
  console.log(JSON.stringify(text).padEnd(12), "->", wordCount(text),
              "  computed so far:", computed);
}
console.log("entries in cache".padEnd(26), cache.size);
console.log("cache.get('   ')".padEnd(26), cache.get("   "));
console.log("cache.has('   ')".padEnd(26), cache.has("   "));
