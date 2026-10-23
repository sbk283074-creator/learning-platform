// The checker counts arguments, which is the cheapest function bug to
// catch and one of the most common.
function area(width: number, height: number): number {
  return width * height;
}

console.log(area(3));
