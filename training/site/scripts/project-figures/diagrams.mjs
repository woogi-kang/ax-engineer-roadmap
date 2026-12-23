// 미니 프로젝트 도해. 이름은 README의 ./img/이름.png와 같아요.
// 글자와 숫자는 그 프로젝트의 README, solution, starter 데이터에 있는 것만 써요.
import fs from "node:fs";
import path from "node:path";
import { arrow, card, figure, group, label, ladder, node, text } from "./kit.mjs";

const PROJECTS = path.resolve(import.meta.dirname, "../../../projects");
const num = (n) => `<span class="num">${n}</span>`;

/* ── 공유 자전거 ─────────────────────────────── */
function cleanFlow() {
  const rows = [
    ["<b><code>bike_rentals.csv</code></b>", "370행", ""],
    [`<b>${num(1)}겹친 행 5개를 지워요</b>`, "365행", "ac"],
    [`<b>${num(2)}빈칸 16개를 채워요</b>기온은 평균 15.9, 날씨는 가장 많은 맑음`, "빈칸 0개", "ac"],
    [`<b>${num(3)}9999 세 줄을 지워요</b>`, "362행", "ac"],
    ["<b><code>bike_clean.csv</code></b>", "362행 7열", "ok"],
  ];
  const y = (i) => 24 + i * 92;
  return figure(640, 24 + 4 * 92 + 66 + 24,
    rows.slice(1).map((_, i) => arrow([[225, y(i) + 66], [225, y(i + 1) - 2]])),
    rows.map(([html, count, cls], i) => [node(24, y(i), 402, 66, html, cls), text(446, y(i) + 17, 170, count, "big")]));
}

function iqrFence() {
  const lines = fs.readFileSync(path.join(PROJECTS, "bike-rentals/starter/bike_rentals.csv"), "utf8").trim().split("\n").slice(1);
  const v = [...new Set(lines)].map((l) => Number(l.split(",").at(-1))).sort((a, b) => a - b);
  const q = (p) => { const k = (v.length - 1) * p, i = Math.floor(k); return v[i] + ((v[i + 1] ?? v[i]) - v[i]) * (k - i); };
  const q1 = q(0.25), q3 = q(0.75), low = q1 - 1.5 * (q3 - q1), high = q3 + 1.5 * (q3 - q1);
  const x = (n) => 44 + ((n + 60) / 1860) * 456;
  const inside = v.filter((n) => n <= high), out = v.filter((n) => n > high);
  const Y = 236;
  const dots = inside.map((n, i) => `<circle cx="${x(n).toFixed(1)}" cy="${Y + (((i * 0.754877) % 1) * 52 - 26).toFixed(1)}" r="3.5" fill="var(--ac)" fill-opacity="0.38"/>`);
  const far = out.map((n, i) => `<circle cx="580" cy="${Y - 22 + i * 22}" r="7" fill="var(--err)"/>`);
  const fence = (n) => `<line x1="${x(n)}" x2="${x(n)}" y1="96" y2="284" stroke="var(--ink)" stroke-width="2" stroke-dasharray="6 5"/>`;
  return figure(640, 372, [
    `<line x1="${x(low)}" x2="${x(high)}" y1="150" y2="150" stroke="var(--mute)" stroke-width="2"/>`,
    `<rect x="${x(q1)}" y="124" width="${x(q3) - x(q1)}" height="52" rx="4" fill="var(--ac-s)" stroke="var(--ac)" stroke-width="2"/>`,
    fence(low), fence(high), dots, far,
    `<line x1="44" x2="516" y1="298" y2="298" stroke="var(--line2)" stroke-width="2"/><line x1="536" x2="612" y1="298" y2="298" stroke="var(--line2)" stroke-width="2"/>`,
    `<path d="M518 306 l8 -16 M528 306 l8 -16" stroke="var(--mute)" stroke-width="2" fill="none"/>`,
  ], [
    text(24, 22, 592, `<b>울타리 안 ${inside.length}일</b>은 남기고, <b>울타리 밖 ${out.length}일</b>은 표로 보고 정해요`),
    label((x(q1) + x(q3)) / 2, 150, "IQR", "ac"),
    label(x(low) + 12, 76, `아래 울타리 ${low.toFixed(1)}`), label(x(high) - 12, 76, `위 울타리 ${high.toFixed(1)}`),
    text(x(q1) - 70, 178, 80, `Q1 ${q1}`, "c"), text(x(q3) - 10, 178, 90, `Q3 ${q3}`, "c"),
    text(530, 168, 100, "<b>9999</b> 세 개", "c err"),
    text(x(0) - 20, 304, 40, "0", "c"), text(x(500) - 30, 304, 60, "500", "c"), text(x(1000) - 30, 304, 60, "1000", "c"), text(x(1500) - 30, 304, 60, "1500", "c"), text(550, 304, 60, "9999", "c"),
    text(24, 334, 592, "하루 대여 수(대). 점 하나가 하루예요", "c"),
  ]);
}

