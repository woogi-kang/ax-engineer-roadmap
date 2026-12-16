"""Writes every next-cafe state the deck (102) shows into tools/pages/NAME/ as the files the student types, with their
paths inside the project (app/..., components/..., data/..., next.config.ts, .env.local, .gitignore). tools/demo.js
copies each state over a fresh copy of the project 95 made (`npx create-next-app@latest next-cafe`, recommended
defaults: TypeScript, ESLint, Tailwind CSS, App Router, Cache Components), saves the files through Prettier, runs tsc
and ESLint, serves ~/cafe-server (92) on port 8000, opens the pages in Chromium and keeps what the student sees.

Start (tools/start/ = end of 99, the state "route" of 99's tools/pages.py): app/layout.tsx with 96's nav bar and the
Geist lines create-next-app wrote, app/page.tsx (우리 카페, hours), app/about/page.tsx, app/menu/page.tsx drawing
98's MenuCard from getMenus() in data/menus.ts, which fetches http://localhost:8000/api/menus.json (99), 97's
loading.tsx, error.tsx, [id] pages, 99's Route Handler and kiosk. tools/start/gitignore.txt is the .gitignore
create-next-app wrote (kept under another name so it does not act on this repo).

102 adds pictures (public/images/*.jpg, 4032 x 3024 drawings from tools/make_images.py), fonts and environment
variables."""
import json, os, shutil

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "pages")
START = os.path.join(HERE, "start")
shutil.rmtree(OUT, ignore_errors=True)
S = {}

BASE = {}
for root, _, fs_ in os.walk(START):
    for f in fs_:
        full = os.path.join(root, f)
        rel = os.path.relpath(full, START)
        BASE[".gitignore" if rel == "gitignore.txt" else rel] = open(full).read()

H1 = "text-4xl font-bold text-amber-900"
HOURS = """      <p className="mt-4 text-lg text-amber-700">
        매일 9시부터 21시까지 열어요
      </p>
"""
PICK = '      <p className="mt-4 text-xl font-bold text-amber-900">오늘의 추천: 모카 5500원</p>\n'
IMG_PLAIN = '      <img src="/images/mocha.jpg" alt="오늘의 추천 모카" width={480} className="mt-6 rounded-xl" />\n'
IMG = ('      <Image\n        src="/images/mocha.jpg"\n        alt="오늘의 추천 모카"\n        width={480}\n        height={360}\n'
       '        className="mt-6 rounded-xl"\n      />\n')
IMG_NOWH = '      <Image src="/images/mocha.jpg" alt="오늘의 추천 모카" className="mt-6 rounded-xl" />\n'
IMG_LOCAL = IMG.replace('"/images/mocha.jpg"', '"http://localhost:8000/images/mocha.jpg"')
IMG_IMPORT = 'import Image from "next/image";\n'
JUA = 'import { Jua } from "next/font/google";\n'
JUA_CONST = '\nconst jua = Jua({\n  weight: "400",\n  subsets: ["latin"],\n});\n'
JUA_NOWEIGHT = '\nconst jua = Jua({\n  subsets: ["latin"],\n});\n'


def home(img=IMG, imports=IMG_IMPORT, consts="", h1cls=f'"{H1}"', extra="", top=""):
    attr = f"className={h1cls}" if h1cls.startswith('"') else f"className={{{h1cls}}}"
    return f"""{imports}{consts}
export default function Home() {{
{top}  return (
    <main className="p-10">
      <h1 {attr}>우리 카페</h1>
{HOURS}{img}{PICK}{extra}    </main>
  );
}}
"""


def st(name, files, drop=()):
    f = dict(BASE)
    f.update(files)
    for d in drop:
        f.pop(d, None)
    S[name] = f


