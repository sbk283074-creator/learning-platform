// An async function always returns a promise, so the result needs an
// await before it is the value.  Forgetting one is a type error.
async function load(): Promise<number> {
  return 21;
}

const value: number = load();

console.log(value * 2);