/* ── Docker 개발 서버 ─────────────────────────── */
const dockerArchitecture = () => figure(640, 470, [
  arrow([[74, 90], [74, 178]], { tone: "ac" }), arrow([[156, 90], [156, 178]], { tone: "ac" }),
  arrow([[208, 222], [264, 222]], { tone: "ac" }), arrow([[404, 222], [460, 222]], { tone: "ac" }),
  arrow([[68, 266], [68, 352]], { none: true, dash: true }), arrow([[158, 266], [158, 352]], { none: true, dash: true }), arrow([[534, 266], [534, 352]], { none: true, dash: true }),
], [
  node(24, 24, 260, 66, "<b>브라우저</b><code>localhost</code> · <code>localhost:8081</code>"),
  text(304, 32, 312, "내 컴퓨터와 이어진 문은<br><b>web의 80번과 8081번</b>뿐이에요"),
  group(12, 146, 616, 146, "docker compose가 켜는 컨테이너 셋", "right"),
  node(24, 180, 184, 86, "<b>web</b>nginx", "ac c"), node(266, 180, 138, 86, "<b>adminer</b>관리 화면", "c"), node(462, 180, 154, 86, "<b>db</b>PostgreSQL", "c"),
  label(74, 124, "80", "ac"), label(156, 124, "8081", "ac"), label(236, 198, "8080", "ac"), label(432, 198, "5432", "ac"),
  node(24, 354, 88, 62, "<b><code>html</code></b>폴더", "dash c"), node(120, 354, 88, 62, "<b><code>conf</code></b>폴더", "dash c"),
  node(462, 354, 154, 62, "<b><code>pgdata</code></b>볼륨", "ok c"),
  text(24, 426, 200, "내 컴퓨터의 폴더"), text(376, 426, 240, "컨테이너를 지워도 남아요", "r ok"),
]);

function downVsV() {
  const col = (x, cmd, volume, vtone, result, rtone) => [
    node(x, 24, 284, 54, `<b><code>docker compose ${cmd}</code></b>`, "c"),
    node(x, 106, 284, 64, "<b>컨테이너 셋</b>지워져요", "err c"), node(x, 186, 284, 64, `<b><code>pgdata</code> 볼륨</b>${volume}`, `${vtone} c`),
    text(x, 268, 284, "다시 켜고 <code>SELECT * FROM trips;</code>", "c"),
    node(x, 302, 284, 78, result, `${rtone} c`),
  ];
  return figure(640, 404, [arrow([[166, 78], [166, 104]]), arrow([[474, 78], [474, 104]])], [
    col(24, "down", "남아요", "ok", "<b><code>(3 rows)</code></b>표가 그대로 있어요", "ok"),
    col(332, "down -v", "지워져요", "err", '<b>표가 없어요</b><code>relation "trips" does not exist</code>', "err"),
  ]);
}

/* ── 플리마켓 ─────────────────────────────────── */
function timetableCells() {
  const X = [24, 124, 370], W = [100, 246, 246], H = 50, y = (r) => 24 + r * H;
  const cell = (c, r, html, cls = "", cs = 1, rs = 1) => node(X[c] + 2, y(r) + 2, W.slice(c, c + cs).reduce((a, b) => a + b) - 4, H * rs - 4, html, `c ${cls}`);
  const span = (name, n) => `<span class="tag">${name}="${n}"</span>`;
  return figure(640, 24 + 7 * H + 66, [], [
    ["시간", "큰 마당", "작은 마당"].map((t, c) => cell(c, 0, `<b>${t}</b>`)),
    ["11:00", "12:00", "13:00", "14:00", "15:00", "16:00"].map((t, r) => cell(0, r + 1, `<b>${t}</b>`)),
    cell(1, 1, `<span>장 열기 ${span("colspan", 2)}</span>`, "ac", 2), cell(1, 2, `거리 공연<br>${span("rowspan", 2)}`, "ac", 1, 2), cell(2, 2, "그림책 읽어 주기"), cell(2, 3, "헌 옷 바꿔 입기"),
    cell(1, 4, "어린이 장터"), cell(2, 4, `업사이클 만들기<br>${span("rowspan", 2)}`, "ac", 1, 2), cell(1, 5, "깜짝 경매"), cell(1, 6, `<span>장 닫기, 같이 치우기 ${span("colspan", 2)}</span>`, "ac", 2),
    text(24, 24 + 7 * H + 18, 592, "모든 줄이 <b>3칸</b>이에요. 위에서 내려온 칸은 아래 줄에 다시 적지 않아요", "c"),
  ]);
}

function semanticMap() {
  const box = (x, y, w, h, tag, html, cls = "") => node(x, y, w, h, `<span><span class="tag ${cls === "ac" ? "" : "gray"}">${tag}</span> ${html}</span>`, `top ${cls}`);
  return figure(640, 566, [], [
    box(24, 24, 592, 112, "header", "행사 이름과 인사말", "ac"), box(40, 74, 560, 46, "nav", "메뉴 다섯 개", "dash"),
    box(24, 148, 408, 330, "main", "이 페이지의 본문", "ac"),
    box(40, 194, 376, 46, "section", "행사 소개", "dash"),
    box(40, 252, 376, 152, "section", "판매자 소개", "dash"),
    [0, 1].map((r) => [0, 1].map((c) => node(54 + c * 176, 294 + r * 50, 168, 42, r + c < 2 ? '<span><span class="tag gray">article</span> 한 팀</span>' : "모두 8팀", "c"))),
    box(40, 416, 376, 46, "section", "시간표", "dash"),
    box(444, 148, 172, 330, "aside", "<br>오시는 길,<br>지도, 문의", "ac"),
    box(24, 490, 592, 52, "footer", "저작권과 메일 주소", "ac"),
  ]);
}

