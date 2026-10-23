// A double stores a sign, an 11-bit exponent and a 52-bit fraction. A
// fraction with a denominator that is a power of two is exact. 0.1 has a
// denominator of 10, which is 2 x 5, so it is not exact -- it is the
// closest double to 0.1 and nothing more.
console.log(0.1 + 0.2);
console.log(0.1 + 0.2 === 0.3);

// toFixed(20) is the microscope: it prints the double that is actually
// stored, to more digits than the shortest round-trip form shows.
console.log((0.1).toFixed(20));
console.log((0.2).toFixed(20));
console.log((0.3).toFixed(20));

// Whole numbers are exact while they fit. 0.5, 0.25 and 0.125 are exact
// because their denominators are powers of two.
console.log(0.5 + 0.25, 0.5 + 0.25 === 0.75);
