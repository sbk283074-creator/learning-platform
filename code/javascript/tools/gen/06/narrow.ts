// Add the missing case and the function returns on every path.  The
// `never` assignment is how you ask the checker to prove there is no
// fourth shape you forgot.
type Shape = "circle" | "square" | "triangle";

function area(shape: Shape, size: number): number {
  switch (shape) {
    case "circle":
      return Math.PI * size * size;
    case "square":
      return size * size;
    case "triangle":
      return (Math.sqrt(3) / 4) * size * size;
    default: {
      const unreachable: never = shape;
      throw new Error(`unhandled shape: ${unreachable}`);
    }
  }
}

console.log("circle", area("circle", 2).toFixed(3));
console.log("square", area("square", 2));
console.log("triangle", area("triangle", 2).toFixed(3));