/* ── 스터디 노트 레포 ─────────────────────────── */
function branchFlow() {
  const rows = [
    ["docs/python-note", "파이썬 노트 첫 장", 0], ["docs/git-note", "Git 노트 첫 장", 0],
    ["docs/meeting-time-kim", "화요일 저녁 8시", 2], ["docs/meeting-time-lee", "수요일 저녁 7시", 2],
    ["docs/meeting-place", "모임 장소를 틀리게 적음", 4], ["fix/revert-place", "장소 커밋을 되돌림", 5], ["docs/record", "이 레포에서 한 일 기록", 6],
  ];
  const y = (i) => 62 + i * 68; // i번째로 합친 자리. 0은 첫 커밋
  const svg = [arrow([[56, y(0)], [56, y(7) + 34]], { tone: "ac", none: true })], html = [text(24, 18, 80, "<b>main</b>", "ac"), text(178, y(0) - 12, 420, "<b>첫 커밋</b> 설정 파일 추가")];
  rows.forEach(([branch, note, from], i) => {
    const at = y(i + 1), start = y(from), bad = i === 3, rev = i === 5, tone = bad ? "err" : rev ? "warn" : "";
    const bx = i === 1 || i === 3 ? 150 : 112, by = at - 24;
    svg.push(`<path d="M56,${start} C${bx},${start + 8} ${bx},${start + 14} ${bx},${start + 34} L${bx},${by} C${bx},${at - 8} ${bx - 20},${at} 66,${at}" fill="none" stroke="var(--${tone || "mute"})" stroke-width="2" marker-end="url(#h-${tone || "gray"})"/>`);
    svg.push(`<circle cx="${bx}" cy="${by - 4}" r="5" fill="#fff" stroke="var(--${tone || "mute"})" stroke-width="2"/>`);
    html.push(text(178, at - 30, 440, `<b><code>${branch}</code></b> ${bad ? '<b style="color:var(--err)">충돌을 풀고 합침</b>' : rev ? '<b style="color:var(--warn)">revert 커밋</b>' : ""}<br>${note}`));
  });
  for (let i = 0; i <= 7; i++) svg.push(`<circle cx="56" cy="${y(i)}" r="12" fill="var(--${i === 4 ? "err" : "ac"})"/>`, i ? `<text x="56" y="${y(i) + 5}" text-anchor="middle" font-size="14" font-weight="700" fill="#fff">${i}</text>` : "");
  return figure(640, y(7) + 76, svg, [html, text(92, y(7) + 40, 520, "번호는 PR을 main에 합친 순서예요")]);
}

const twoFolders = () => figure(640, 372, [
  arrow([[110, 226], [210, 114]], { tone: "ac" }), arrow([[290, 114], [230, 226]]),
  arrow([[530, 226], [430, 114]], { tone: "ac" }), arrow([[350, 114], [410, 226]]),
], [
  node(190, 24, 260, 88, "<b>GitHub 레포</b><code>study-notes</code>", "ac c"),
  node(24, 228, 280, 88, "<b><code>kim/study-notes</code></b>kim이 clone한 폴더", "c"), node(336, 228, 280, 88, "<b><code>lee/study-notes</code></b>lee가 clone한 폴더", "c"),
  label(160, 170, "push", "ac"), label(260, 170, "pull"), label(480, 170, "push", "ac"), label(380, 170, "pull"),
  text(24, 332, 592, "두 폴더는 서로 모르고, GitHub 레포를 거쳐서만 주고받아요", "c"),
]);

function conflict() {
  const row = (i, code, note, cls) => [node(24, 24 + i * 46, 372, 42, `<code>${code}</code>`, cls), text(414, 34 + i * 46, 202, note, cls)];
  return figure(640, 410, [arrow([[210, 304], [210, 332]])], [
    row(0, "# 스터디 노트", "그대로 둬요", "plain-row"),
    row(1, "&lt;&lt;&lt;&lt;&lt;&lt;&lt; HEAD", "<b>지울 줄</b>", "err"), row(2, "매주 수요일 저녁 7시에 모여요", "<b>내 것</b> (lee)", "ok"),
    row(3, "=======", "<b>지울 줄</b>", "err"), row(4, "매주 화요일 저녁 8시에 모여요", "<b>받아 온 것</b> (kim)", "ac"),
    row(5, "&gt;&gt;&gt;&gt;&gt;&gt;&gt; 5bf46e6…", "<b>지울 줄</b>", "err"),
    node(24, 334, 372, 56, "<code># 스터디 노트<br>매주 수요일 저녁 7시에 모여요</code>", "ok"), text(414, 350, 202, "<b>고친 뒤</b> 두 줄", "ok"),
  ]);
}

/* ── 헬스장 PT 예약 ───────────────────────────── */
const PK = (c) => [c, "PK"], FK = (c) => [c, "FK", "hit"];
const erd = () => figure(640, 548, [
  arrow([[526, 166], [526, 242]], { tone: "ac" }), arrow([[204, 280], [228, 280]], { tone: "ac" }), arrow([[436, 308], [410, 308]], { tone: "ac" }),
], [
  text(24, 28, 380, `<b>만드는 순서</b><br>${num(1)}부모 표 <code>members</code>, <code>trainers</code><br><span style="display:block;height:6px"></span>${num(2)}<code>classes</code><br><span style="display:block;height:6px"></span>${num(3)}<code>bookings</code>`),
  card(436, 24, 180, `${num(1)}trainers`, [[PK("trainer_id"), "name", "specialty"]]),
  card(24, 216, 180, `${num(1)}members`, [[PK("member_id"), ["name", ""], ["phone", "UNIQUE"], "joined_on", "status"]]),
  card(230, 188, 178, `${num(3)}bookings`, [[PK("booking_id"), FK("member_id"), FK("class_id"), "visits"]], "ac"),
  card(436, 244, 180, `${num(2)}classes`, [[PK("class_id"), FK("trainer_id"), "title", "class_month", "days", "start_time", "capacity", "fee"]], "ac"),
  text(24, 446, 384, "화살표는 부모에서 자식으로 가요. 자식의 <b>FK</b> 칸이 부모의 <b>PK</b>를 가리켜요"),
]);

