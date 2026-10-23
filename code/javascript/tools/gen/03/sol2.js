// Exercise 2: a rounding helper. Nudging by Number.EPSILON before
// rounding fixes the common cases, but it is a patch and not a cure --
// for money the cure is integer cents, shown in the scenario above.
function roundTo(value, places) {
  const factor = 10 ** places;
  return Math.round((value + Number.EPSILON) * factor) / factor;
}

console.log(roundTo(1.005, 2));
console.log(roundTo(2.675, 2));
console.log(roundTo(0.1 + 0.2, 2));
console.log(roundTo(1.0049, 2));
