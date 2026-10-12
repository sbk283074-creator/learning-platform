cat > sol4.js <<'JS'
const args = process.argv.slice(2);

if (args.length === 0) {
  console.error("usage: node main.js <something>");
  process.exitCode = 2;
} else {
  console.log(`${args.length} argument(s)`);
}
JS

node sol4.js
echo "exit code: $?"

node sol4.js one two
echo "exit code: $?"
