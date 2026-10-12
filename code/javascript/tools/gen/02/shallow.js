const defaults = { retries: 3, headers: { accept: "json" } };
const mine = { ...defaults };

mine.retries = 5;
mine.headers.accept = "text";

console.log("mine.retries     :", mine.retries);
console.log("defaults.retries :", defaults.retries);
console.log("defaults.headers :", JSON.stringify(defaults.headers));
