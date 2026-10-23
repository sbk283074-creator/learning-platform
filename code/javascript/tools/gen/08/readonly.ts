// A parameter typed `readonly number[]` will accept a mutable array, but the
// body is not allowed to mutate it. The checker rejects the call itself, so
// the mistake is caught at the function, not at some later caller.
function total(values: readonly number[]): number {
  return values.reduce((sum, n) => sum + n, 0);
}

const nums: number[] = [1, 2, 3];
console.log("total(nums)", total(nums));

function broken(values: readonly number[]): void {
  values.push(4);
}
