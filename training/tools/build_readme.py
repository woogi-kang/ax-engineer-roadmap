"""curriculum.json 하나로 README의 표와 이동 링크를 만들어요.

    python3 tools/build_readme.py          # README를 고쳐 써요
    python3 tools/build_readme.py --check  # 고칠 게 있으면 목록을 보여 주고 1로 끝나요

<!-- curriculum:이름 --> 와 <!-- /curriculum:이름 --> 사이만 바꿔요. 그 밖의 글은 그대로 둬요.
"""
import hashlib
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
WJ = "&#8288;"


def nobreak(word):
    return WJ.join(word)


def block(text, name, body):
    start, end = f"<!-- curriculum:{name} -->", f"<!-- /curriculum:{name} -->"
    pat = re.compile(re.escape(start) + r".*?" + re.escape(end), re.S)
    if not pat.search(text):
        raise SystemExit(f"표시가 없어요: {start}")
    return pat.sub(lambda m: f"{start}\n\n{body}\n\n{end}", text, count=1)


def pdf(slides):
    return slides.removesuffix(".html") + ".pdf"


def check_pdf_manifest(root, data):
    manifest = json.loads((root / "pdf-manifest.json").read_text(encoding="utf-8"))
    entries = data["chapters"] + [dict(e, dir="extras/" + e["dir"]) for e in data["extras"]]
    names = {f"{c['dir']}/{pdf(c['slides'])}" for c in entries}
    if not isinstance(manifest, dict) or manifest.keys() != names or len(names) != len(entries):
        raise SystemExit("pdf-manifest.json and curriculum.json list different PDFs")
    for c in entries:
        html = root / c["dir"] / c["slides"]
        name = f"{c['dir']}/{pdf(c['slides'])}"
        item = manifest[name]
        path = root / name
        for need in (html, html.with_name("README.md")):
            if not need.is_file() or not need.resolve().is_relative_to(root.resolve()):
                raise SystemExit(f"Missing or invalid path: {need}")
        # v1 pins the PDF digest. v2 pins only the deck HTML; CI builds and uploads that PDF after merge.
        v1 = isinstance(item, dict) and "sha256" in item
        if (not isinstance(item, dict)
                or item.get("htmlSha256") != hashlib.sha256(html.read_bytes()).hexdigest()
                or (not v1 and item.keys() != {"htmlSha256"})
                or (v1 and (type(item.get("bytes")) is not int or item["bytes"] <= 0
                            or not isinstance(item["sha256"], str)
                            or not re.fullmatch(r"[a-f0-9]{64}", item["sha256"])))):
            raise SystemExit(f"Invalid or outdated pdf-manifest.json entry: {name} "
                             f"(after changing the deck, run: cd training/site && npm run pdf -- index {c['dir']})")
        # Clean checkouts omit the PDF. An author's local export must match the published v1 version.
        if v1 and (path.exists() or path.is_symlink()):
            if (not path.is_file() or not path.resolve().is_relative_to(root.resolve())
                    or path.stat().st_size != item["bytes"]
                    or hashlib.sha256(path.read_bytes()).hexdigest() != item["sha256"]):
                raise SystemExit(f"Local PDF differs from pdf-manifest.json: {name}")
    return manifest


def number_chapters(data):
    """과목(stages) 안에서 1부터 세는 번호를 붙이고, 학습 순서대로 늘어놓아요. 사이트(lib/content.ts)와 같은 규칙이에요.

    묶음에는 폴더 번호가 from~to인 챕터와 also에 적은 번호의 챕터가 들어가요. 묶음 안의 순서는 chapters에 적은 순서예요."""
    ordered = []
    for stage in data["stages"]:
        seq = 0
        for g in stage["groups"]:
            for c in data["chapters"]:
                no = c["dir"].split("-")[0]
                if int(g["from"]) <= int(no) <= int(g["to"]) or no in g.get("also", []):
                    if "subject" in c:
                        raise SystemExit(f"{c['dir']}: 묶음 두 곳에 들어 있어요")
                    seq += 1
                    c["subject"], c["seq"] = stage["title"], seq
                    ordered.append(c)
    loose = [c["dir"] for c in data["chapters"] if "subject" not in c]
    if loose:
        raise SystemExit(f"과목 묶음에 없는 챕터: {', '.join(loose)}")
    return ordered


