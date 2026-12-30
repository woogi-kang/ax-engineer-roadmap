let token = "";

export function saveToken(value: string) {
  token = value;
}

export function authHeader(): Record<string, string> {
  return token ? { Authorization: `Bearer ${token}` } : {};
}
