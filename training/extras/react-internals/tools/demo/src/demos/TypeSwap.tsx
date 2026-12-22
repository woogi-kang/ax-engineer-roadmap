import { useState } from "react";

export default function TypeSwap() {
  const [wide, setWide] = useState(false);

  return (
    <div>
      <label>
        <input type="checkbox" checked={wide} onChange={(e) => setWide(e.target.checked)} />
        넓게
      </label>
      <div className={wide ? "wide" : ""}>
        <input id="memo" placeholder="메모" />
      </div>
      {wide ? (
        <section>
          <input id="memo2" placeholder="메모" />
        </section>
      ) : (
        <div>
          <input id="memo2" placeholder="메모" />
        </div>
      )}
    </div>
  );
}