function transaction() {
  const y = (i) => 24 + i * 82, box = (i, html, cls) => node(24, y(i), 380, 60, html, cls);
  return figure(640, y(5) + 84, [
    [0, 1, 2, 3, 4].map((i) => arrow([[214, y(i) + 60], [214, y(i + 1) - 2]])),
    `<path d="M428,${y(0) + 30} h14 V${y(4) + 30} h-14" fill="none" stroke="var(--warn)" stroke-width="2"/>`,
  ], [
    box(0, "<b><code>BEGIN;</code></b>", "ac"), box(1, "<b>지우기</b>조민재(7번)의 3번 수업 예약"), box(2, "<b>넣기</b>조민재(7번)를 5번 수업에"),
    box(3, "<b>세어 보기: 예약 3명, 정원 2명</b>정원을 넘었어요", "err"), box(4, "<b><code>ROLLBACK;</code></b>", "ac"),
    box(5, "<b>처음 그대로</b>예약은 3번과 8번 수업이에요", "ok"),
    text(456, y(2) - 6, 164, "<b>아직 확정 전</b><br>프롬프트가<br><code>gym_pt=*#</code>예요", "warn"),
    text(424, y(5) + 6, 200, "지우기와 넣기가<br>모두 취소돼요", "ok"),
  ]);
}

const bookpyFlow = () => ladder([
  { ask: "수업이 있나요?", hit: "아니요", pass: "네", stop: "99번 수업은 없어요" },
  { ask: "이미 예약했나요?", hit: "네", pass: "아니요", stop: "3번 회원은 이미 「어깨 재활」을(를) 예약했어요" },
  { ask: "정원이 찼나요?", hit: "네", pass: "아니요", stop: "「어깨 재활」은(는) 정원 2명이 다 찼어요" },
], { html: "<b><code>INSERT INTO bookings</code></b>3번 회원이 「어깨 재활」을(를) 예약했어요 (2/2명)" });

/* ── 도서 대출 ────────────────────────────────── */
const classes = () => figure(640, 482, [
  arrow([[284, 353], [352, 353]], { tone: "ac" }), arrow([[284, 381], [352, 381]], { tone: "ac" }),
], [
  card(24, 24, 260, "Member", [["name", ["borrowed", "빌린 책 번호"], ["read", "빌린 적 있는 책"], ["count", "빌린 횟수"]]]),
  card(354, 24, 262, "Book", [["book_id", "title", "author", "genre", ["_copies", "가진 권수"], ["_out", "빌려 간 권수"], ["count", "빌려 간 횟수"]]]),
  card(24, 290, 260, "Member의 메서드", [[["borrow(book)", "", "hit"], ["give_back(book)", "", "hit"], "__str__()", "__repr__()"]], "ac"),
  card(354, 290, 262, "Book의 메서드", [[["lend()", "", "hit"], ["take_back()", "", "hit"], ["left", "@property"], "__str__(), __repr__()"]], "ac"),
]);

const borrowCheck = () => ladder([
  { ask: "이미 빌렸나요?", hit: "네", pass: "아니요", stop: "이미 「책 제목」을(를) 빌렸어요" },
  { ask: "3권 빌리는 중인가요?", hit: "네", pass: "아니요", stop: "3권까지만 빌릴 수 있어요" },
  { ask: "남은 책이 없나요?", hit: "네", pass: "아니요", stop: "「책 제목」은(는) 남은 책이 없어요" },
], { html: "<b>책을 빌려요</b><span><code>borrowed</code>와 <code>read</code>에 책 번호를 넣고 <code>count</code>를 1 올려요</span>" });

/* ── 번호표 ───────────────────────────────────── */
const queueArchitecture = () => figure(640, 486, [
  arrow([[264, 72], [374, 72]], { tone: "ac" }),
  arrow([[104, 338], [104, 124]], { tone: "ok" }), arrow([[196, 122], [196, 204]], { tone: "err" }),
  arrow([[496, 122], [496, 336]], { tone: "ac" }),
], [
  node(24, 24, 240, 98, "<b>브라우저</b>웹 SDK<br><code>/ticket</code> · <code>/store</code>", "c"), node(376, 24, 240, 98, "<b>Next 서버</b>Admin SDK<br><code>issueTicket</code> · <code>callNext</code>", "ac c"),
  label(319, 48, "Server Action", "ac"),
  node(24, 206, 300, 74, "<b><code>firestore.rules</code></b>읽을 수 있는 사람을 정해요", "warn c"),
  label(104, 164, "읽기", "ok"), label(196, 164, "쓰기는 막힘", "err"), label(104, 308, "onSnapshot", "ok"), label(496, 240, "트랜잭션으로 쓰기", "ac"),
  group(12, 338, 616, 128, "Firestore", "right"),
  node(24, 356, 290, 90, "<b><code>tickets/{번호}</code></b>number, partySize, userId, status"), node(326, 356, 290, 90, "<b><code>queue/now</code></b>calling: 지금 부르는 번호"),
]);

function queueTransaction() {
  const A = 104, F = 320, B = 536, y = (i) => 122 + i * 62;
  const rail = (x) => `<line x1="${x}" x2="${x}" y1="76" y2="${y(6) - 26}" stroke="var(--line2)" stroke-width="2" stroke-dasharray="4 5"/>`;
  return figure(640, y(6) + 58, [
    rail(A), rail(F), rail(B),
    arrow([[F, y(0)], [A + 4, y(0)]]), arrow([[F, y(1)], [B - 4, y(1)]]), arrow([[A, y(2)], [F - 4, y(2)]], { tone: "ok" }),
    arrow([[B, y(3)], [F + 4, y(3)]], { tone: "err", dash: true }), arrow([[F, y(4)], [B - 4, y(4)]], { tone: "ac" }), arrow([[B, y(5)], [F + 4, y(5)]], { tone: "ok" }),
  ], [
    node(24, 24, 160, 52, "<b>손님 a</b>", "c"), node(230, 24, 180, 52, "<b><code>tickets</code></b>", "ac c"), node(456, 24, 160, 52, "<b>손님 b</b>", "c"),
    label(212, y(0), "마지막 번호 0"), label(428, y(1), "마지막 번호 0"), label(212, y(2), "1번 쓰기 성공", "ok"),
    label(428, y(3), "1번은 이미 있음", "err"), label(428, y(4), "다시 읽기: 1", "ac"), label(428, y(5), "2번 쓰기 성공", "ok"),
    node(24, y(6) - 26, 592, 60, "<b>a는 1번, b는 2번</b>번호가 겹치지 않아요", "ok c"),
  ]);
}

