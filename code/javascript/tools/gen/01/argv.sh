cat > args.js <<'JS'
console.log("script :", process.argv[1].split("/").pop());
console.log("args   :", process.argv.slice(2));
console.log("count  :", process.argv.length - 2);
JS

node args.js alpha beta
node args.js
