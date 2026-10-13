"use strict";
// freeze, seal, and the fact that all of them are one level deep.
const sep = (t) => console.log("\n-- " + t);
const show = (label, v) => console.log(label.padEnd(34), String(v));

sep("freeze stops writes, additions and deletions");
const frozen = Object.freeze({ a: 1 });
show("Object.isFrozen", Object.isFrozen(frozen));
try {
  frozen.a = 2;
} catch (err) {
  show("frozen.a = 2", err.constructor.name);
}
try {
  frozen.b = 2;
} catch (err) {
  show("frozen.b = 2", err.constructor.name);
}
try {
  delete frozen.a;
} catch (err) {
  show("delete frozen.a", err.constructor.name);
}
show("frozen", JSON.stringify(frozen));

sep("seal allows writes, but not additions or deletions");
const sealed = Object.seal({ a: 1 });
sealed.a = 2;
show("sealed.a after a write", sealed.a);
try {
  delete sealed.a;
} catch (err) {
  show("delete sealed.a", err.constructor.name);
}
show("Object.isSealed", Object.isSealed(sealed));
show("Object.isFrozen(sealed)", Object.isFrozen(sealed));

sep("all three are shallow");
const deep = Object.freeze({ inner: { n: 1 } });
deep.inner.n = 99;
show("deep.inner.n", deep.inner.n);
show("Object.isFrozen(deep.inner)", Object.isFrozen(deep.inner));

sep("getters and setters are accessors, not data properties");
const box = {
  _v: 1,
  get value() {
    return this._v;
  },
  set value(next) {
    this._v = Math.max(0, next);
  },
};
box.value = -5;
show("after setting -5", box.value);
show("Object.keys(box)", JSON.stringify(Object.keys(box)));
show("getOwnPropertyNames(box)", JSON.stringify(Object.getOwnPropertyNames(box)));
