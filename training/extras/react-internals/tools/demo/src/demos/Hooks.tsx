import { useState } from "react";

function Menu({ showMemo }: { showMemo: boolean }) {
  const [name] = useState("라떼");
  if (showMemo) {
    const [memo] = useState("샷 추가");
    console.log(memo);
  }
  const [qty] = useState(1);
  return <p>{name} {qty}잔</p>;
}

export default function Hooks() {
  const [show, setShow] = useState(false);
  return (
    <div>
      <button onClick={() => setShow(true)}>메모 보기</button>
      <Menu showMemo={show} />
    </div>
  );
}
