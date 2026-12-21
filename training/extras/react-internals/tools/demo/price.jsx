function Price({ qty }) {
  return <p className="price">{qty * 4500}원</p>;
}

console.log(Price({ qty: 2 }));
console.log(Price({ qty: 2 }).props.children);