CONFIG = BASE["next.config.ts"]
REMOTE_GH = """  images: {
    remotePatterns: [
      {
        protocol: "https",
        hostname: "raw.githubusercontent.com",
        pathname: "/woogi-kang/**",
      },
    ],
  },
"""
REMOTE_LOCAL = """  images: {
    remotePatterns: [
      {
        protocol: "http",
        hostname: "localhost",
        port: "8000",
        pathname: "/images/**",
      },
    ],
  },
"""
assert CONFIG.endswith("};\n\nexport default nextConfig;\n")
CONFIG_GH = CONFIG.replace("};\n\nexport default nextConfig;\n", REMOTE_GH + "};\n\nexport default nextConfig;\n")
CONFIG_LOCAL = CONFIG.replace("};\n\nexport default nextConfig;\n", REMOTE_LOCAL + "};\n\nexport default nextConfig;\n")

# ---------- Part 1: why ----------
st("s0", {})
st("w_img", {"app/page.tsx": home(IMG_PLAIN, imports="")})
# the 60 way for a font: a <link> to Google Fonts in the root layout and a CSS rule
LAYOUT = BASE["app/layout.tsx"]
LAYOUT_LINK = LAYOUT.replace("""    >
      <body""", """    >
      <head>
        <link
          rel="stylesheet"
          href="https://fonts.googleapis.com/css2?family=Jua&display=swap"
        />
      </head>
      <body""")
assert LAYOUT_LINK != LAYOUT
GLOBALS_TITLE = "\n.title {\n  font-family: \"Jua\", sans-serif;\n}\n"   # appended to create-next-app's globals.css by demo.js
st("w_font", {"app/page.tsx": home(IMG, h1cls=f'"title {H1}"'), "app/layout.tsx": LAYOUT_LINK, "app/globals.css+": GLOBALS_TITLE})
# 99's hard-coded address, with the Python server on 8001 (a friend's computer)
st("w_env", {"app/page.tsx": home(IMG)})

# ---------- Part 2: images ----------
st("i_min", {"app/page.tsx": home(IMG)})
ABOUT_REMOTE = """import Image from "next/image";

const LATTE =
  "https://raw.githubusercontent.com/woogi-kang/fullstack-ax-ai-engineer/main/56-html-links-images/example/cafe-site/images/latte.png";

export default function About() {
  return (
    <main className="p-10">
      <h1 className="text-4xl font-bold text-amber-900">가게 소개</h1>
      <p className="mt-4 text-lg text-amber-700">
        작은 동네 카페예요. 원두는 매일 아침 볶아요
      </p>
      <Image
        src={LATTE}
        alt="우리 카페 라떼"
        width={480}
        height={360}
        className="mt-6 rounded-xl"
      />
    </main>
  );
}
"""
st("i_remote_err", {"app/page.tsx": home(IMG), "app/about/page.tsx": ABOUT_REMOTE})
st("i_remote", {"app/page.tsx": home(IMG), "app/about/page.tsx": ABOUT_REMOTE, "next.config.ts": CONFIG_GH})

# ---------- Part 3: fonts ----------
FONT_PAGE = home(IMG, imports=IMG_IMPORT + JUA, consts=JUA_CONST, h1cls=f'`{H1} ${{jua.className}}`')
st("f_min", {"app/page.tsx": FONT_PAGE, "app/about/page.tsx": ABOUT_REMOTE, "next.config.ts": CONFIG_GH})
LAYOUT_NOTO = LAYOUT.replace('import { Geist, Geist_Mono } from "next/font/google";', 'import { Noto_Sans_KR } from "next/font/google";').replace(
    """const geistSans = Geist({
  variable: "--font-geist-sans",
  subsets: ["latin"],
});

const geistMono = Geist_Mono({
  variable: "--font-geist-mono",
  subsets: ["latin"],
});
""", """const notoSansKr = Noto_Sans_KR({
  subsets: ["latin"],
});
""").replace("""    <html
      lang="ko"
      className={`${geistSans.variable} ${geistMono.variable} h-full antialiased`}
    >
      <body className="min-h-full flex flex-col">""", """    <html lang="ko" className="h-full antialiased">
      <body className={`${notoSansKr.className} min-h-full flex flex-col`}>""")
