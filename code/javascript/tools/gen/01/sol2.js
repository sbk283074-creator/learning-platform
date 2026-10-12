const samples = [0, "", [], {}, NaN, undefined];

for (const value of samples) {
  console.log(typeof value);
}
