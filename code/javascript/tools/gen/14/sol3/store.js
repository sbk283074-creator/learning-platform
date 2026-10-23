// The same store written for CommonJS.  `module.exports` is a value, and
// it is snapshotted the moment the module finishes evaluating.
let items = [];

exports.add = function (v) {
  items.push(v);
  return items.length;
};

exports.list = function () {
  return items.slice();
};

// A number cannot be live through an object property, so this is a copy.
exports.count = items.length;