def label(ch):
    return f"{ch['subject']} {ch['seq']}강 · {ch['title']}"


def main():
    check = "--check" in sys.argv
    data = json.loads((ROOT / "curriculum.json").read_text(encoding="utf-8"))
    pages, extras = data["pages"], data["extras"]
    chapters = number_chapters(data)
    updates = data.get("updates", [])
    by_dir = {c["dir"]: c for c in chapters}
    out = {}

    def edit(path, *blocks):
        path = ROOT / path
        text = out.get(path) or path.read_text(encoding="utf-8")
        for name, body in blocks:
            text = block(text, name, body)
        out[path] = text

    check_pdf_manifest(ROOT, data)

    # 맨 위 README: 커리큘럼 표
    rows = [
        f"| 챕터 | {nobreak('분류')} | 한 줄 목표 | {nobreak('슬라이드')} | {nobreak('PDF')} |",
        "| --- | --- | --- | --- | --- |",
    ]
    for c in chapters:
        rows.append(
            f"| [{label(c)}](./{c['dir']}) | {nobreak(c['track'])} | {c['goal']} "
            f"| [{nobreak('열기')}]({pages}/{c['dir']}/{c['slides']}) | [{nobreak('받기')}]({pages}/{c['dir']}/{pdf(c['slides'])}) |"
        )
    extra_rows = lambda prefix: [
        f"| {nobreak('제목')} | 다루는 내용 | {nobreak('슬라이드')} | {nobreak('PDF')} |",
        "| --- | --- | --- | --- |",
    ] + [
        f"| [{e['title']}]({prefix}{e['dir']}) | {e['summary']} "
        f"| [{nobreak('열기')}]({pages}/extras/{e['dir']}/{e['slides']}) | [{nobreak('받기')}]({pages}/extras/{e['dir']}/{pdf(e['slides'])}) |"
        for e in extras
    ]
    edit("README.md", ("chapters", "\n".join(rows)), ("extras", "\n".join(extra_rows("./extras/"))))
    edit("extras/README.md", ("extras", "\n".join(extra_rows("./"))))

    # 릴리스 노트: 맨 위 README에는 최근 3개, updates/README.md에는 전부 (최신이 위)
    for u in updates:
        if not (ROOT / "updates" / u["dir"] / "README.md").exists():
            raise SystemExit(f"파일이 없어요: updates/{u['dir']}/README.md")
    news = sorted(updates, key=lambda u: u["date"], reverse=True)
    note_rows = lambda items, prefix: [
        f"| {nobreak('날짜')} | 릴리스 노트 | 바뀐 점 |",
        "| --- | --- | --- |",
    ] + [f"| {u['date']} | [{u['title']}]({prefix}{u['dir']}) | {u['summary']} |" for u in items]
    edit("README.md", ("updates", "\n".join(note_rows(news[:3], "./updates/") + ["", "지난 릴리스 노트는 [전체 목록](./updates)에서 봐요."])))
    edit("updates/README.md", ("updates", "\n".join(note_rows(news, "./"))))
    for u in updates:
        edit(f"updates/{u['dir']}/README.md", ("nav", "[릴리스 노트 목록](../README.md) · [커리큘럼](../../README.md)"))

    # 챕터 README: 맨 위 표와 맨 아래 이동 링크
    for i, c in enumerate(chapters):
        prev = chapters[i - 1] if i > 0 else None
        nxt = chapters[i + 1] if i + 1 < len(chapters) else None
        prev_cell = f"[{label(prev)}](../{prev['dir']})" if prev else "없음"
        next_cell = f"[{label(nxt)}](../{nxt['dir']})" if nxt else "준비 중"
        top = "\n".join([
            f"| {nobreak('슬라이드')} | 이전 챕터 | 다음 챕터 |",
            "| --- | --- | --- |",
            f"| [브라우저로 열기]({pages}/{c['dir']}/{c['slides']}) · [PDF 받기]({pages}/{c['dir']}/{pdf(c['slides'])}) | {prev_cell} | {next_cell} |",
        ])
        nav = []
        if prev:
            nav.append(f"[← 이전: {label(prev)}](../{prev['dir']})")
        nav.append("[커리큘럼](../README.md)")
        if nxt:
            nav.append(f"[다음: {label(nxt)} →](../{nxt['dir']})")
        edit(f"{c['dir']}/README.md", ("top", top), ("nav", " · ".join(nav)))

    # 번외 README: 맨 위 표와 맨 아래 이동 링크
    for e in extras:
        related = ", ".join(f"[{label(by_dir[d])}](../../{d})" for d in e["related"])
        top = "\n".join([
            f"| {nobreak('슬라이드')} | 관련 챕터 | 번외 목록 |",
            "| --- | --- | --- |",
            f"| [브라우저로 열기]({pages}/extras/{e['dir']}/{e['slides']}) · [PDF 받기]({pages}/extras/{e['dir']}/{pdf(e['slides'])}) | {related} | [번외 목록](../README.md) |",
        ])
        edit(f"extras/{e['dir']}/README.md", ("top", top), ("nav", "[커리큘럼](../../README.md) · [번외 목록](../README.md)"))

    # 미니 프로젝트: 과목 끝에서 배운 걸 다시 써 보는 프로젝트. 과목마다 하나, 복습 강의는 한 과목 안에서만 골라요.
    projects = data.get("projects", [])
    stage_of = {}
    for p in projects:
        review = [c for c in chapters if any(int(r["from"]) <= int(c["dir"].split("-")[0]) <= int(r["to"]) for r in p["review"])]
        if not review:
            raise SystemExit(f"미니 프로젝트 {p['dir']}: 복습 강의가 없어요")
        subjects = {c["subject"] for c in review}
        if len(subjects) != 1:
            raise SystemExit(f"미니 프로젝트 {p['dir']}: 복습 강의가 과목 여러 곳에 걸쳐 있어요({', '.join(sorted(subjects))})")
        subject = review[0]["subject"]
        if subject in stage_of.values():
            raise SystemExit(f"미니 프로젝트 {p['dir']}: {subject} 과목에 프로젝트가 이미 있어요")
        if not (ROOT / "projects" / p["dir"] / "README.md").exists():
            raise SystemExit(f"파일이 없어요: projects/{p['dir']}/README.md")
        stage_of[p["dir"]] = subject
        p["subject"], p["reviewed"] = subject, review

    def seq_range(review):
        seqs = sorted(c["seq"] for c in review)
        return f"{seqs[0]}~{seqs[-1]}강" if len(seqs) > 1 else f"{seqs[0]}강"

    project_rows = lambda prefix: [
        f"| {nobreak('과목')} | 미니 프로젝트 | 한 줄 목표 | {nobreak('난이도')} | {nobreak('시간')} |",
        "| --- | --- | --- | --- | --- |",
    ] + [
        f"| {p['subject']} | [{p['title']}]({prefix}{p['dir']}) | {p['goal']} | {p['level']} | {p['hours']}시간 |"
        for p in projects
    ]
    if projects:
        edit("README.md", ("projects", "\n".join(project_rows("./projects/"))))
        edit("projects/README.md", ("projects", "\n".join(project_rows("./"))))
    for p in projects:
        top = "\n".join([
            f"| {nobreak('과목')} | {nobreak('난이도')} | 예상 시간 | 복습 강의 |",
            "| --- | --- | --- | --- |",
            f"| {p['subject']} | {p['level']} | {p['hours']}시간 | {p['subject']} {seq_range(p['reviewed'])} |",
        ])
        edit(f"projects/{p['dir']}/README.md", ("top", top), ("nav", "[미니 프로젝트 목록](../README.md) · [커리큘럼](../../README.md)"))

    changed = [p for p, t in out.items() if p.read_text(encoding="utf-8") != t]
    if check:
        for p in changed:
            print("다시 만들어야 해요:", p.relative_to(ROOT))
        sys.exit(1 if changed else 0)
    for p in changed:
        p.write_text(out[p], encoding="utf-8")
        print("고쳤어요:", p.relative_to(ROOT))


if __name__ == "__main__":
    main()
