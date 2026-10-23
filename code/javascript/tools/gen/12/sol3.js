// Exercise 3: closures that remember arguments -- partial application,
// currying, bind, and a pipeline built out of them.
const sep = (t) => console.log("\n-- " + t);

const mul = (a, b) => a * b;

sep("a hand-written partial closes over the first argument");
const triple = (b) => mul(3, b);
console.log("triple(7)     ", triple(7));

sep("a general partial remembers however many you bound");
function partial(fn, ...bound) {
  return (...rest) => fn(...bound, ...rest);
}
const timesTen = partial(mul, 10);
console.log("timesTen(4)   ", timesTen(4));
console.log("partial(mul, 2)(5)", partial(mul, 2)(5));

sep("currying takes one argument at a time and waits for enough");
const curry = (fn) => {
  const arity = fn.length;
  const step = (got) => (...next) => {
    const all = [...got, ...next];
    return all.length >= arity ? fn(...all) : step(all);
  };
  return step([]);
};
const curriedMul = curry(mul);
console.log("curriedMul(3)(7)", curriedMul(3)(7));
console.log("arity it saw  ", mul.length);

sep("but a rest parameter reports arity 0, so currying cannot tell when to stop");
const sumAll = (...ns) => ns.reduce((a, b) => a + b, 0);
console.log("sumAll.length ", sumAll.length);
console.log("curry(sumAll)(1, 2)", curry(sumAll)(1, 2), "(it stopped after one call)");

sep("bind does partial application and fixes the receiver");
const greet = function (greeting, name) {
  return `${greeting}, ${name}`;
};
const hi = greet.bind(null, "hi");
console.log("hi('Ada')     ", hi("Ada"));
console.log("greet.length  ", greet.length);
console.log("hi.length     ", hi.length, "(one argument was bound away)");

sep("and a pipeline is a list of these");
const pipe = (...fns) => (x) => fns.reduce((a, fn) => fn(a), x);
const inc = (n) => n + 1;
const double = (n) => n * 2;
console.log("pipe(inc, double)(3)", pipe(inc, double)(3));
console.log("pipe(double, inc)(3)", pipe(double, inc)(3), "(order matters)");
