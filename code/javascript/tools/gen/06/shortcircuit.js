// && || ?? -- the three operators that decide a value rather than a boolean.
const sep = (t) => console.log("\n-- " + t);

sep("&& and || return an operand, not a boolean");
console.log('0 || "fallback"'.padEnd(28), 0 || "fallback");
console.log('"" || "fallback"'.padEnd(28), JSON.stringify("" || "fallback"));
console.log('"set" || "fallback"'.padEnd(28), "set" || "fallback");
console.log('"a" && "b"'.padEnd(28), "a" && "b");
console.log("0 && 1".padEnd(28), 0 && 1);
console.log("null && 1".padEnd(28), null && 1);

sep("?? fires only on null and undefined");
console.log('0 ?? "fallback"'.padEnd(28), 0 ?? "fallback");
console.log('"" ?? "fallback"'.padEnd(28), JSON.stringify("" ?? "fallback"));
console.log('null ?? "fallback"'.padEnd(28), null ?? "fallback");
console.log("false ?? true".padEnd(28), false ?? true);

sep("optional chaining short-circuits the whole chain");
const user = { name: "Ada", address: null };
console.log("user.address?.city".padEnd(28), user.address?.city);
console.log('user.address?.city ?? "n/a"'.padEnd(28), user.address?.city ?? "n/a");
console.log("user.missing?.deep.value".padEnd(28), user.missing?.deep.value);
console.log("user.greet?.()".padEnd(28), user.greet?.());
