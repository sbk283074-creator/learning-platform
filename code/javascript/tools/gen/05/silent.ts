// The same truthiness bug, in TypeScript, with every strict flag on.
// The checker has nothing to say about it.
const env = {
  FEATURE_NEW_UI: "false",
  DEBUG: "false",
};

console.log("newUi", Boolean(env.FEATURE_NEW_UI));
console.log("debug", Boolean(env.DEBUG));
