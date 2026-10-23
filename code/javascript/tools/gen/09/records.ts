// A record type names its keys, so a misspelled one is a compile error
// rather than an undefined at runtime.
type User = { name: string; age: number };

const ada: User = { name: "Ada", age: 36 };

console.log(ada.email);
