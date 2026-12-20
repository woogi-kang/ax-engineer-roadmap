import type { Metadata } from "next";
import LoginForm from "@/components/LoginForm";

export const metadata: Metadata = {
  title: "로그인",
};

export default function LoginPage() {
  return (
    <main className="p-10">
      <h1 className="text-4xl font-bold text-amber-900">로그인</h1>
      <LoginForm />
    </main>
  );
}
