cat > exit.js <<'JS'
console.log("starting");
process.exitCode = 3;
console.log("finished, but the process will report failure");
JS

node exit.js
echo "exit code: $?"
