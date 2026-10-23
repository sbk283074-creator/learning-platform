// A getter takes no parameters.  Writing one with a parameter is not a
// runtime failure -- the file never parses, so nothing in it runs at all.
const bad = { get x(a) { return a; } };
console.log("this line never runs", bad.x);
