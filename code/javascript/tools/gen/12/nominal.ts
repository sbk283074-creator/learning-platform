// A closure captures the variable, so the checker knows the type of that
// variable everywhere the closure touches it.
function makeLogger(): (msg: string) => void {
  let count = 0;
  return (msg) => {
    count = msg;
    console.log(count);
  };
}

const log = makeLogger();
log("hello");
