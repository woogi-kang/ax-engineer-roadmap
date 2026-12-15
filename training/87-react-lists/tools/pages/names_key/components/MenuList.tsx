
function MenuList() {
  const names = ["아메리카노", "라떼", "모카"];

  return (
    <section>
      {names.map((name) => (
        <p key={name} className="mt-4 text-center text-2xl">
          {name}
        </p>
      ))}
    </section>
  );
}

export default MenuList;
