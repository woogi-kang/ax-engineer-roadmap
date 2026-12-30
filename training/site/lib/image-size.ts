// public/에 있는 PNG와 JPG의 가로세로를 읽어요. img에 크기를 적어 두면 그림이 뜰 때 글이 밀리지 않아요.
import fs from "node:fs";
import path from "node:path";

const PUBLIC = path.resolve(process.cwd(), "public");
const cache = new Map<string, { width: number; height: number } | null>();

function read(file: string) {
  if (!fs.existsSync(file)) return null;
  const b = fs.readFileSync(file);
  if (b.length > 24 && b.toString("latin1", 1, 4) === "PNG") return { width: b.readUInt32BE(16), height: b.readUInt32BE(20) };
  if (b[0] !== 0xff || b[1] !== 0xd8) return null;
  for (let i = 2; i + 9 < b.length; ) {
    if (b[i] !== 0xff) return null;
    const marker = b[i + 1];
    // SOF0~SOF15 가운데 DHT(C4), JPG(C8), DAC(CC)를 뺀 표시에 크기가 있어요
    if (marker >= 0xc0 && marker <= 0xcf && ![0xc4, 0xc8, 0xcc].includes(marker)) return { width: b.readUInt16BE(i + 7), height: b.readUInt16BE(i + 5) };
    i += 2 + b.readUInt16BE(i + 2);
  }
  return null;
}

/** 사이트 주소(/projects/…/img/a.png)로 그림 크기를 찾아요. 다른 형식이거나 파일이 없으면 null이에요. */
export function publicImageSize(src: string) {
  if (!src.startsWith("/")) return null;
  const file = path.resolve(PUBLIC, "." + decodeURIComponent(src.split(/[?#]/)[0]));
  if (!file.startsWith(PUBLIC + path.sep)) return null;
  if (!cache.has(file)) cache.set(file, read(file));
  return cache.get(file)!;
}
