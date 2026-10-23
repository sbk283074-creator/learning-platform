function withDefaults(options) {
  return { retries: 3, ...options };
}

const base = { host: "localhost" };
const a = withDefaults(base);
const b = withDefaults({ ...base, retries: 5 });

console.log("base:", JSON.stringify(base));
console.log("a   :", JSON.stringify(a));
console.log("b   :", JSON.stringify(b));
