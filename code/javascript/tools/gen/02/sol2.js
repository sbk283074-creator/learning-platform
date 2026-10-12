const a = { id: 1 };
const b = { id: 1 };

console.log("same contents:", a.id === b.id);
console.log("same object  :", a === b);
console.log("same JSON    :", JSON.stringify(a) === JSON.stringify(b));
