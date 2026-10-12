cat > deploy.js <<'JS'
const steps = [
  ["build", true],
  ["tests", false],
  ["publish", true],
];

for (const [name, ok] of steps) {
  console.log(`${ok ? "ok  " : "FAIL"} ${name}`);
  if (!ok) {
    process.exitCode = 1;
  }
}
JS

node deploy.js
echo "exit code: $?"