/* ── 독서 기록 ────────────────────────────────── */
const readingComponents = () => figure(640, 452, [
  arrow([[214, 110], [130, 196]], { tone: "ac" }), arrow([[400, 110], [400, 196]], { tone: "ac" }), arrow([[400, 270], [400, 346]], { tone: "ac" }),
  arrow([[516, 386], [592, 386], [592, 67], [462, 67]], { tone: "warn", dash: true }),
], [
  node(180, 24, 280, 86, "<b><code>App</code></b>state: <code>doneIds</code>", "ac c"),
  node(24, 198, 212, 72, "<b><code>Header</code></b>다 읽은 책 n권", "c"), node(284, 198, 232, 72, "<b><code>BookList</code></b>책 받기, 거르기", "c"), node(284, 348, 232, 72, "<b><code>BookCard</code></b>배지와 버튼", "c"),
  label(150, 152, "<code>doneCount</code>", "ac"), label(400, 152, "<code>doneIds</code>, <code>onToggle</code>", "ac"), label(400, 308, "<code>done</code>, <code>onToggle</code>", "ac"),
  label(574, 234, "<code>onToggle(id)</code>", "warn"),
  text(24, 330, 240, '<b class="ac">파란 선</b> props로 내려가요<br><b>주황 점선</b> 버튼을 누르면 위로 알려요'),
]);

const readingProxy = () => figure(640, 446, [
  arrow([[180, 96], [180, 184]], { tone: "ac" }), arrow([[180, 260], [180, 348]], { tone: "ac" }),
  arrow([[300, 348], [300, 260]], { tone: "ok", dash: true }), arrow([[300, 184], [300, 96]], { tone: "ok", dash: true }),
], [
  node(24, 24, 380, 72, '<b>브라우저</b><code>fetch("/api/books.json")</code>', "c"),
  node(24, 186, 380, 74, '<b>Vite 개발 서버 <code>:5173</code></b><code>proxy</code>가 <code>/api</code>를 8000번으로 넘겨요', "ac c"),
  node(24, 350, 380, 72, "<b>파이썬 서버 <code>:8000</code></b><code>~/book-server/api/books.json</code>", "c"),
  label(180, 140, "요청", "ac"), label(300, 140, "JSON", "ok"), label(180, 304, "요청", "ac"), label(300, 304, "JSON", "ok"),
  text(428, 32, 192, "브라우저는 5173번<br>한 곳에만 물어요"), text(428, 196, 192, "주소에 8000이 없어도<br>여기서 찾아가요"), text(428, 360, 192, "책 10권이 든<br>파일 하나예요"),
]);

/* ── Supabase 게시판 ──────────────────────────── */
const supabaseArchitecture = () => figure(640, 500, [
  arrow([[216, 72], [326, 72]], { tone: "ac", both: true }),
  arrow([[74, 354], [74, 122]], { tone: "ok" }),
  arrow([[360, 122], [360, 232], [164, 232], [164, 352]]), arrow([[400, 122], [400, 280], [320, 280], [320, 352]]), arrow([[494, 122], [494, 352]], { tone: "ac" }),
], [
  node(24, 24, 192, 98, "<b>브라우저</b>목록, 글쓰기,<br>로그인 화면", "c"), node(328, 24, 288, 98, "<b>Vercel의 Next 서버</b>Server Action, <code>pg</code>,<br><code>@supabase/ssr</code>", "ac c"),
  label(271, 48, "HTML", "ac"),
  label(76, 200, "사진 주소", "ok"), label(262, 232, "publishable 키로 올리기"), label(330, 306, "publishable 키"), label(494, 200, "연결 문자열", "ac"),
  group(12, 336, 616, 144, "Supabase", "right"),
  node(24, 354, 184, 106, "<b>Storage</b>공개 버킷<br><code>post-images</code>", "c"), node(228, 354, 184, 106, "<b>Auth</b>가입과 로그인<br><code>getClaims()</code>", "c"), node(432, 354, 184, 106, "<b>Postgres</b><code>posts</code> 표", "c"),
]);

function whoCan() {
  const X = [24, 226, 358, 490], W = [194, 124, 124, 126], y = (r) => 24 + (r ? 60 + (r - 1) * 92 : 0);
  const yes = (note = "") => [`<b style="color:var(--ok)">돼요</b>${note}`, "ok"], no = (note) => [`<b style="color:var(--err)">안 돼요</b>${note}`, "err"];
  const rows = [
    ["<b><code>/new</code> 열기</b>", no("/login으로 가요"), yes(), yes()],
    ["<b>a의 글에서<br>마감 버튼 보기</b>", no("메뉴가 없어요"), yes(), no("메뉴가 없어요")],
    ["<b>마감 요청으로<br>표 바꾸기</b>", no("로그인 오류"), yes("<code>closed</code>가 바뀜"), no("바뀐 줄 0개")],
  ];
  return figure(640, y(4) + 58, [], [
    ["", "로그아웃", "a (글쓴이)", "b"].map((t, c) => t && node(X[c], y(0), W[c], 50, `<b>${t}</b>`, "c")),
    rows.map((r, i) => r.map((v, c) => node(X[c], y(i + 1), W[c], 82, c ? v[0] : v, c ? `c ${v[1]}` : "plain"))),
    text(24, y(4) + 10, 592, "버튼을 숨겨도 요청은 보낼 수 있어요. 막는 일은 서버의 <code>where user_id = $2</code>가 해요", "c"),
  ]);
}

