const latte = { name: "라떼", price: 5000 };

function closing(hour: number) {
  console.log(`${hour}시 정산 시작`);
  if (hour >= 22) {
    console.log("마감 메뉴:", latte.nmae.length);
  }
}

closing(14);
closing(18);
closing(22);
