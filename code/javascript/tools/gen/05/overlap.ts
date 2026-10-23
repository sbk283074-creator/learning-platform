// `raw` is text, because input is always text.  The checker refuses to
// compare it to a number -- and it refuses the same way whether the
// operator is === or ==.
const raw: string = process.argv[2] ?? "1";

console.log(raw === 1);
console.log(raw == 1);
