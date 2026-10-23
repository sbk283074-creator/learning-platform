type Task = { title: string; done: boolean };

const tasks: Task[] = [
  { title: "write", done: true },
  { title: "check", done: false },
  { title: "ship", done: false },
];

const done = tasks.filter((t) => t.done).length;
console.log("TypeScript says:", done, "of", tasks.length, "done");
