const original = { name: "Ada", tags: ["math"] };
const copy = { ...original };

copy.name = "Grace";
copy.tags.push("physics");

console.log("original.name:", original.name);
console.log("original.tags:", original.tags.join(", "));
console.log("copy.name    :", copy.name);
