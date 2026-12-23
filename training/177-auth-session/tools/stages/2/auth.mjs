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

function readSession(req) {
  const cookies = (req.headers.cookie ?? "").split("; ");
  const session = cookies.find((c) => c.startsWith("session="));
  return session?.slice("session=".length);
}

export function getUser(req) {
  return readSession(req);
}