assert "notoSansKr.className" in LAYOUT_NOTO and "Geist" not in LAYOUT_NOTO, LAYOUT_NOTO
st("f_site", {"app/page.tsx": FONT_PAGE, "app/layout.tsx": LAYOUT_NOTO, "app/about/page.tsx": ABOUT_REMOTE, "next.config.ts": CONFIG_GH})
F = dict(S["f_site"])   # what the font part ends with; the env part builds on it

# ---------- Part 4: environment variables ----------
MENUS = BASE["data/menus.ts"]
MENUS_ENV = MENUS.replace('fetch("http://localhost:8000/api/menus.json")', "fetch(`${process.env.MENU_API_URL}/api/menus.json`)")
assert MENUS_ENV != MENUS
NOTICE = BASE["components/Notice.tsx"]
NOTICE_ENV = NOTICE.replace('fetch("http://localhost:8000/api/notice.json")', "fetch(`${process.env.MENU_API_URL}/api/notice.json`)")
assert NOTICE_ENV != NOTICE
ENV1 = "MENU_API_URL=http://localhost:8000\n"


def stf(name, files, drop=()):
    f = dict(F)
    if "MENU_API_URL" in files.get("data/menus.ts", ""):
        f["components/Notice.tsx"] = NOTICE_ENV   # 100's Notice asks the same Python server
    f.update(files)
    for d in drop:
        f.pop(d, None)
    S[name] = f


stf("e_min", {"data/menus.ts": MENUS_ENV, ".env.local": ENV1})
stf("e_port", {"data/menus.ts": MENUS_ENV, ".env.local": "MENU_API_URL=http://localhost:8001\n"})

CALL = """"use client";

import { useState } from "react";

export default function CallButton() {
  const [open, setOpen] = useState(false);

  return (
    <div className="mt-6">
      <button
        className="rounded-lg bg-amber-700 px-4 py-2 font-bold text-white"
        onClick={() => setOpen(true)}
      >
        전화번호 보기
      </button>
      {open && (
        <p className="mt-2 text-xl text-amber-900">
          전화: {process.env.SHOP_PHONE}
        </p>
      )}
    </div>
  );
}
"""
CALL_LOG = CALL.replace("onClick={() => setOpen(true)}", """onClick={() => {
          console.log("브라우저에서 읽은 값:", process.env.SHOP_PHONE);
          setOpen(true);
        }}""")
CALL_PUB = CALL.replace("process.env.SHOP_PHONE", "process.env.NEXT_PUBLIC_SHOP_PHONE")
HOME_CALL = home(IMG, imports=IMG_IMPORT + JUA + 'import CallButton from "@/components/CallButton";\n', consts=JUA_CONST,
                 h1cls=f'`{H1} ${{jua.className}}`', extra="      <CallButton />\n")
HOME_CALL_LOG = HOME_CALL.replace("  return (\n", '  console.log("서버에서 읽은 값:", process.env.SHOP_PHONE);\n  return (\n', 1)
ENV2 = ENV1 + "SHOP_PHONE=02-123-4567\n"
ENV2P = ENV1 + "NEXT_PUBLIC_SHOP_PHONE=02-123-4567\n"
stf("e_client", {"data/menus.ts": MENUS_ENV, ".env.local": ENV2, "components/CallButton.tsx": CALL_LOG, "app/page.tsx": HOME_CALL_LOG})
stf("e_public", {"data/menus.ts": MENUS_ENV, ".env.local": ENV2P, "components/CallButton.tsx": CALL_PUB, "app/page.tsx": HOME_CALL})

