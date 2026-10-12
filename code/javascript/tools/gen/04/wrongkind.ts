// Types catch the wrong kind of value. This is a number method on a string,
// and the checker names the mistake before the program runs.
const raw: string = "42";
console.log(raw.toFixed(2));
