const users = [
  { id: "a", password: "pw-a" },
  { id: "b", password: "pw-b" },
  { id: "boss", password: "pw-boss" },
];

export function login(id, password) {
  return users.some((u) => u.id === id && u.password === password);
}

export function sessionCookie(id) {
  return `session=${id}; Path=/`;
}

export function getUser(req) {
  const query = new URLSearchParams(req.url.split("?")[1]);
  return query.get("user");
}