/* ── 스터디 모집 게시판 ───────────────────────── */
function routes() {
  const X = [24, 172, 404], W = [136, 220, 212], y = (r) => 24 + (r ? 62 + (r - 1) * 92 : 0);
  const rows = [
    ["/", "app/page.tsx", "PostFilter.tsx", "6단계"], ["/posts/[id]", "app/posts/[id]/page.tsx", "JoinButton.tsx", "3단계", "CloseButton.tsx", "5단계"], ["/new", "app/new/page.tsx", "PostForm.tsx", "4단계"],
  ];
  return figure(640, y(4) + 92, rows.map((_, i) => arrow([[X[0] + W[0], y(i + 1) + 40], [X[1] - 2, y(i + 1) + 40]])).concat(rows.map((_, i) => arrow([[X[1] + W[1] , y(i + 1) + 40], [X[2] - 2, y(i + 1) + 40]]))), [
    ["주소", "서버에서 돌아요", "브라우저에서 돌아요"].map((t, c) => node(X[c], y(0), W[c], 48, `<b>${t}</b>`, `c ${["plain", "ac", "warn"][c]}`)),
    rows.map((r, i) => [node(X[0], y(i + 1), W[0], 80, `<b><code>${r[0]}</code></b>`, "c"), node(X[1], y(i + 1), W[1], 80, `<code style="font-size:14px">${r[1]}</code>`, "ac c"),
      node(X[2], y(i + 1), W[2], 80, r.slice(2).map((v, k, all) => (k % 2 ? "" : `<code style="font-size:14px">${v}</code> <span style="font-size:14px;color:var(--mute)">${all[k + 1]}</span>`)).filter(Boolean).join("<br>"), "warn c")]),
    node(24, y(4) + 4, 592, 64, "<b>세 주소가 같이 쓰는 서버 파일</b><code>app/layout.tsx</code> 메뉴 줄 · <code>data/posts.ts</code> 글 읽고 쓰기", "ac c"),
  ]);
}

/* ── 중고차 머신러닝 ──────────────────────────── */
const mlPipeline = () => figure(640, 566, [
  arrow([[320, 82], [320, 106]]), arrow([[320, 172], [320, 196]]), arrow([[320, 262], [320, 286]]),
  arrow([[220, 340], [160, 376]], { tone: "ac" }), arrow([[420, 340], [480, 376]], { tone: "ac" }), arrow([[160, 464], [220, 490]]), arrow([[480, 464], [420, 490]]),
], [
  node(120, 24, 400, 58, "<b><code>used_cars.csv</code> 120대</b>", "c"),
  node(120, 108, 400, 64, "<b>열 고르기</b><code>age, mileage, engine, accidents</code>", "c"),
  node(120, 198, 400, 64, "<b>학습용 90대, 채점용 30대로 나누기</b><code>train_test_split</code>", "c"),
  node(120, 288, 400, 52, "<b>크기 맞추기 <code>StandardScaler</code></b>", "ac c"),
  node(24, 378, 284, 86, "<b>가격 예측</b>LinearRegression은 원래 표로,<br>SGDRegressor는 맞춘 표로", "c"),
  node(332, 378, 284, 86, "<b>30일 안에 팔릴지 분류</b>정답이 달라 다시 나누고 맞춰요<br>KNN(K=7), LogisticRegression", "c"),
  node(24, 492, 592, 52, "<span><b>채점표</b> MAE 149만 원 · R2 0.953 · 정확도 93.33%, 96.67%</span>", "ok c"),
]);

const scalerRule = () => figure(640, 392, [
  arrow([[208, 66], [340, 66]], { tone: "ac" }), arrow([[479, 108], [479, 150]], { tone: "ac" }),
  arrow([[208, 264], [340, 264]]), arrow([[208, 346], [340, 346]]), arrow([[479, 214], [479, 230]], { dash: true }),
], [
  node(24, 30, 184, 72, "<b>학습용 90대</b>", "ac c"), label(274, 44, "<code>fit_transform</code>", "ac"),
  node(342, 24, 274, 84, "<b>크기를 맞춘 학습용</b>평균 0, 표준편차 1", "ac c"),
  node(342, 152, 274, 62, "<b><code>scaler</code>가 기억</b>학습용의 평균과 표준편차", "warn c"),
  node(24, 232, 184, 62, "<b>채점용 30대</b>", "c"), node(24, 314, 184, 62, "<b>새 차 1대</b>", "c"),
  label(274, 242, "<code>transform</code>"), label(274, 324, "<code>transform</code>"),
  node(342, 232, 274, 144, "<b>같은 기준으로 바꾸기만 해요</b>여기서 <code>fit</code>을 다시 부르면<br>채점용을 미리 본 셈이에요", "c"),
  text(24, 154, 300, "평균과 표준편차는<br><b>학습용에서 한 번만</b> 배워요"),
]);

/* ── 영단어 퀴즈 ──────────────────────────────── */
const quizScripts = () => figure(640, 404, [
  arrow([[152, 176], [152, 246]], { tone: "ac" }), arrow([[488, 176], [488, 246]], { tone: "ac" }), arrow([[282, 306], [356, 306]], { tone: "ok" }),
], [
  node(24, 24, 592, 152, "<b><code>index.html</code></b>", "top"),
  node(40, 66, 264, 94, `<b>${num(1)}먼저 읽어요</b><code>&lt;script src="words.js"&gt;</code>`, "ac"), node(336, 66, 264, 94, `<b>${num(2)}다음에 읽어요</b><code>&lt;script src="main.js"&gt;</code>`, "ac"),
  node(24, 248, 258, 116, "<b><code>words.js</code></b><code>const WORDS = [ … ]</code><br>단어 8개"), node(358, 248, 258, 116, "<b><code>main.js</code></b><code>WORDS</code>로 카드를 그려요"),
  label(319, 282, "<code>WORDS</code>", "ok"), text(24, 372, 592, "두 줄의 순서가 바뀌면 <code>main.js</code>가 <code>WORDS</code>를 찾지 못해요", "c"),
]);