# ---------- Part 6: traps ----------
st("t_nowh", {"app/page.tsx": home(IMG_NOWH)})
st("t_localip", {"app/page.tsx": home(IMG_LOCAL), "next.config.ts": CONFIG_LOCAL})
st("t_noweight", {"app/page.tsx": home(IMG, imports=IMG_IMPORT + JUA, consts=JUA_NOWEIGHT, h1cls=f'`{H1} ${{jua.className}}`')})
stf("t_noenv", {"data/menus.ts": MENUS_ENV})                      # .env.local was never made (or sits in app/)
CALL_DIRECT = CALL_PUB.replace("process.env.NEXT_PUBLIC_SHOP_PHONE", "process.env.SHOP_PHONE").replace(
    "      {open && (\n        <p className=\"mt-2 text-xl text-amber-900\">\n          전화: {process.env.SHOP_PHONE}\n        </p>\n      )}\n",
    "      <p className=\"mt-2 text-xl text-amber-900\">전화: {process.env.SHOP_PHONE}</p>\n")
assert CALL_DIRECT != CALL
stf("t_hydra", {"data/menus.ts": MENUS_ENV, ".env.local": ENV2, "components/CallButton.tsx": CALL_DIRECT, "app/page.tsx": HOME_CALL})

# ---------- Part 7: real situations ----------
# R1: each menu has a photo; the card shows it, the detail page shows it big and asks for it first (preload)
MENU_TYPE = MENUS_ENV.replace("  soldOut: boolean;\n};", "  soldOut: boolean;\n  image: string;\n};")
CARD = BASE["components/MenuCard.tsx"]
CARD_IMG = CARD.replace('import Link from "next/link";', 'import Image from "next/image";\nimport Link from "next/link";').replace(
    "  soldOut: boolean;\n};", "  soldOut: boolean;\n  image: string;\n};").replace(
    "{ id, name, price, soldOut }", "{\n  id,\n  name,\n  price,\n  soldOut,\n  image,\n}").replace(
    '    <div className="rounded-xl border border-amber-200 bg-white p-4">\n',
    '    <div className="rounded-xl border border-amber-200 bg-white p-4">\n      <Image\n        src={image}\n        alt={name}\n        width={448}\n        height={336}\n        className="mb-3 rounded-lg"\n      />\n')
assert CARD_IMG.count("image") >= 3, CARD_IMG
MENU_PAGE = BASE["app/menu/page.tsx"].replace("soldOut={m.soldOut}", "soldOut={m.soldOut}\n            image={m.image}")
assert MENU_PAGE != BASE["app/menu/page.tsx"]
DETAIL = BASE["app/menu/[id]/page.tsx"]
DETAIL_IMG = DETAIL.replace('import { notFound } from "next/navigation";', 'import Image from "next/image";\nimport { notFound } from "next/navigation";').replace(
    '      <h1 className="text-4xl font-bold text-amber-900">{menu.name}</h1>\n',
    '      <Image\n        src={menu.image}\n        alt={menu.name}\n        width={480}\n        height={360}\n        preload\n        className="mb-6 rounded-xl"\n      />\n'
    '      <h1 className="text-4xl font-bold text-amber-900">{menu.name}</h1>\n')
assert DETAIL_IMG != DETAIL
R1 = {"data/menus.ts": MENU_TYPE, "components/MenuCard.tsx": CARD_IMG, "app/menu/page.tsx": MENU_PAGE, "app/menu/[id]/page.tsx": DETAIL_IMG}
stf("r_photo", {**R1, ".env.local": ENV2P, "components/CallButton.tsx": CALL_PUB, "app/page.tsx": HOME_CALL})
stf("r_photo_nopre", {**R1, "app/menu/[id]/page.tsx": DETAIL_IMG.replace("        preload\n", ""), ".env.local": ENV2P,
                      "components/CallButton.tsx": CALL_PUB, "app/page.tsx": HOME_CALL})
# R3: .env.example for teammates and for 103 (Vercel); create-next-app's `.env*` line hides it too
EXAMPLE = "# 메뉴 서버 주소 (서버에서만 읽어요)\nMENU_API_URL=http://localhost:8000\n\n# 가게 전화번호 (브라우저에도 보여요)\nNEXT_PUBLIC_SHOP_PHONE=02-123-4567\n"
GI = BASE[".gitignore"]
assert "\n.env*\n" in GI
GI2 = GI.replace("\n.env*\n", "\n.env*\n!.env.example\n")
stf("r_example", {**R1, ".env.local": ENV2P, "components/CallButton.tsx": CALL_PUB, "app/page.tsx": HOME_CALL, ".env.example": EXAMPLE})
stf("final", {**R1, ".env.local": ENV2P, "components/CallButton.tsx": CALL_PUB, "app/page.tsx": HOME_CALL, ".env.example": EXAMPLE, ".gitignore": GI2})

