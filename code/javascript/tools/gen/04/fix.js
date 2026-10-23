// Count code points, not code units. Spreading gives an array of code
// points, and slicing that array cannot split a character in half.
const message = "a".repeat(39) + "👍" + " and the rest";

function truncate(text, limit) {
  const points = [...text];
  if (points.length <= limit) return text;
  return points.slice(0, limit).join("") + "…";
}

const preview = truncate(message, 40);

console.log(preview.length);
console.log(preview.isWellFormed());
console.log(JSON.stringify(preview));
console.log(Buffer.from(preview, "utf8").length);
