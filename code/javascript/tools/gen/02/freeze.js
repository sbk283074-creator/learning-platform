const config = Object.freeze({ retries: 3, tags: ["a"] });

config.retries = 5;
config.tags.push("b");

console.log("retries:", config.retries);
console.log("tags   :", config.tags.join(", "));
console.log("frozen :", Object.isFrozen(config), Object.isFrozen(config.tags));
