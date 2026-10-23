// Exercise 5: the two NaN tests disagree exactly when the value is not a
// number to begin with. Number.isNaN is the one you want.
const values = ["hello", "", undefined, null, NaN, 0];

for (const v of values) {
  console.log(typeof v, Number.isNaN(v), isNaN(v));
}
