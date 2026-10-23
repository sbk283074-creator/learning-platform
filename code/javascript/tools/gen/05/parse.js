// The fix: convert once, at the boundary, and refuse anything you do not
// understand.  Past this function the rest of the program never sees text.
function parseBool(name, value) {
  if (value === "true") return true;
  if (value === "false") return false;
  throw new Error(`${name}: expected "true" or "false", got ${JSON.stringify(value)}`);
}

function parseNumber(name, value, min, max) {
  if (value.trim() === "") throw new Error(`${name}: empty`);
  const n = Number(value);
  if (!Number.isFinite(n)) throw new Error(`${name}: not a number: ${JSON.stringify(value)}`);
  if (n < min || n > max) throw new Error(`${name}: ${n} is outside ${min}..${max}`);
  return n;
}

const raw = {
  FEATURE_NEW_UI: "false",
  FEATURE_BETA: "true",
  DEBUG: "false",
  MAX_UPLOAD_MB: "25",
};

const config = {
  newUi: parseBool("FEATURE_NEW_UI", raw.FEATURE_NEW_UI),
  beta: parseBool("FEATURE_BETA", raw.FEATURE_BETA),
  debug: parseBool("DEBUG", raw.DEBUG),
  maxUploadMb: parseNumber("MAX_UPLOAD_MB", raw.MAX_UPLOAD_MB, 1, 500),
};

console.log("newUi".padEnd(14), config.newUi);
console.log("beta".padEnd(14), config.beta);
console.log("debug".padEnd(14), config.debug);
console.log("maxUploadMb".padEnd(14), config.maxUploadMb);

// And the boundary now rejects the values the old code accepted in silence.
for (const bad of ["0", "yes", ""]) {
  try {
    parseBool("DEBUG", bad);
  } catch (err) {
    console.log("rejected".padEnd(14), err.message);
  }
}
