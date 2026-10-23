function greet(name) {
  return name.toUpperCase();
}

try {
  greet();
} catch (error) {
  console.log("caught:", error.message);
}
