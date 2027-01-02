/** 동네 도서관 대출 관리의 클래스 그림. Member의 borrow가 Book의 lend를 불러요. 이름은 예시 답안(models.py)과 같아요. */
const CLASSES = [
  { name: "Member", items: ["name", "borrowed", "borrow()", "give_back()"] },
  { name: "Book", items: ["title", "left", "count", "lend()", "take_back()"], on: true },
];

export default function ProjectClassPic() {
  const [member, book] = CLASSES.map((c) => (
    <div className={c.on ? "pc-box on" : "pc-box"} key={c.name}>
      <b>{c.name}</b>
      <ul>{c.items.map((t) => <li key={t} className={t.endsWith(")") ? "fn" : undefined}>{t}</li>)}</ul>
    </div>
  ));
  return (
    <figure className="proj-classes">
      {member}
      <div className="pc-call">
        <span>빌려 달라고 불러요</span>
        <i aria-hidden="true"><svg viewBox="0 0 10 16"><path d="M1 1l8 7l-8 7" /></svg></i>
      </div>
      {book}
      <figcaption className="sr-only">Member의 borrow()가 Book의 lend()를 불러요</figcaption>
    </figure>
  );
}
