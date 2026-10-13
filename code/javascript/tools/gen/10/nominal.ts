// `implements` is the check the runtime does not do.  A class that claims
// an interface must actually have every member of it.
interface Shape {
  area(): number;
  name: string;
}

class Circle implements Shape {
  name = "circle";
  constructor(private readonly radius: number) {}

  area(): number {
    return Math.PI * this.radius ** 2;
  }
}

const c = new Circle(1);
console.log("circle area", c.area().toFixed(2));

class Square implements Shape {
  name = "square";
}
