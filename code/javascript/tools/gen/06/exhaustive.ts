// The checker can prove a switch is exhaustive -- and it says so when the
// function can fall off the end without returning.
type Shape = "circle" | "square" | "triangle";

function area(shape: Shape, size: number): number {
  switch (shape) {
    case "circle":
      return Math.PI * size * size;
    case "square":
      return size * size;
  }
}

console.log(area("circle", 1));
