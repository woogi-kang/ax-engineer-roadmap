const params = new URLSearchParams("q=라");
console.log(params.get("q"));
params.set("sort", "price-asc");
console.log(params.toString());
params.set("q", "모카");
console.log(params.toString());
params.delete("q");
console.log(params.toString());
console.log(params.get("q"));
