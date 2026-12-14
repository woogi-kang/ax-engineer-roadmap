import path from "node:path";
import type { NextConfig } from "next";

// Next.js는 정적 파일을 만들고 PDF 요청은 Pages Functions가 처리해요.
const config: NextConfig = {
  output: "export",
  turbopack: { root: path.resolve(process.cwd(), "../..") },
  trailingSlash: true,
  images: { unoptimized: true },
  reactStrictMode: true,
};

export default config;
