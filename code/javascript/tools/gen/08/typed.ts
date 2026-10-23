// readonly arrays, and why a function should usually take one.
function total(rows: readonly number[]): number {
  return rows.reduce((acc, n) => acc + n, 0);
}

const plain: number[] = [1, 2, 3];
const frozen: readonly number[] = Object.freeze([4, 5, 6]);

console.log("total(plain)", total(plain));
console.log("total(frozen)", total(frozen));

// A mutable array is assignable to a readonly parameter, and not the reverse.
const doubled = plain.map((n): number => n * 2);
console.log("doubled", doubled.join(" "));

// A tuple has a fixed length, which an array does not.
type Point = [number, number];
function distance([x1, y1]: Point, [x2, y2]: Point): number {
  return Math.hypot(x2 - x1, y2 - y1);
}
console.log("distance", distance([0, 0], [3, 4]));

// And the checker knows the element type of a reduce accumulator.
const words = ["a", "bb", "ccc"];
const lengths = words.map((w): number => w.length);
console.log("lengths", lengths.join(" "));
