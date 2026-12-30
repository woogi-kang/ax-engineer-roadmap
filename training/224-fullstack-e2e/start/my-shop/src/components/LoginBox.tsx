import { useState } from "react";
import { saveToken } from "../token";

const box = "mx-auto mt-6 max-w-sm rounded-2xl bg-white p-6 shadow-md";
const input = "mt-1 block w-full rounded-lg border border-amber-300 px-4 py-2";

function LoginBox() {
  const [name, setName] = useState("");
  const [error, setError] = useState<string | null>(null);

  async function handleLogin(formData: FormData) {
    const username = String(formData.get("username"));
    const password = String(formData.get("password"));
    setError(null);
    try {
      const body = new URLSearchParams({ username, password });
      const res = await fetch("/api/token", { method: "POST", body });
      const data = await res.json();
      if (!res.ok) {
        setError(data.detail);
        return;
      }
      saveToken(data.access_token);
      setName(username);
    } catch (err) {
      console.error(err);
      setError("로그인하지 못했어요");
    }
  }

  if (name) {
    return (
      <p className={`${box} text-center font-bold text-amber-900`}>
        {name} 님, 어서 오세요
      </p>
    );
  }
  return (
    <form action={handleLogin} className={box}>
      <label className="block text-amber-900">
        이름
        <input className={input} name="username" />
      </label>
      <label className="mt-3 block text-amber-900">
        비밀번호
        <input className={input} name="password" type="password" />
      </label>
      <button className="mt-4 rounded-full bg-amber-900 px-5 py-2 font-bold text-white">
        로그인
      </button>
      {error && <p className="mt-3 font-bold text-red-700">{error}</p>}
    </form>
  );
}

export default LoginBox;
