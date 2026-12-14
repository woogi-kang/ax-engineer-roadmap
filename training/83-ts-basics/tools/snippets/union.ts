type Size = "S" | "M" | "L";

function sizePrice(size: Size) {
  if (size === "L") {
    return 500;
  }
  return 0;
}

console.log(sizePrice("L"));
console.log(sizePrice("XL"));
