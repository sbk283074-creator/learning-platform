// Exercise 4: [] == ![] unwound one step at a time.
console.log("![]".padEnd(16), ![]);
console.log("[] == false".padEnd(16), [] == false);
console.log("String([])".padEnd(16), JSON.stringify(String([])));
console.log("Number([])".padEnd(16), Number([]));
console.log("Number(false)".padEnd(16), Number(false));
console.log("[] == 0".padEnd(16), [] == 0);
console.log("[] == ![]".padEnd(16), [] == ![]);
