// 두 값을 다 지우면 toString()이 빈 글자예요. 고치기 전과 뒤의 주소를 같이 찍어요
const pathname = "/menu";
const params = new URLSearchParams("q=라&sort=price-asc");
params.delete("q");
params.delete("sort");
const query = params.toString();
console.log(JSON.stringify(query));
console.log(`${pathname}?${params.toString()}`);
console.log(query ? `${pathname}?${query}` : pathname);
