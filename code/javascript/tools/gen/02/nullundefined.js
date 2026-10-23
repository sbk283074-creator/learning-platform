const declared = undefined;
const assigned = null;

console.log("declared   :", declared);
console.log("assigned   :", assigned);
console.log("loosely    :", declared == assigned);
console.log("strictly   :", declared === assigned);

const bag = { a: 1 };
console.log("missing    :", bag.b);
console.log("has 'b'    :", "b" in bag);
