// The same counter written for CommonJS.  There is no live binding here:
// module.exports is a value, and it is snapshotted when the module runs.
let count = 0;

function inc() {
  count += 1;
  return count;
}

function peek() {
  return count;
}

module.exports = { count, inc, peek };
