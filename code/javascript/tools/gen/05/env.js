// A .env file read into strings.  Every value is text -- including the
// ones that look like booleans and the one that looks like a number.
const raw = {
  FEATURE_NEW_UI: "false",
  FEATURE_BETA: "true",
  DEBUG: "false",
  MAX_UPLOAD_MB: "25",
};

// The obvious loader: keep the values as they are and test them directly.
function report(label, actual, wanted) {
  const mark = actual === wanted ? "ok   " : "WRONG";
  console.log(mark, label.padEnd(16), String(actual).padEnd(6), "wanted " + wanted);
}

report("new UI", Boolean(raw.FEATURE_NEW_UI), false);
report("beta", Boolean(raw.FEATURE_BETA), true);
report("debug", Boolean(raw.DEBUG), false);
report("cap is 25 MB", raw.MAX_UPLOAD_MB === 25, true);
report("cap over 10 MB", raw.MAX_UPLOAD_MB > 10, true);