# what each shot does. slow: which requests wait 2.5 s (images | fonts); times: screenshots at these ms
# json: plain (99's menus.json) | img (with an image field); port: where the Python server listens
SC = {
    "s0":        {"s0": {"url": "/", "wait": 2500}},
    "w_img":     {"w_img_slow": {"url": "/", "slow": "images", "times": [900, 4000], "cls": True, "net": True},
                  "w_img": {"url": "/", "wait": 3000, "net": True, "imgs": True}},
    "w_font":    {"w_font_slow": {"url": "/", "slow": "fonts", "times": [900, 4000], "net": True}},
    "w_env":     {"w_env_8001": {"url": "/menu", "wait": 3500, "port": 8001}},
    "i_min":     {"i_min_slow": {"url": "/", "slow": "images", "times": [900, 4000], "cls": True, "net": True},
                  "i_min": {"url": "/", "wait": 3000, "net": True, "imgs": True}},
    "i_remote_err": {"i_remote_err": {"url": "/about", "wait": 3000, "issue": True}},
    "i_remote":  {"i_remote": {"url": "/about", "wait": 3000, "net": True, "imgs": True}},
    "f_min":     {"f_min_slow": {"url": "/", "slow": "fonts", "times": [900, 4000], "net": True}, "f_min_fw": {"url": "/", "wait": 3000, "fontw": ["sans-serif", "\"Jua Fallback\"", "Jua"]}, "f_min": {"url": "/", "wait": 3000, "net": True}},
    "f_site":    {"f_site": {"url": "/", "wait": 3000}, "f_site_menu": {"url": "/menu", "wait": 3500}},
    "e_min":     {"e_min": {"url": "/menu", "wait": 3500}},
    "e_port":    {"e_port": {"url": "/menu", "wait": 3500, "port": 8001}},
    "e_client":  {"e_client": {"url": "/", "wait": 3000, "click": "전화번호 보기"}},
    "e_public":  {"e_public": {"url": "/", "wait": 3000, "click": "전화번호 보기", "grep": "02-123-4567"}},
    "t_nowh":    {"t_nowh": {"url": "/", "wait": 3000, "issue": True}},
    "t_localip": {"t_localip": {"url": "/", "wait": 3500}},
    "t_noweight": {"t_noweight": {"url": "/", "wait": 3500, "issue": True}},
    "t_noenv":   {"t_noenv": {"url": "/menu", "wait": 3500, "issue": True}},
    "t_hydra":   {"t_hydra": {"url": "/", "wait": 3500, "issue": True}},
    "r_photo":   {"r_photo_menu": {"url": "/menu", "wait": 4000, "json": "img", "net": True},
                  "r_photo_3": {"url": "/menu/3", "wait": 3500, "json": "img", "net": True, "head": True}},
    "r_photo_nopre": {"r_photo_nopre_3": {"url": "/menu/3", "wait": 3500, "json": "img", "head": True}},
    "r_example": {"r_example": {"url": "/", "wait": 2000, "git": ["git check-ignore -v .env.local", "git check-ignore -v .env.example", "git status --short --ignored .env.local .env.example"]}},
    "final":     {"final": {"url": "/menu/3", "wait": 3500, "json": "img", "git": ["git check-ignore -v .env.local", "git status --short .env.local .env.example"]}},
}
for name, files in S.items():
    for path, body in files.items():
        full = os.path.join(OUT, name, path)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        open(full, "w").write(body)
json.dump(SC, open(os.path.join(OUT, "scenarios.json"), "w"), ensure_ascii=False, indent=1)
print(len(S), "states")