const quizLoading = () => figure(640, 482, [
  arrow([[320, 80], [320, 104]]), arrow([[320, 172], [320, 220]]), arrow([[220, 294], [160, 344]], { tone: "ok" }), arrow([[420, 294], [480, 344]], { tone: "err" }),
], [
  node(200, 24, 240, 56, "<b><code>start()</code></b>", "ac c"),
  node(120, 106, 400, 66, "<b>안내 글을 먼저 보여 줘요</b>단어장을 불러오는 중이에요...", "c"), label(320, 195, "1초 기다림"),
  node(120, 222, 400, 72, "<b><code>await loadWords()</code></b><code>failLoad</code>가 <code>true</code>인지에 따라 갈려요", "warn c"),
  label(186, 320, "<code>resolve</code>", "ok"), label(454, 320, "<code>reject</code>", "err"),
  node(24, 346, 284, 112, "<b>첫 카드를 그려요</b>단어 8개 중 4개로 퀴즈를 내요", "ok c"), node(332, 346, 284, 112, "<b><code>catch</code>가 받아요</b>단어장을 불러오지 못했어요.<br>새로고침해서 다시 해 봐요", "err c"),
]);

/* ── 매뉴얼에 답하는 봇 ────────────────────────── */
const botPipeline = () => figure(640, 640, [
  arrow([[196, 65], [220, 65]], { tone: "ac" }), arrow([[418, 65], [442, 65]], { tone: "ac" }),
  arrow([[530, 106], [530, 176], [422, 176]], { tone: "ac" }), arrow([[196, 176], [220, 176]]),
  arrow([[320, 218], [320, 240], [164, 240], [164, 278]], { tone: "ok" }), arrow([[320, 218], [320, 240], [476, 240], [476, 278]], { tone: "err" }),
  arrow([[164, 372], [164, 396]], { tone: "ok" }),
  arrow([[164, 482], [164, 528]]), arrow([[476, 372], [476, 528]]),
], [
  node(24, 24, 172, 82, "<b>매뉴얼 4개</b><code>data/manual</code>", "c"), node(222, 24, 196, 82, "<b><code>chunks.py</code></b>문단마다 조각 15개", "ac c"), node(444, 24, 172, 82, "<b><code>store.py</code></b><code>chunks</code> 표에 15줄", "ac c"),
  node(24, 136, 172, 82, "<b>손님 질문</b>택배비는 얼마예요?", "c"), node(222, 136, 198, 82, "<b><code>search.py</code></b>조각을 3개까지 찾아요", "ac c"),
  label(164, 258, "조각이 있음", "ok"), label(476, 258, "조각이 없음", "err"),
  node(24, 280, 280, 92, "<b><code>rag.py</code></b>조각을 프롬프트에 붙여<br>답과 출처를 받아요", "ac c"),
  node(336, 280, 280, 92, "<b>모델을 부르지 않아요</b>매뉴얼에 없는 내용이에요.<br>직원에게 여쭤봐 주세요.", "warn c"),
  node(24, 398, 280, 84, "<b><code>check()</code></b>출처와 답이 규칙 네 가지를<br>지켰는지 봐요", "ac c"),
  node(24, 530, 592, 86, "<b><code>eval_bot.py</code></b>질문 10개를 출처와 필수 낱말로 채점해요<br>찾기 7/8 · 없음 1/2 · 답하기 8/10", "ok c"),
]);

function botChunks() {
  const read = fs.readFileSync(path.join(PROJECTS, "cafe-manual-bot/starter/data/manual/classes.md"), "utf8");
  const fixed = Array.from({ length: Math.ceil(read.length / 60) }, (_, i) => read.slice(i * 60, i * 60 + 60));
  const paras = read.split("\n\n").map((b) => b.trim()).filter(Boolean).slice(1);
  const show = (t) => t.replace(/\n+/g, ' <span style="color:var(--ac)">↵</span> ');
  const column = (x, pieces, cls) => pieces.map((t, i) => node(x, 112 + i * 116, 284, 104, `<b>${num(i + 1)}</b><span style="font-size:14px">${show(t)}</span>`, `${cls(i)} top`));
  return figure(640, 112 + 4 * 116 + 62, [], [
    text(24, 20, 284, "<b>60자씩 자르기</b><br>매뉴얼 4개에서 조각 16개", "c"), text(332, 20, 284, "<b>문단으로 자르기</b><br>매뉴얼 4개에서 조각 15개", "c"),
    text(24, 76, 592, "<code>classes.md</code>를 자른 모습이에요. <span style=\"color:var(--ac)\">↵</span>는 줄이 바뀐 자리예요", "c"),
    column(24, fixed, () => "err"), column(332, paras, () => "ok"),
    text(24, 112 + 4 * 116 + 8, 284, "통째로 든 문장 <b>17/29</b>", "c"), text(332, 112 + 4 * 116 + 8, 284, "통째로 든 문장 <b>29/29</b>", "c"),
  ]);
}

