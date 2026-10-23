// A primitive copies its value.
let a = 1;
let b = a;
b = 2;
console.log("primitives:", a, b);

// An object copies the reference.
const first = { count: 1 };
const second = first;
second.count = 2;
console.log("objects   :", first.count, second.count);

// Arrays behave the same way.
const xs = [1, 2, 3];
const ys = xs;
ys.push(4);
console.log("arrays    :", xs.length, ys.length);
