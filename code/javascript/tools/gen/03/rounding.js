// toFixed rounds the double you actually have, not the decimal you wrote.
// 1.005 is not 1.005 in binary; it is a hair below it, so it rounds down.
console.log((1.005).toFixed(2));
console.log((1.005).toFixed(20));

// It also returns a string. The type is the easy half of the trap; the
// rounding is the half that reaches production.
console.log(typeof (1.5).toFixed(0));
console.log((1.5).toFixed(0), (2.5).toFixed(0));

// Math.round breaks ties toward +Infinity, so it is not symmetric about
// zero. Both of these are "half", and they go opposite ways.
console.log(Math.round(2.5), Math.round(-2.5));

// parseInt takes a string, so a number is stringified first. Below 1e-6
// that string is in exponential form, and parseInt reads the mantissa.
console.log((0.0000005).toString());
console.log(parseInt(0.0000005));
