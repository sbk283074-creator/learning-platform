// Interfaces, optional properties and Record -- the object shapes the
// checker can actually enforce.
interface User {
  readonly id: number;
  name: string;
  email?: string;
}

function label(user: User): string {
  return user.email === undefined ? user.name : `${user.name} <${user.email}>`;
}

const ada: User = { id: 1, name: "Ada" };
console.log(label(ada));
console.log(label({ ...ada, email: "ada@example.com" }));

// An object literal is checked for excess properties at the point it is
// written, which catches the typo the misspelling above would not.
const bob: User = { id: 2, name: "Bob" };
console.log(label(bob));

// Record is for a lookup whose keys you do not know in advance.
const counts: Record<string, number> = { north: 3, south: 5 };
console.log(
  Object.entries(counts)
    .map(([region, n]) => `${region}=${n}`)
    .join(" ")
);

// And an index signature keeps the element type once you index it.
const first: number | undefined = counts["north"];
console.log("first", first);
