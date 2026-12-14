import { useState } from "react";

function SizePicker() {
  const [option, setOption] = useState({ size: "M", shot: 1 });

  function toLarge() {
    option.size = "L";
    setOption(option);
    console.log("option:", option);
  }

  return (
    <div className="mx-auto mt-6 max-w-sm rounded-2xl border border-amber-200 bg-white p-6 shadow-md hover:bg-amber-100">
      <p className="text-2xl font-bold text-amber-900">
        라떼 {option.size} · 샷 {option.shot}
      </p>
      <button className="mt-4 rounded-lg bg-amber-700 px-4 py-2 font-bold text-white" onClick={toLarge}>
        L로 바꾸기
      </button>
    </div>
  );
}

export default SizePicker;
