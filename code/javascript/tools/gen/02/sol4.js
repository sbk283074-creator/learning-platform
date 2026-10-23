const DEFAULTS = { retries: 3, verbose: false };

function configure(overrides) {
  return { ...DEFAULTS, ...overrides };
}

const first = configure({ verbose: true });
const second = configure({});

console.log("defaults:", JSON.stringify(DEFAULTS));
console.log("first   :", JSON.stringify(first));
console.log("second  :", JSON.stringify(second));