const botCheck = () => {
  const rules = [["넘겨준 조각의 출처인가요?", false, true], ["없다고 했으면 그 말뿐인가요?", true, true], ["답했으면 출처가 있나요?", true, true], ["답 글자에 <code>sources</code>가 없나요?", true, true]];
  const mark = (ok) => `<b style="color:var(--${ok ? "ok" : "err"})">${ok ? "지킴" : "어김"}</b>`;
  // 답, 적은 출처, 넘겨준 조각을 세 줄로 놓고, 줄마다 가운데(ROW)에 왼쪽 이름과 값을 맞춰요
  const ROW = [66, 128, 174], mid = (row, lines) => ROW[row] - lines * 11;
  const answer = (x, reply, lines, cited, given) => [node(x, 24, 168, 178, "", "c"), text(x + 8, mid(0, lines), 152, `<b>${reply}</b>`, "c"), text(x, mid(1, 1), 168, `<code>${cited}</code>`, "c"), text(x, mid(2, 2), 168, given, "c")];
  const y = (i) => 224 + i * 48;
  return figure(640, 546, [
    [106, 150].map((v) => `<line x1="24" x2="256" y1="${v}" y2="${v}" stroke="var(--line)" stroke-width="1.5"/>`),
    rules.slice(1).map((_, i) => `<line x1="24" x2="616" y1="${y(i + 1) - 6}" y2="${y(i + 1) - 6}" stroke="var(--line)" stroke-width="1.5"/>`),
    arrow([[352, 412], [352, 438]], { tone: "err" }), arrow([[532, 412], [532, 438]], { tone: "warn" }),
  ], [
    ["답", "적은 출처", "넘겨준 조각"].map((name, i) => text(24, mid(i, 1), 220, `<b>${name}</b>`)),
    answer(268, "월요일은 쉬어요.", 1, "studio.md#9", "<code>studio.md#1</code><br><code>classes.md#2</code>"),
    answer(448, "네, 공방 앞에 두 대까지 세울 수 있어요.", 2, "classes.md#3", "<code>classes.md#3</code><br>그 밖에 2개"),
    rules.map(([ask, a, b], i) => [text(24, y(i) + 6, 240, ask), text(268, y(i) + 6, 168, mark(a), "c"), text(448, y(i) + 6, 168, mark(b), "c")]),
    node(268, 440, 168, 82, "<b>문제 1개</b>가져오지 않은<br>출처를 적었어요", "err c"), node(448, 440, 168, 82, "<b>문제 0개</b>지어낸 답인데<br>통과해요", "warn c"),
    text(24, 452, 232, "매뉴얼에는 주차 이야기가 없어요. <b>5단계의 채점</b>에서 틀린 답으로 잡아요"),
  ]);
};

// O와 X는 solution을 단계대로 돌린 eval_bot.py 출력이에요. 질문 순서는 eval_set.py와 같아요
function botScores() {
  const source = fs.readFileSync(path.join(PROJECTS, "cafe-manual-bot/starter/src/eval_set.py"), "utf8").split("# found()")[0];
  const asks = [...source.matchAll(/^ {4}\("(.+?)", "/gm)].map((m) => m[1]);
  const runs = [["처음<br>60자", "OOOOXXXOXX"], ["문단", "OOOXXOXOXX"], ["흔한 낱말<br>빼기", "OOOXXOXOOO"], ["글자로<br>통째로", "XOXXXXXOXX"], ["글자로<br>0.3", "OOOXOOOOOX"], ["글자로<br>0.5", "OOOXXOOOOO"]];
  const X = 250, W = 61, Y = 78, H = 38, x = (i) => X + i * W, y = (r) => Y + r * H;
  const cell = (r, i, ok) => `<rect x="${x(i) + 3}" y="${y(r) + 3}" width="${W - 6}" height="${H - 6}" rx="6" fill="var(--${ok ? "ok" : "err"}-s)" stroke="var(--${ok ? "ok" : "err"})" stroke-width="1.2"/>`;
  return figure(640, Y + 10 * H + 66, runs.map(([, marks], i) => [...marks].map((m, r) => cell(r, i, m === "O"))), [
    runs.map(([name, marks], i) => [
      text(x(i) - 2, name.includes("<br>") ? 24 : 34, W + 4, `<b style="font-size:13px">${name}</b>`, "c"),
      [...marks].map((m, r) => text(x(i), y(r) + 8, W, `<b class="${m === "O" ? "ok" : "err"}">${m}</b>`, `c ${m === "O" ? "ok" : "err"}`)),
      text(x(i), Y + 10 * H + 14, W, `${[...marks].filter((m) => m === "O").length}`, "c big"),
    ]),
    asks.map((ask, r) => text(20, y(r) + 9, 230, `<span style="font-size:14px">${ask}</span>`)),
    text(20, Y + 10 * H + 18, 220, "<b>답하기 (10점 만점)</b>"),
  ]);
}

export const diagrams = {
  "bike-rentals-clean-flow": cleanFlow, "bike-rentals-iqr-fence": iqrFence,
  "cafe-manual-bot-pipeline": botPipeline, "cafe-manual-bot-chunks": botChunks, "cafe-manual-bot-check": botCheck, "cafe-manual-bot-scores": botScores,
  "docker-dev-server-architecture": dockerArchitecture, "docker-dev-server-down-vs-v": downVsV,
  "flea-market-timetable-cells": timetableCells, "flea-market-semantic-map": semanticMap,
  "git-study-notes-branch-flow": branchFlow, "git-study-notes-two-folders": twoFolders, "git-study-notes-conflict": conflict,
  "gym-pt-booking-erd": erd, "gym-pt-booking-transaction": transaction, "gym-pt-booking-bookpy-flow": bookpyFlow,
  "library-loans-classes": classes, "library-loans-borrow-check": borrowCheck,
  "queue-ticket-architecture": queueArchitecture, "queue-ticket-transaction": queueTransaction,
  "reading-log-components": readingComponents, "reading-log-proxy": readingProxy,
  "study-board-supabase-architecture": supabaseArchitecture, "study-board-supabase-who-can": whoCan, "study-board-routes": routes,
  "used-car-ml-pipeline": mlPipeline, "used-car-ml-scaler-rule": scalerRule,
  "vocab-quiz-scripts": quizScripts, "vocab-quiz-loading": quizLoading,
};
