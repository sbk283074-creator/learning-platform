// Partial application: a closure that remembers some of the arguments.
const sep = (t) => console.log("\n-- " + t);

const add3 = (a, b, c) => a + b + c;

sep("the manual version, written out");
const addTo10 = (b, c) => add3(10, b, c);
console.log("addTo10(1, 2)      ", addTo10(1, 2));

sep("a general partial, which closes over the arguments it was given");
function partial(fn, ...bound) {
  return (...rest) => fn(...bound, ...rest);
}
const addTo100 = partial(add3, 100);
console.log("addTo100(1, 2)     ", addTo100(1, 2));
console.log("partial(add3, 1)(2, 3)", partial(add3, 1)(2, 3));

sep("currying is partial application one argument at a time");
const curry = (fn) => {
  const arity = fn.length;
  const step = (got) => (...next) => {
    const all = [...got, ...next];
    return all.length >= arity ? fn(...all) : step(all);
  };
  return step([]);
};
const curriedAdd3 = curry(add3);
console.log("curriedAdd3(1)(2)(3)", curriedAdd3(1)(2)(3));
console.log("curriedAdd3(1, 2)(3)", curriedAdd3(1, 2)(3));
console.log("curriedAdd3()(1)(2, 3)", curriedAdd3()(1)(2, 3));

sep("but fn.length is 0 for a rest parameter, so curry cannot see the arity");
const withRest = (...nums) => nums.reduce((a, b) => a + b, 0);
console.log("withRest.length    ", withRest.length);
console.log("curry(withRest)(1) ", curry(withRest)(1));

sep("bind does partial application too, and fixes `this` while it is at it");
function tag(prefix, suffix, word) {
  return `${prefix}${word}${suffix}`;
}
const bracket = tag.bind(null, "[", "]");
console.log("bracket('x')       ", bracket("x"));
console.log("tag.length         ", tag.length);
console.log("bracket.length     ", bracket.length);

sep("a pipeline is a list of partially applied steps");
const pipe = (...fns) => (x) => fns.reduce((acc, fn) => fn(acc), x);
const double = (n) => n * 2;
const inc = (n) => n + 1;
console.log("pipe(inc, double)(3)", pipe(inc, double)(3));
console.log("pipe(double, inc)(3)", pipe(double, inc)(3));

sep("and a step that needs a fixed extra argument closes over it");
const scaleBy = (k) => (n) => n * k;
console.log("pipe(scaleBy(10), inc)(3)", pipe(scaleBy(10), inc)(3));
