# Fixtures — every block here must PASS

This file exists so `--self-test` can prove the harness is not blind. It is never
rendered as a chapter and is never part of the default run.

```js run
const tasks = ["write", "verify", "ship"];
console.log(`${tasks.length} tasks: ${tasks.join(", ")}`);
```

```text
3 tasks: write, verify, ship
```

```ts run
type Task = { title: string; done: boolean };

const tasks: Task[] = [
  { title: "write", done: true },
  { title: "verify", done: false },
];

const finished = tasks.filter((t) => t.done).length;
console.log(`${finished} of ${tasks.length} done`);
```

```text
1 of 2 done
```

A multi-file listing, whose entry file must be named `Main.ts`.

```ts run-files
// ===== lib.ts =====
export function double(n: number): number {
  return n * 2;
}

// ===== Main.ts =====
import { double } from "./lib";

console.log("doubled:", double(21));
```

```text
doubled: 42
```

```ts compile
export function add(a: number, b: number): number {
  return a + b;
}
```

```js compile
function add(a, b) {
  return a + b;
}
```

```sh run
node --version | cut -d. -f1
```

```text
v22
```
