// 브라우저 실험 17종. 기존 학습 시안의 상호작용을 교안 안으로 옮겼어요.
// DOM, 타이머와 애니메이션을 현재 강의의 요소 안에만 두고 이동할 때 정리해요.
export function mountLab(panel, key) {
  const $ = (id) => panel.querySelector('[data-lab="' + id + '"]');
  const reduced = window.matchMedia("(prefers-reduced-motion: reduce)");
  const labs = {};
  let customTimer = null;
  const won = (v) => v.toLocaleString("ko-KR") + "원";
  const esc = (x) =>
    String(x).replace(
      /[&<>"']/g,
      (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c],
    );
  const button = (id, name, primary = false) =>
      `<button type="button" data-lab="${id}" ${primary ? 'class="primary"' : ""}>${esc(name)}</button>`,
    bind = (id, f) => ($(id).onclick = f);
  const options = (id, arr, now) =>
    `<div class="strip" data-lab="${id}">${arr.map((n, i) => `<button type="button" data-v="${i}" aria-pressed="${i === now}">${esc(n)}</button>`).join("")}</div>`;
  const select = (id, fn) =>
    $(id)
      .querySelectorAll("button")
      .forEach(
        (b, i) =>
          (b.onclick = () => {
            for (const k of b.parentNode.children) k.setAttribute("aria-pressed", k === b);
            fn(i);
          }),
      );
  function tiles(names, values, changed = [], old = []) {
    return `<div class="tiles" style="--n:${names.length}">${names.map((n, i) => `<div data-lab="tile${i}" class="tile ${changed.includes(i) ? "active is-moving" : ""}"><small>${esc(n)}</small><b class="${String(values[i]).length > 9 ? "long" : ""}">${esc(values[i])}</b>${changed.includes(i) ? `<span class="deltaStack"><span class="delta">${old.length ? "이전" : "변경"}</span>${old.length ? `<del>${esc(old[i])}</del>` : ""}</span>` : ""}</div>`).join("")}</div>`;
  }
  const formula = (s, sub) =>
    `<div class="dark"><pre>${esc(s)}</pre>${sub ? `<small>${esc(sub)}</small>` : ""}</div>`;
  const table = (title, head, rows, style = () => "") =>
    `<table><caption>${esc(title)}</caption><thead><tr>${head.map((s) => `<th scope="col">${esc(s)}</th>`).join("")}</tr></thead><tbody>${rows.map((row, i) => `<tr class="${style(row, i)}">${row.map((x) => `<td>${esc(x)}</td>`).join("")}</tr>`).join("")}</tbody></table>`;
  const flow = (a, current) =>
    `<div class="flow">${a.map((v, i) => `<span ${i === current ? 'class="on" aria-current="step"' : ""}>${esc(v)}</span>`).join('<i aria-hidden="true">→</i>')}</div>`;
  function flight(from, to, value) {
    if (reduced.matches || !from?.animate || !to || !panel.getClientRects().length) return;
    const a = from.getBoundingClientRect(),
      b = to.getBoundingClientRect(),
      fx = document.createElement("div");
    fx.className = "flight";
    fx.textContent = value;
    fx.setAttribute("aria-hidden", "true");
    Object.assign(fx.style, {
      left: a.left + a.width / 2 - 22 + "px",
      top: a.top + a.height / 2 - 22 + "px",
    });
    panel.appendChild(fx);
    const dx = b.left + b.width / 2 - a.left - a.width / 2,
      dy = b.top + b.height / 2 - a.top - a.height / 2;
    const run = fx.animate(
      [
        { opacity: 0, transform: "translate(0,0)" },
        { opacity: 1, offset: 0.18 },
        { opacity: 1, transform: `translate(${dx / 2}px,${dy / 2 - 34}px)`, offset: 0.5 },
        { opacity: 0, transform: `translate(${dx}px,${dy}px)` },
      ],
      { duration: 680, easing: "ease-in-out" },
    );
    run.onfinish = () => fx.remove();
    run.oncancel = () => fx.remove();
  }
  function stop() {
    clearInterval(customTimer);
    customTimer = null;
    panel.querySelectorAll(".flight").forEach((x) => x.remove());
  }
  function lab(title, help, body, note = "") {
    panel.innerHTML = `<div class="title"><div class="split"><h3>${esc(title)}</h3><button type="button" class="link" data-lab="restart">초기화 ↺</button></div><p>${esc(help)}</p></div><div class="canvas" data-lab="viz">${body}<p class="readout" data-lab="say" role="status"></p></div><p class="caption">${esc(note || "수업용 예시예요. 이 화면 안에서만 값이 바뀌어요.")}</p>`;
    bind("restart", () => {
      stop();
      labs[key]();
      $("restart").focus();
    });
  }
  function say(text) {
    $("say").textContent = text;
  }
  function range(id, label, min, max, step, value) {
    return `<label>${label}　<b data-lab="${id}v">${value}</b><input aria-label="${label}" data-lab="${id}" type="range" min="${min}" max="${max}" step="${step}" value="${value}"></label>`;
  }
  function track(id, f) {
    $(id).oninput = () => {
      $(id + "v").textContent = $(id).value;
      f(Number($(id).value));
    };
  }

  labs["07"] = () => {
    let s = ["A", "B", "C"];
    lab(
      "명령을 바꿔서 두 번 해 보세요",
      "A를 커밋하고 B를 스테이징한 뒤 파일만 C로 고쳤어요. 이번에는 어느 쪽을 먼저 되돌릴까요?",
      `<div data-lab="board"></div><div class="tool">${button("restore", "git restore memo.md", true)}${button("stage", "git restore --staged memo.md")}</div><div data-lab="history" class="muted"></div>`,
      "연습용 모형이에요. 컴퓨터의 파일이나 Git 이력은 바뀌지 않아요.",
    );
    const log = [];
    function draw(old = [], idx = -1) {
      $("board").innerHTML = tiles(
        ["커밋 · HEAD", "대기실 · index", "작업 파일"],
        s,
        idx < 0 ? [] : [idx],
        old,
      );
      $("history").textContent = ["A/B/C", ...log].slice(-6).join("  →  ");
    }
    function copy(i) {
      const old = [...s];
      s[i] = s[i - 1];
      log.push(s.join("/"));
      draw(old, old[i] === s[i] ? -1 : i);
      flight($("tile" + (i - 1)), $("tile" + i), s[i]);
      say(
        (i === 1
          ? "커밋에서 대기실로 복사했어요. 파일에는 " + s[2] + "가 남아요."
          : "대기실에서 파일로 복사했어요. 파일 내용은 " + s[2] + "예요.") +
          (old[i] === s[i] ? " 두 값이 원래 같아서 달라진 글자는 없어요." : ""),
      );
    }
    draw();
    bind("restore", () => copy(2));
    bind("stage", () => copy(1));
    say("두 명령을 써 본 뒤 초기화하고 반대 순서로 해 보세요. 마지막 파일의 값이 같을까요?");
  };
  labs["13"] = () => {
    let a = [3, 1, 2],
      b = null;
    lab(
      "원본과 정렬한 목록을 따로 놓고 비교해요",
      "먼저 sorted(a)를 누르세요. 그다음 원본에 4를 붙이면 b도 바뀔까요?",
      `<div class="tool">${button("sorted", "b = sorted(a)", true)}${button("append", "a.append(4)")}${button("sort", "a.sort()")}</div><div class="cols"><div><b>원본 a</b><div class="flow" data-lab="alist"></div></div><div><b>새 목록 b</b><div class="flow" data-lab="blist"></div></div></div><div data-lab="code"></div>`,
    );
    function draw(code) {
      const prev = [...$("alist").children].map((x) => [x.textContent, x.getBoundingClientRect()]);
      const chips = (arr) => (arr ? arr.map((x) => `<span>${x}</span>`).join("") : "아직 없어요");
      $("alist").innerHTML = chips(a);
      $("blist").innerHTML = chips(b);
      $("code").innerHTML = formula(code);
      $("append").disabled = a.length >= 6;
      if (!reduced.matches)
        [...$("alist").children].forEach((e, i) => {
          const found = prev.find(([val]) => val === e.textContent);
          if (!found) return;
          const r = e.getBoundingClientRect();
          e.animate?.(
            [
              { transform: `translate(${found[1].left - r.left}px,${found[1].top - r.top}px)` },
              { transform: "translate(0,0)" },
            ],
            { duration: 480, easing: "ease-in-out" },
          );
        });
    }
    draw("a = [3, 1, 2]");
    bind("sorted", () => {
      b = [...a].sort((x, y) => x - y);
      draw("b = sorted(a)");
      say("지금의 a를 정렬해 새 목록을 만들었어요. b가 가리키는 목록은 a와 달라요.");
      flight($("alist"), $("blist"), "복사");
    });
    bind("append", () => {
      a.push(4);
      draw("a.append(4)");
      say("a에만 4를 붙였어요. " + (b ? "b에는 변화가 없어요." : "이제 b를 만들면 4도 들어가요."));
    });
    bind("sort", () => {
      a.sort((x, y) => x - y);
      draw("a.sort()   # 반환값은 None");
      say("a의 항목 순서를 직접 바꿨어요. 기존 b가 있더라도 다시 만들지 않아요.");
    });
  };
  labs["30"] = () => {
    let mounted = 0,
      local = "오늘의 메뉴",
      vol = "오늘의 메뉴";
    lab(
      "서버가 읽는 파일을 연결해 보세요",
      "저장 위치가 두 곳이에요. 폴더 파일만 고친 다음 서버에 연결할 곳을 바꿔 보세요.",
      `${options("mount", ["이름 있는 볼륨", "내 폴더"], 0)}<div data-lab="disk"></div><div data-lab="code"></div><div class="tool">${button("saveLocal", "내 폴더에 겨울 메뉴 저장", true)}${button("saveVol", "볼륨에 봄 메뉴 저장")}</div>`,
      "각 위치에 예제 파일이 이미 있어요. 연결 변경은 서버를 새 설정으로 다시 띄운 상황이며, 화면은 새로고침한 결과예요.",
    );
    function draw() {
      const file = mounted ? local : vol;
      $("disk").innerHTML = tiles(["내 폴더 ./site", "볼륨 site", "새로고침 결과"], [local, vol, file]);
      $("code").innerHTML = formula("-v " + (mounted ? "./site" : "site") + ":/usr/share/nginx/html");
      flight($("tile" + (mounted ? 0 : 1)), $("tile2"), "파일");
      say(
        `지금 서버는 ${mounted ? "내 폴더" : "볼륨"}에서 ‘${file}’를 읽어요. 반대쪽 파일을 고쳐도 결과는 그대로예요.`,
      );
    }
    select("mount", (i) => {
      mounted = i;
      draw();
    });
    bind("saveLocal", () => {
      local = "겨울 메뉴";
      draw();
    });
    bind("saveVol", () => {
      vol = "봄 메뉴";
      draw();
    });
    draw();
  };
  labs["40"] = () => {
    let left = 1,
      orders = 2,
      also = false;
    lab(
      "회원 수와 결과 행 수를 비교해요",
      "A의 신청 건수를 움직여 보세요. B는 신청이 없을 때에도 결과에 남아야 할까요?",
      `${options("join", ["INNER JOIN", "LEFT JOIN"], 1)}<div class="tool">${range("times", "A의 신청 건수", 0, 3, 1, 2)}<label><input data-lab="one" type="checkbox">B도 신청</label></div><div class="cols"><div data-lab="sources"></div><div data-lab="result"></div></div><div data-lab="code" style="margin-top:14px"></div>`,
    );
    function draw() {
      const members = ["A", "B"],
        bookings = ["수영", "요가", "댄스"].slice(0, orders).map((n) => ["A", n]);
      if (also) bookings.push(["B", "테니스"]);
      const rows = members.flatMap((m) => {
        const found = bookings.filter((r) => r[0] === m);
        return found.length ? found : left ? [[m, "NULL"]] : [];
      });
      $("sources").innerHTML =
        table(
          "회원 표",
          ["회원"],
          members.map((m) => [m]),
        ) + table("신청 표", ["회원", "강좌"], bookings);
      $("result").innerHTML =
        table(`결과 ${rows.length}행`, ["회원", "강좌"], rows, (r) => (r[1] === "NULL" ? "pick" : "")) +
        '<p class="caption">강조한 행은 신청 정보가 없는 회원이에요.</p>';
      $("result").querySelector("tbody").classList.add("fade");
      $("code").innerHTML = formula(
        `FROM members m\n${left ? "LEFT" : "INNER"} JOIN bookings b ON m.id = b.member_id`,
      );
      const missing = members.filter((m) => !bookings.some((r) => r[0] === m));
      say(
        `신청과 짝이 맞는 행이 ${bookings.length}개예요. ` +
          (missing.length
            ? `${missing.join("와 ")}는 ` +
              (left ? "강좌가 NULL인 채 한 줄씩 더 남아요." : "짝이 없어 빠져요.")
            : "두 회원 모두 신청해서 두 방식의 행 수가 같아요."),
      );
    }
    track("times", (v) => {
      orders = v;
      draw();
    });
    select("join", (i) => {
      left = i;
      draw();
    });
    $("one").onchange = (e) => {
      also = e.target.checked;
      draw();
    };
    draw();
  };
  labs["46"] = () => {
    let fill = 0;
    lab(
      "결측치를 채우고 중복을 다시 세어 봐요",
      "표에는 승객 세 명이 있어요. 승객 번호를 비교 기준에 넣을 때와 뺄 때 무엇이 달라질까요?",
      `${options("fill", ["원본", "20으로 채우기", "25로 채우기"], 0)}<div class="tool"><label><input type="checkbox" data-lab="identity">승객 번호도 비교하기</label></div><div data-lab="clean"></div><div data-lab="stats"></div>`,
    );
    function draw() {
      const id = $("identity").checked,
        rows = [
          [101, 20, 1],
          [102, [null, 20, 25][fill], 1],
          [103, 30, 2],
        ],
        seen = new Set();
      const dup = rows.map((r) => {
        const key = JSON.stringify(r.slice(id ? 0 : 1)),
          has = seen.has(key);
        seen.add(key);
        return has;
      });
      $("clean").innerHTML = table(
        "비교할 열　" + (id ? "번호 · " : "") + "나이 · 등급",
        ["번호", "나이", "등급", "중복 여부"],
        rows.map(([p, a, g], i) => [p, a ?? "빈칸", g, dup[i] ? "중복" : "—"]),
        (_, i) => (dup[i] ? "pick" : ""),
      );
      $("stats").innerHTML = tiles(
        ["나이 결측치", "뒤에 나온 중복 행", "전체 행"],
        [fill ? 0 : 1, dup.filter(Boolean).length, 3],
      );
      say(
        dup.includes(true)
          ? "두 번째 행이 첫 번째와 같은 값이 됐어요. 번호를 보면 다른 승객이므로 자동으로 지우면 한 명이 빠져요."
          : id
            ? "세 명의 번호가 모두 달라요. 나이와 등급이 같아도 중복으로 세지 않아요."
            : "지금은 나이와 등급이 모두 같은 행이 없어요. 첫 사람과 같은 나이를 채워 보세요.",
      );
    }
    select("fill", (i) => {
      fill = i;
      draw();
    });
    $("identity").onchange = draw;
    draw();
  };
  labs["49"] = () => {
    let rate = 0.25,
      w = 1,
      last = null,
      n = 0;
    lab(
      "학습률이 다른 세 걸음을 비교해요",
      "곡선의 가장 낮은 점은 w가 3일 때예요. 학습률을 바꾼 뒤 한 걸음씩 움직여 보세요.",
      `<div class="split">${options("rate", ["0.25", "0.5", "1.2"], 0)}${button("move", "한 걸음", true)}</div><div data-lab="curve"></div><div data-lab="loss"></div><div data-lab="code"></div>`,
      "교육용 손실 함수 (w − 3)²예요. 가로축은 w, 세로축은 손실이에요. 확대 범위는 고정했고, 한 번에 세 걸음까지 비교해요.",
    );
    const fmt = (x) => +x.toFixed(4),
      loss = (x) => (x - 3) ** 2;
    function draw() {
      const x = (v) => 240 + v * 32 - 96,
        y = (v) => 224 - v * 5.4,
        next = w - rate * 2 * (w - 3);
      const path = Array.from({ length: 121 }, (_, i) => {
          let v = -3 + i / 10;
          return [x(v), y(loss(v))].join(",");
        }).join(" "),
        gx = x(w),
        gy = y(loss(w));
      $("curve").innerHTML =
        `<svg class="chart" role="img" aria-label="w ${fmt(w)}, 손실 ${fmt(loss(w))}" viewBox="0 0 480 262"><line class="axis" x1="26" x2="452" y1="224" y2="224"/><line class="axis" x1="144" x2="144" y1="12" y2="224"/><text x="18" y="20">손실</text><text x="450" y="246">w</text>${[-3, 0, 3, 6, 9].map((k) => `<text x="${x(k)}" y="247" text-anchor="middle">${k}</text>`).join("")}<polyline points="${path}" class="curve"/>${last !== null ? `<path d="M${x(last)} ${y(loss(last))} L${gx} ${gy}" class="trace"/>` : ""}${n < 3 && Math.abs(next - w) > 0.0001 ? `<circle cx="${x(next)}" cy="${y(loss(next))}" r="9" fill="none" stroke="#9d441d" stroke-dasharray="4 2" stroke-width="2"/>` : ""}<circle data-lab="ball" class="pt" cx="${gx}" cy="${gy}" r="7"/><text x="${gx}" y="${gy - 15}" text-anchor="middle">현재</text></svg>`;
      if (last !== null && !reduced.matches)
        $("ball").animate?.(
          [
            { transform: "translate(" + (x(last) - gx) + "px," + (y(loss(last)) - gy) + "px)" },
            { transform: "translate(0px,0px)" },
          ],
          { duration: 580, easing: "ease-in-out" },
        );
      $("loss").innerHTML = tiles(["이동 횟수", "현재 w", "손실"], [n, fmt(w), fmt(loss(w))]);
      $("code").innerHTML = formula(
        n === 3
          ? "세 걸음을 마쳤어요. 학습률을 다시 골라 보세요."
          : `다음 w = ${fmt(w)} − ${rate} × (${fmt(2 * (w - 3))}) = ${fmt(next)}`,
      );
      $("move").disabled = n === 3 || w === 3;
      say(
        w === 3
          ? "바닥에 닿았어요. 경사가 0이라 더 움직이지 않아요."
          : n === 0
            ? "주황 점이 출발점이고 점선 원이 다음 위치예요. 학습률을 누르면 출발점으로 돌아가요."
            : loss(last) < loss(w)
              ? "최저점을 넘어 더 높은 곳에 도착했어요. 학습률을 작게 바꿔 보세요."
              : "손실이 줄었어요. 다음 경사는 지금 위치에서 다시 구해요.",
      );
    }
    select("rate", (i) => {
      rate = [0.25, 0.5, 1.2][i];
      last = null;
      w = 1;
      n = 0;
      draw();
    });
    bind("move", () => {
      last = w;
      w = w - rate * 2 * (w - 3);
      n++;
      draw();
    });
    draw();
  };
  labs["52"] = () => {
    lab(
      "이웃의 수만 바꿔 분류해요",
      "점 사이 거리는 그대로예요. K를 1에서 3, 5로 바꾸면서 어느 표가 합류하는지 보세요.",
      `<div class="split">${options("k", ["K = 1", "K = 3", "K = 5"], 0)}<small>원은 A · 네모는 B</small></div>
 <svg class="chart" viewBox="0 0 450 308" role="img" aria-label="중심에서 가까운 순서로 A, B, B, A, A"><circle data-lab="ring" cx="225" cy="154" r="48" fill="#d8eee8" stroke="#398876" stroke-dasharray="5 3" style="transition:r .5s ease"/><circle cx="225" cy="154" r="6" fill="#152e36"/><text x="225" y="177" text-anchor="middle">새 점</text>
 ${[
   [258, 138],
   [190, 108],
   [280, 212],
   [127, 189],
   [305, 63],
 ]
   .map(([x, y], i) => {
     const a = i === 0 || i >= 3;
     return `<g data-lab="pt${i}" style="transition:opacity .3s">${a ? `<circle cx="${x}" cy="${y}" r="14" fill="#006457"/>` : `<rect x="${x - 14}" y="${y - 14}" width="28" height="28" fill="#a84d20" rx="2"/>`}<text x="${x}" y="${y + 5}" style="fill:white;font-weight:700" text-anchor="middle">${i + 1}</text></g>`;
   })
   .join("")}</svg><div data-lab="votes"></div>`,
      "사진 특징 사이의 거리를 평면에 옮긴 예시예요. 숫자는 가까운 순서이고 모든 이웃이 한 표씩 가져요.",
    );
    function draw(i) {
      const k = 2 * i + 1,
        order = ["A", "B", "B", "A", "A"].slice(0, k),
        a = order.filter((x) => x === "A").length,
        b = k - a;
      $("ring").setAttribute("r", [48, 92, 141][i]);
      for (let j = 0; j < 5; j++) $("pt" + j).style.opacity = j < k ? 1 : 0.28;
      $("votes").innerHTML = tiles(["A 득표", "B 득표", "예측"], [a, b, a > b ? "A" : "B"], [2]);
      say(
        `가까운 순서로 ${order.join(" · ")}가 투표했어요. ` +
          (k === 3
            ? "가장 가까운 점은 A지만 B가 두 표를 받아요."
            : k === 1
              ? "이번에는 첫 번째 이웃 한 명이 결정해요."
              : "네 번째와 다섯 번째 이웃이 모두 A라서 다시 A가 우세해요."),
      );
    }
    select("k", draw);
    draw(0);
  };

  labs["58"] = () => {
    lab(
      "두 가지 토핑을 함께 고를 수 있을까요?",
      "선택지를 둘 다 눌러 보세요. 입력 방식과 이름을 바꿀 때 제출할 값이 몇 개 남는지 확인해요.",
      `${options("kind", ["checkbox", "radio"], 0)}<div class="tool"><label><input data-lab="same" type="checkbox" checked>두 칸 모두 name="add"</label></div><form data-lab="topping" class="block"><div class="tool"><label><input data-lab="a" name="add" value="shot" type="checkbox" checked>샷 추가</label><label><input data-lab="b" name="add" value="ice" type="checkbox">얼음 추가</label></div></form><div class="tool"></div><div data-lab="sent"></div>`,
      "폼에서 실제 FormData를 읽어요. 서버로 값을 보내지 않아요.",
    );
    function draw() {
      const a = $("a"),
        b = $("b"),
        fd = new FormData($("topping")),
        pairs = [...fd.entries()];
      $("sent").innerHTML = formula(
        pairs.map(([k, v]) => k + "=" + v).join("&") || "전송할 필드가 없어요.",
        `getAll("add") → ${JSON.stringify(fd.getAll("add"))}`,
      );
      say(
        a.type === "radio"
          ? a.name === b.name
            ? "같은 이름의 라디오 버튼은 하나만 선택돼요."
            : "이름이 달라지면 서로 다른 그룹으로 동작해요."
          : "체크박스는 여러 개를 고를 수 있어요. 같은 키의 값을 모두 받을 때 getAll을 써요.",
      );
    }
    function resetInputs() {
      const a = $("a"),
        b = $("b");
      b.name = $("same").checked ? "add" : "flavor";
      b.checked = false;
      a.checked = true;
      draw();
    }
    select("kind", (i) => {
      $("a").type = $("b").type = i ? "radio" : "checkbox";
      resetInputs();
    });
    $("topping").onchange = draw;
    $("same").onchange = resetInputs;
    draw();
  };
  labs["61"] = () => {
    lab(
      "두 상자에 같은 CSS 값을 넣어 봐요",
      "두 상자의 width는 300px이에요. 안쪽 여백을 늘릴 때 어느 쪽의 바깥 테두리가 움직일까요?",
      `<div class="cols">${range("pad", "한쪽 여백", 0, 45, 5, 25)}${range("edge", "한쪽 테두리", 0, 10, 1, 5)}</div><div class="boxes" data-lab="boxes"></div><div data-lab="code"></div>`,
      "좁은 화면에서도 비율을 비교할 수 있게 두 상자를 같은 축척으로 줄였어요. 초록은 내용, 노랑은 안쪽 여백, 남색은 테두리예요.",
    );
    $("boxes").innerHTML = [0, 1]
      .map(
        (i) =>
          `<section style="margin:12px 0;border-right:1px dashed #7a9591;width:${(300 / 410) * 100}%"><b data-lab="desc${i}"></b><div class="boxes"><div data-lab="outer${i}">${["edge", "pad", "core", "pad", "edge"].map((k) => `<span class="${k}" style="transition:width .35s;align-self:stretch;display:grid;align-items:center"></span>`).join("")}</div></div></section>`,
      )
      .join("");
    function draw() {
      const p = +$("pad").value,
        b = +$("edge").value,
        extra = 2 * (p + b);
      for (const i of [0, 1]) {
        const outer = i ? 300 : 300 + extra,
          c = i ? 300 - extra : 300,
          box = $("outer" + i);
        $("desc" + i).textContent = (i ? "border-box" : "content-box") + " · 전체 " + outer + "px";
        box.style.width = outer / 3 + "%";
        [...box.children].forEach((s, j) => (s.style.width = ([b, p, c, p, b][j] / outer) * 100 + "%"));
        box.children[2].textContent = "내용 " + c + "px";
      }
      $("code").innerHTML = formula(`width: 300px;  padding: ${p}px;  border: ${b}px solid;`);
      say(
        `양쪽 여백과 테두리의 합은 ${extra}px이에요. 위는 300px에 그만큼 더하고, 아래는 300px 안에서 내용이 차지할 너비를 ${300 - extra}px로 조정해요.`,
      );
    }
    track("pad", draw);
    track("edge", draw);
    draw();
  };
  labs["75"] = () => {
    let count = 0;
    lab(
      "제출 버튼을 누르기 전에 어떤 검사가 있을까요?",
      "먼저 빈칸으로 제출해 보고, 수량에 2를 넣은 뒤 Enter를 눌러 보세요.",
      `<form data-lab="order" class="block"><div class="tool"><label>수량 <input data-lab="qty" style="width:98px;padding:9px" type="number" required min="1" max="9" aria-label="수량 1에서 9" placeholder="1~9"></label><button type="submit" class="primary">주문 제출</button></div><label><input type="checkbox" data-lab="valid" checked>브라우저의 입력 검사 사용</label></form><div data-lab="trace"></div><div data-lab="shown"></div>`,
      "브라우저의 폼 이벤트를 그대로 사용해요. 모든 제출은 preventDefault()로 이 화면 안에 머물러요.",
    );
    function draw(i) {
      $("trace").innerHTML = flow(["입력 검사", "submit 함수", "이동 취소"], i);
      $("shown").innerHTML = formula(`submit 호출 ${count}회`);
      say(
        i === 0
          ? "필수 조건이나 수량 범위를 벗어났어요. 입력 검사에서 멈춰 submit 함수는 불리지 않았어요."
          : i === 2
            ? `submit 함수가 실행됐어요. 이동은 취소됐고 함수에 도달한 수량은 ${$("qty").value || "빈칸"}이에요.`
            : "수량이 비어 있는 상태에서 시작해요. 1부터 9까지 정수만 허용해요.",
      );
    }
    $("qty").oninvalid = (e) => {
      e.preventDefault();
      draw(0);
    };
    $("order").onsubmit = (e) => {
      e.preventDefault();
      count++;
      draw(2);
    };
    $("valid").onchange = () => {
      $("order").noValidate = !$("valid").checked;
      say($("valid").checked ? "입력 검사를 켰어요." : "입력 검사를 껐어요. 빈칸으로 다시 제출해 보세요.");
    };
    draw(-1);
  };
  labs["78"] = () => {
    let t = 0;
    lab(
      "Promise.all이 끝나면 다른 주문도 멈출까요?",
      "두 요청은 0초에 함께 시작해요. 라떼 품절 시점과 재생 위치를 따로 움직여 보세요.",
      `<div class="tool">${range("fail", "라떼 품절 시점(초)", 1, 4, 1, 1)}${button("playtime", "재생", true)}</div>
 <div class="timeline">${["라떼", "차", "Promise.all"].map((l, i) => `<small>${l}</small><div class="lane"><span data-lab="ln${i}"></span></div>`).join("")}</div>
 <div class="tool">${range("when", "경과 시간(초)", 0, 4, 0.25, 0)}</div><div data-lab="timeread"></div>`,
      "시간을 앞뒤로 옮겨 볼 수 있는 모의 실행이에요. 이 예제에는 나머지 요청을 취소하는 코드가 없어요.",
    );
    function pause() {
      stop();
      $("playtime").textContent = t >= 4 ? "다시 재생" : "재생";
    }
    function draw() {
      const f = +$("fail").value,
        failed = t >= f,
        ready = t >= 3;
      [f, 3, f].forEach((d, i) => {
        const l = $("ln" + i);
        l.style.width = Math.min(d, t) * 25 + "%";
        l.style.background = i !== 1 && failed ? "#a64725" : "#006457";
        l.textContent = t >= d ? d + "초" : "";
      });
      $("timeread").innerHTML = tiles(
        ["라떼", "차", "Promise.all"],
        [failed ? "품절" : "확인 중", ready ? "완성" : "제조 중", failed ? "거절" : "대기"],
      );
      say(
        failed
          ? ready
            ? f < 3
              ? "묶음이 먼저 거절됐는데도 차는 3초에 완성됐어요."
              : "차가 완성돼도 라떼가 실패해서 묶음은 거절돼요."
            : "묶음은 이미 거절됐어요. 차가 완성되는 3초까지 계속 보세요."
          : ready
            ? "차만 완성됐어요. 묶음은 라떼 결과를 기다려요."
            : "두 작업이 독립적으로 진행 중이에요.",
      );
    }
    track("fail", () => {
      pause();
      draw();
    });
    track("when", (n) => {
      t = n;
      pause();
      draw();
    });
    bind("playtime", () => {
      if (customTimer) return pause();
      if (t >= 4) t = 0;
      const update = () => {
        $("when").value = t;
        $("whenv").textContent = t;
        draw();
      };
      update();
      $("playtime").textContent = "일시 정지";
      customTimer = setInterval(() => {
        t += 0.25;
        update();
        if (t >= 4) pause();
      }, 250);
    });
    draw();
  };
  labs["87"] = () => {
    let items = ["라떼", "모카"];
    lab(
      "메모는 첫 칸에 남을까요, 라떼를 따라갈까요?",
      "각 카드가 자기 메모를 기억해요. 라떼에 쓴 메모를 그대로 두고 목록 순서를 바꿔 보세요.",
      `<div class="tool"><label>라떼 메모 <input type="text" data-lab="memo" maxlength="18" value="얼음 적게" style="width:130px"></label>${button("reverse", "순서 뒤집기", true)}${button("prepend", "맨 앞에 녹차 추가")}</div><div class="cols" data-lab="duo"></div>`,
      "같은 종류의 컴포넌트가 내부 state에 메모를 보관하는 상황을 재현해요. 새로 들어온 카드가 이전 위치의 state를 이어받는지 비교하세요.",
    );
    function draw() {
      const old = $("byId")?.getBoundingClientRect();
      $("duo").innerHTML = [0, 1]
        .map(
          (i) =>
            `<div><div class="demoTitle">${i ? "key={menu.id}" : "key={index}"}</div>` +
            items
              .map((v, j) => {
                const flag = i ? v === "라떼" : j === 0;
                return `<div ${flag && i ? 'data-lab="byId"' : ""} class="block" style="margin-bottom:7px;${flag ? "background:var(--ac-s)" : ""}"><div class="split"><b>${v}</b><small>key ${i ? ["라떼", "모카", "녹차"].indexOf(v) + 1 : j}</small></div><div>${flag ? esc($("memo").value || "메모 없음") : "메모 없음"}</div></div>`;
              })
              .join("") +
            "</div>",
        )
        .join("");
      if (old && !reduced.matches)
        $("byId").animate?.(
          [
            { transform: `translateY(${old.top - $("byId").getBoundingClientRect().top}px)` },
            { transform: "translateY(0)" },
          ],
          { duration: 480, easing: "ease-in-out" },
        );
      say("위치 0의 메모는 " + items[0] + " 카드에 보여요. id 1의 메모는 라떼 카드에 보여요.");
    }
    $("memo").oninput = draw;
    bind("reverse", () => {
      items.reverse();
      draw();
    });
    bind("prepend", () => {
      items.unshift("녹차");
      $("prepend").disabled = true;
      draw();
    });
    draw();
  };
  labs["88"] = () => {
    let term = "",
      queue = "",
      title = 3,
      dep = 0,
      phase = 0,
      runs = 1,
      previous = 3;
    const menu = ["라떼", "모카", "녹차"];
    lab(
      "검색어를 바꾼 뒤 한 단계씩 넘겨 보세요",
      "‘모’를 누르고 목록과 탭의 숫자를 비교해요. 다음에는 ‘라’를 눌러 같은 한 건이 나올 때도 효과가 실행될지 확인하세요.",
      `<div class="split"><div class="strip" data-lab="letters">${["모", "라", "차", "없는 메뉴", "지우기"].map((s, i) => button("word" + i, s, i === 0)).join("")}</div><label>의존성 <select data-lab="deps"><option>[count]</option><option>[keyword]</option><option>[]</option><option>생략</option></select></label></div>
 <div class="cols" style="margin-top:17px"><div data-lab="window" class="block" style="padding:0;overflow:hidden;align-self:stretch"><div class="split" style="border-bottom:1px solid var(--line);padding:10px 15px;background:var(--code)"><small>브라우저 탭</small><b data-lab="tabtitle" style="font-size:14px"></b></div><div style="padding:15px"><div data-lab="typed" style="border:1px solid var(--line2);border-radius:6px;padding:6px 11px;margin-bottom:8px"></div><div data-lab="results"></div></div></div>
 <div class="dark" style="padding:15px"><div class="split"><small>실행 순서 · 코드 일부</small><small data-lab="runs"></small></div><pre data-lab="snippet" style="margin-top:12px;font-size:13px"></pre></div></div>
 <div class="split"><div data-lab="phase"></div>${button("advance", "목록 반영 →", true)}</div>`,
      "React의 동작 순서를 나눠 보여 주는 모형이에요. 실제 브라우저는 중간 상태를 그리지 않을 수도 있어요. 첫 실행은 한 번으로 가정하고, 의존성을 바꾸면 처음부터 시작해요.",
    );
    function draw() {
      const shown = menu.filter((m) => m.includes(term)),
        n = shown.length;
      $("tabtitle").textContent = "메뉴 " + title + "개";
      $("typed").textContent =
        (phase === 1 ? "입력 중　" : "검색어　") + ((phase === 1 ? queue : term) || "빈칸");
      $("results").innerHTML =
        menu
          .map(
            (m, i) =>
              `<div class="split" style="padding:7px 1px;transition:opacity .35s;opacity:${shown.includes(m) ? 1 : 0.4};${shown.includes(m) ? "" : "text-decoration:line-through"}"><span>${m}</span><small>${shown.includes(m) ? "표시" : "제외"}</small></div>`,
          )
          .join("") + `<b data-lab="shownN">목록 ${n}개</b>`;
      const deps = [", [count]", ", [keyword]", ", []", ""][dep];
      const rows = [
        phase ? `setKeyword(${JSON.stringify(queue)})` : "// 검색어가 바뀌면 호출\nsetKeyword(next)",
        `// keyword → ${JSON.stringify(term)}\nconst count = shown.length  // ${n}`,
        `useEffect(() => {\n  document.title =\n    \`메뉴 \${count}개\`\n}${deps})`,
      ];
      $("snippet").innerHTML = rows
        .map(
          (x, i) =>
            `<span style="display:block;padding:5px 8px;margin:3px 0;border-left:2px solid ${phase === i + 1 ? "#92efd7" : "transparent"};${phase === i + 1 ? "background:#254d54;color:#baffdf" : ""}">${esc(x)}</span>`,
        )
        .join("");
      $("runs").textContent = "효과 " + runs + "회";
      $("phase").innerHTML = flow(["변경 요청", "화면 반영", "효과 확인"], phase - 1);
      $("advance").textContent = phase === 1 ? "목록 반영 →" : phase === 2 ? "효과 확인 →" : "검색어 선택 ↑";
      $("advance").disabled = phase === 0 || phase === 3;
      [...$("letters").children].forEach(
        (b, i) =>
          (b.disabled = phase === 1 || phase === 2 || ["모", "라", "차", "없는 메뉴", ""][i] === term),
      );
    }
    function init() {
      term = queue = "";
      title = previous = 3;
      runs = 1;
      phase = 0;
      draw();
      say("첫 렌더와 효과가 끝났어요. 목록과 탭이 모두 3개예요.");
    }
    $("deps").onchange = () => {
      dep = $("deps").selectedIndex;
      init();
    };
    ["모", "라", "차", "없는 메뉴", ""].forEach((s, i) =>
      bind("word" + i, () => {
        queue = s;
        phase = 1;
        draw();
        say(`변경을 요청했어요. 지금 이 입력 함수 안에서 읽는 keyword는 아직 ‘${term || "빈칸"}’이에요.`);
      }),
    );
    bind("advance", () => {
      if (phase === 1) {
        previous = menu.filter((m) => m.includes(term)).length;
        term = queue;
        phase = 2;
        draw();
        $("results").classList.add("is-moving");
        say("새 검색어로 목록을 계산해 화면에 반영했어요. 탭 제목은 아직 이전 값이에요.");
        return;
      }
      const current = menu.filter((m) => m.includes(term)).length,
        run = dep === 3 || dep === 1 || (dep === 0 && current !== previous);
      if (run) {
        title = current;
        runs++;
      }
      phase = 3;
      draw();
      $("results").classList.remove("is-moving");
      if (run) flight($("shownN"), $("tabtitle"), title);
      say(
        run
          ? `효과가 실행돼 탭에 ‘메뉴 ${title}개’를 썼어요. ` +
              (current === previous
                ? "표시된 숫자가 같아도 실행 횟수는 늘었어요."
                : "목록과 탭에 같은 수가 보여요.")
          : dep === 2
            ? "빈 배열이라 처음에만 실행해요. 검색으로 결과가 줄어도 탭은 처음 숫자를 유지해요."
            : "검색어가 바뀌어도 count가 같아서 이번 효과는 건너뛰어요.",
      );
    });
    init();
  };

  labs["89"] = () => {
    const menu = [
      { id: 3, name: "모카", price: 5500 },
      { id: 1, name: "아메리카노", price: 4500 },
    ];
    let counts = [0, 0];
    lab(
      "버튼과 장바구니 사이를 따라가요",
      "버튼은 메뉴 번호를 알려 줘요. 같은 메뉴를 두 번 누르면 App에 있는 장바구니의 어느 부분이 바뀔까요?",
      `<div class="cols"><div><div class="demoTitle">MenuCard가 받은 함수</div>${menu.map((m, i) => `<div class="block" style="margin-bottom:10px"><div class="split"><b>${m.name}</b>${button("add" + i, "담기", true)}</div><code class="muted">() => onAdd(${m.id})</code></div>`).join("")}</div><div><div class="demoTitle">App이 관리하는 장바구니</div><div data-lab="cart"></div></div></div><div data-lab="lining"></div>`,
    );
    function draw(i = -1) {
      const sum = counts.reduce((s, n, j) => s + n * menu[j].price, 0);
      $("cart").innerHTML =
        table(
          "합계 " + won(sum),
          ["메뉴", "수량", "금액"],
          menu.flatMap((m, j) => (counts[j] ? [[m.name, counts[j] + "잔", won(m.price * counts[j])]] : [])),
          (r) => (r[0] === menu[i]?.name ? "pick" : ""),
        ) + `<p class="caption">${counts.filter((v) => v).length}종류 · 총 ${counts[0] + counts[1]}잔</p>`;
      $("lining").innerHTML = formula(
        i < 0
          ? "App → MenuCard   onAdd={handleAdd}"
          : `MenuCard → App   handleAdd(${menu[i].id})\n${menu[i].name} 수량 ${counts[i] - 1} → ${counts[i]}`,
      );
      if (i >= 0) {
        flight($("add" + i), $("cart"), menu[i].id);
        say(
          "함수에 전달한 값은 " +
            menu[i].id +
            "예요. App은 해당 메뉴를 찾아 " +
            (counts[i] > 1 ? "기존 행의 수량을 늘렸어요." : "새 행에 한 잔을 담았어요."),
        );
      } else say("함수를 넘긴 상태예요. 아직 아무도 누르지 않아서 0잔이에요.");
    }
    menu.forEach((m, i) =>
      bind("add" + i, () => {
        counts[i]++;
        draw(i);
      }),
    );
    draw();
  };
  labs["91"] = () => {
    const fixtures = [null, "null", "{", "[]", "[{}]", '[{"id":1,"name":"아메리카노","price":4500,"qty":2}]'];
    lab(
      "읽을 수 있는 JSON이라면 계산해도 될까요?",
      "저장값을 하나씩 골라 보세요. 글자를 읽는 데 성공해도 장바구니 형식 검사가 필요한 경우가 있어요.",
      `${options("saved", ["키 없음", "null", "깨진 JSON", "빈 배열", "[{}]", "정상 2잔"], 1)}<div data-lab="raw" style="margin:16px 0"></div><div data-lab="pipeline"></div><div data-lab="storage"></div>`,
      "미리 준비한 값만 JSON.parse로 읽어요. 브라우저의 실제 저장소에는 접근하지 않아요.",
    );
    function draw(i) {
      let value,
        phase = 0;
      const raw = fixtures[i];
      let why = "";
      if (raw === null) why = "저장된 키가 없어서 빈 배열로 시작해요.";
      else
        try {
          value = JSON.parse(raw);
          phase = 2;
          if (!Array.isArray(value))
            why = "문법은 맞지만 배열이 아니에요. 이 상태에서 null.reduce를 읽으면 오류가 나요.";
          else if (
            !value.every(
              (v) =>
                v &&
                Number.isInteger(v.id) &&
                typeof v.name === "string" &&
                Number.isFinite(v.price) &&
                v.price >= 0 &&
                Number.isInteger(v.qty) &&
                v.qty > 0,
            )
          )
            why = "배열 안의 항목에 필요한 필드가 빠졌어요. qty가 없으면 숫자와 더해도 NaN이 돼요.";
          else {
            phase = 3;
            why = value.length
              ? "필드와 수량이 모두 유효해서 합계를 계산해요."
              : "항목이 없는 정상 배열이에요. 합계는 0원이에요.";
          }
        } catch {
          phase = 1;
          why = "JSON 문법을 읽는 도중에 멈췄어요. 예외를 처리하고 빈 배열로 시작해요.";
        }
      const list = phase === 3 ? value : [];
      $("raw").innerHTML = formula('getItem("cart") → ' + (raw === null ? "null" : "'" + raw + "'"));
      $("pipeline").innerHTML = flow(["키 확인", "JSON 문법", "배열과 항목", "합계 계산"], phase);
      $("storage").innerHTML = tiles(
        ["처리", "수량", "결제 금액"],
        [
          phase === 3 ? "사용 가능" : "초깃값 사용",
          list.reduce((s, r) => s + r.qty, 0) + "잔",
          won(list.reduce((s, r) => s + r.qty * r.price, 0)),
        ],
      );
      say(why);
    }
    select("saved", draw);
    draw(1);
  };
  labs["92"] = () => {
    let server = 4500,
      app = 4500,
      cart = 0,
      unit = 0;
    lab(
      "서버와 카드의 가격이 다른 순간을 찾아요",
      "예제 서버의 가격을 바꾸고, 다시 받기 전과 후에 두 잔씩 담아 보세요.",
      `<div class="tool">${button("price", "서버 가격을 4,300원으로", true)}${button("get", "메뉴 다시 받기")}${button("buy", "비우고 두 잔 담기")}</div><div data-lab="prices"></div><div data-lab="api"></div>`,
      "서버 응답을 메모리에서 흉내 내요. 이미 담은 가격은 고정하고, 새로 담을 때만 현재 카드의 단가를 사용해요.",
    );
    function draw(i = -1) {
      $("prices").innerHTML = tiles(
        ["서버의 메뉴", "화면 카드 단가", "장바구니 합계"],
        [won(server), won(app), won(cart * unit)],
        i < 0 ? [] : [i],
      );
      $("api").innerHTML = formula(
        `menus.json  { "id": 1, "price": ${server} }\n장바구니    ${won(unit)} × ${cart}잔`,
      );
      $("price").textContent = server === 4500 ? "서버 가격을 4,300원으로" : "서버 가격을 4,500원으로";
      if (i > 0) flight($("tile" + (i - 1)), $("tile" + i), "₩");
      say(
        server !== app
          ? "서버 파일만 바뀌었어요. 지금 담으면 화면이 기억한 가격을 써요."
          : cart && unit !== app
            ? "새 가격을 받았지만 기존 두 잔의 가격은 담을 때 값이에요. 비우고 다시 담아 보세요."
            : cart
              ? `카드에 표시된 ${won(app)}으로 두 잔을 담아 ${won(cart * unit)}이 됐어요.`
              : "서버와 카드의 단가가 같아요. 서버에서 가격만 바꿔 보세요.",
      );
    }
    bind("price", () => {
      server = server === 4500 ? 4300 : 4500;
      draw(0);
    });
    bind("get", () => {
      app = server;
      draw(1);
    });
    bind("buy", () => {
      unit = app;
      cart = 2;
      draw(2);
    });
    draw();
  };
  labs["93"] = () => {
    let response = 0,
      waiting = false,
      left = true,
      right = true;
    lab(
      "같은 요청을 두 화면에 보내 봐요",
      "직전 요청은 실패했어요. 이번에는 메뉴 네 개가 온다고 가정하고 다시 시도해 보세요.",
      `${options("resp", ["성공 · 4개", "성공 · 0개", "실패 · 404"], 0)}<div class="tool">${range("delay", "응답 대기(초)", 1, 4, 1, 2)}${button("retry", "다시 시도", true)}${button("arrive", "즉시 응답")}</div><div class="cols" data-lab="answers"></div><div data-lab="network"></div>`,
      "실제 네트워크 연결 없이 loading, error, 메뉴를 이 순서로 검사하는 두 화면을 비교해요. 초기화하면 양쪽 모두 실패한 상태로 돌아가요.",
    );
    function draw() {
      $("answers").innerHTML = ["이전 오류 유지", "요청 전에 오류 지우기"]
        .map((k, i) => {
          const err = i ? right : left,
            label = waiting
              ? "불러오는 중"
              : err
                ? "오류 · 다시 시도"
                : response
                  ? "등록된 메뉴가 없어요"
                  : "메뉴 4개";
          return `<div class="block"><small>${k}</small><h3 style="margin-top:12px;min-height:2.7em">${label}</h3><code class="muted">loading = ${waiting}<br>error = ${err ? '"실패"' : "null"}</code></div>`;
        })
        .join("");
      $("retry").disabled = waiting;
      $("arrive").disabled = !waiting;
      $("delay").disabled = waiting;
      for (const b of $("resp").children) b.disabled = waiting;
    }
    function finish() {
      clearTimeout(customTimer);
      customTimer = null;
      waiting = false;
      if (response === 2) left = right = true;
      draw();
      $("network").innerHTML = flow(
        [
          "요청",
          response === 2 ? "404" : "200",
          response === 2 ? "오류" : response ? "빈 배열" : "데이터 4개",
        ],
        2,
      );
      say(
        response === 2
          ? "두 화면 모두 새 오류를 받았어요. 성공 응답으로 다시 시도해 보세요."
          : "응답은 성공했지만 왼쪽은 이전 오류 조건에 먼저 걸려요. 오른쪽은 요청 시작 때 오류를 비워서 새 결과를 보여 줘요.",
      );
    }
    select("resp", (i) => {
      response = i;
      say("다음 응답을 정했어요. 다시 시도를 눌러 반영하세요.");
    });
    bind("retry", () => {
      right = false;
      waiting = true;
      draw();
      $("network").innerHTML = flow(["요청", "응답 대기"], 1);
      say("두 화면이 모두 기다리고 있어요. 오른쪽의 error는 이미 비어 있어요.");
      customTimer = setTimeout(finish, +$("delay").value * 1000);
    });
    bind("arrive", finish);
    draw();
    say("직전 오류가 두 화면에 남아 있어요. 다시 시도를 누르면 오른쪽만 오류를 먼저 지워요.");
  };

  labs[key]();
  return () => {
    stop();
    panel.replaceChildren();
  };
}
