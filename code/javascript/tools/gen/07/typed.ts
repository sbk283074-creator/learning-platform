// Typed parameters: optional properties, defaults and rest, all of which
// the checker understands well enough to describe the call site.
type LabelOptions = { upper?: boolean; pad?: number };

function label(name: string, opts: LabelOptions = {}): string {
  const text = opts.upper === true ? name.toUpperCase() : name;
  return opts.pad === undefined ? text : text.padEnd(opts.pad, ".");
}

console.log(label("ada"));
console.log(label("ada", { upper: true }));
console.log(label("ada", { pad: 8 }));
console.log(label("ada", { upper: true, pad: 8 }));

const sum = (...nums: number[]): number => nums.reduce((acc, n) => acc + n, 0);
console.log("sum(1, 2, 3)", sum(1, 2, 3));
console.log("sum()", sum());
