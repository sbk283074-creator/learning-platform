cat > sol3.js <<'JS'
const [a, b] = process.argv.slice(2);
console.log(`${a} + ${b} = ${Number(a) + Number(b)}`);
JS

node sol3.js 2 3
