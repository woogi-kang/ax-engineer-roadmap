# 학습 사이트 (site/)

AX 엔지니어 로드맵과 기초 강의를 한곳에 모은 공개 학습 사이트예요. Next.js로 정적 페이지를 만들고 PDF는 Pages Functions에서 R2에 연결해요. [운영 사이트](https://axroadmap.com/)와 [라이선스 안내](../../NOTICE.md)를 확인하세요.

상단 메뉴에서 로드맵, 개발 기초, AX 엔지니어링, 실전 심화, 사례·자료, 채용 현황을 열 수 있어요. 화면이 넓으면 강의 본문 옆에 목차가 보여요. 다른 화면에서는 메뉴 버튼으로 목차를 열어요.

## 실행

Node.js 26과 Python 3.11을 써요. 전체 검증에는 NumPy와 pandas가 필요해요. 아래 명령은 저장소 루트에서 실행해요. 첫 설치와 실습 패키지 다운로드에는 인터넷 연결이 필요해요.

```bash
cd training/site
npm ci
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install numpy==2.2.6 pandas==2.2.3
npm run typecheck
python3 scripts/test_ax_projects.py  # 다운로드용 실습 세 가지를 가상 데이터로 검사해요
npm run dev      # http://localhost:3000 (그림을 복사한 뒤 켜요)
npm run build    # out/에 정적 파일을 만들고, 페이지가 빠짐없이 생겼는지 세고, Python과 SQL을 실행해 수업 출력과 견주고 AX 실습과 검색 링크를 확인해요
PORT=8766 npm run preview &   # PDF 다운로드도 확인하려면 먼저 필요한 PDF를 복원하세요.
# 선택 검사에는 Playwright와 Chromium이 필요해요.
# npm install --no-save --package-lock=false playwright && npx playwright install chromium
npm run qa       # 모든 화면을 1440, 390 폭으로 열어 넘침, 오류, 깨진 링크를 찾아요 (THEME=dark 로 어두운 화면)
npm run qa:click # 찾기, 거르기, 플레이어, 탭, 실습 칸, 확인 문제, 파일 받기, 테마를 눌러 봐요
```

## Cloudflare Pages에서 빌드할 때

저장소 루트에 로드맵과 강의 자료를 함께 체크아웃해요. 사이트의 작업 디렉터리는 `training/site`, 빌드 명령은 `npm run build`, 결과 폴더는 작업 디렉터리 기준 `out`이에요. Node.js 26을 사용하세요. Pages 환경에서는 Python으로 퀴즈 정답을 실행하는 단계만 건너뛰므로 병합 전 GitHub Actions의 `Validate training site` 결과를 확인하세요.

Pages는 레포의 마지막 커밋만 받아요. `sitemap.xml`과 구조화 데이터의 수정일은 Git 기록에서 읽으므로 빌드를 시작할 때 `scripts/fetch-history.mjs`가 기록을 채워요. 파일 내용은 빼고 받아요. 기록을 받지 못하면 수정일을 비워 둔 채 빌드하고 경고를 남겨요.

새 강의 표시는 `training/course-source.json`의 `published`에 기록한 최초 공개일을 기준으로 7일 동안 붙어요.

슬라이드와 PDF는 모두 이 사이트의 `/decks/`에서 열려요. 미리보기와 운영 환경에 R2 바인딩 `COURSE_PDFS`를 설정하고 `functions/`도 함께 배포하세요. [강의 한 편을 만드는 법](../COURSE-WORKFLOW.md)에서 교안 제작부터 PDF 업로드와 운영 확인까지 순서대로 볼 수 있어요. 전환 전에는 미리보기에서 슬라이드 목차와 특정 쪽 링크, 플레이어 안팎의 PDF 버튼, Python·SQL 실행, HTML 미리보기, AX 프로젝트 다운로드를 확인하세요.

빌드 로그에서 배포 파일 수와 용량, 가장 큰 파일, R2에 따로 보관하는 PDF 용량을 확인할 수 있어요. 파일 수가 16,000개 이상이거나 한 파일이 20 MiB 이상이면 경고가 나와요. [Cloudflare Pages 무료 플랜 한도](https://developers.cloudflare.com/pages/platform/limits/)의 80%에 해당해요.

## 내용이 오는 곳

교안은 `training/`에서, 로드맵은 저장소 루트에서 읽어요. AX 실무 강의와 프로젝트는 이 폴더에서 관리해요.

| 사이트 | 원본 |
| --- | --- |
| AX 강의, 에이전트 심화, 실무 프로젝트 | `content/ax/`, `content/harness/`, `public/ax/` (목차, 퀴즈와 연결 정보는 `lib/ax.ts`) |
| 강의 단계, 묶음, 레벨, 챕터, 꿀팁, 소식 | `training/curriculum.json` |
| 목록의 단계별 표시와 짧은 목표 | `content/course-display.json` |
| 직접 해 보기 장면 | `content/experiments/<폴더>.json`. React 장면의 단계별 값은 `scripts/record-react.mjs`가 실제 React로 돌려 `content/experiments/recorded/`에 써요 |
| 아직 장면으로 옮기지 않은 강의의 예측 문제 | `content/experiments.json` |
| 블로그 글 | `training/blog/<이름>/README.md` 하나가 글 하나예요. 양식은 `lib/blog-files.mjs`가 확인해요 |
| 챕터 교안, 학습 목표, 구성(파트와 쪽) | 챕터 `README.md` (`lib/chapter.ts`) |
| 슬라이드, PDF | 빌드할 때 HTML을 `public/decks/`로 복사해요. PDF는 `pdf-manifest.json`에 등록한 버전만 R2에서 불러와요. |
| 로드맵 5단계, 주제 문서, 업무 사례, 공개 사례, 실패·중단 사례, 템플릿, 채용 현황, 용어 사전 | [저장소 루트](../../README.md) (다른 작업본은 `ROADMAP_DIR`로 지정) |
| 챕터 실습 칸(바로 쳐 보기) | 챕터 폴더의 `practice.json` (`scripts/practice/`의 스크립트가 수업 출력에서 만들어요. 형식과 만드는 법은 `scripts/practice/README.md`) |
| 로드맵 주제와 강의 챕터 잇기 | `content/roadmap-links.json` |
| 로드맵 주제 화면의 짧은 글, 소식의 짧은 이름과 그림 | `content/topic-view.json`, `content/updates-view.json` |
| 덱 표지 그림 | `assets/covers/` (`npm run covers -- 폴더`로 찍어요. 표지의 옛 강의 이름은 사이트 이름으로 바꿔 찍어요) |
| 파트 첫 장 그림 | `assets/parts/<폴더>/<쪽>.jpg`, 꿀팁은 `assets/parts/extras/<폴더>/` (`node scripts/shoot-parts.mjs [폴더]`로 찍어요. 덱이나 README 구성 표를 고치면 다시 찍어요) |
| 미니 프로젝트 그림 | `../projects/<이름>/img/` (`npm run figures -- 이름`으로 찍어요. 도해는 `scripts/project-figures/diagrams.mjs`, 예시 답안 화면은 `screens.mjs`에 있어요) |
| 도구 로고 | `assets/logos/` (devicon MIT 컬러 로고, uv, Ollama, MCP, LangChain은 Simple Icons CC0, 로고가 없는 과목의 그림은 Lucide ISC) |

## 주소

| 주소 | 화면 | 영역 |
| --- | --- | --- |
| `/` | 한 줄씩 실행해 보는 코드, 배우는 순서, 실무 과제 다섯 개, 소식 | 공통 |
| `/start/`, `/glossary/` | 이 사이트가 누구를 위한 곳인지와 시작점, 용어 사전 | 공통 |
| `/roadmap/`, `/roadmap/<주제>/` | 상황별 학습 경로 네 가지, 로드맵 5단계와 주제 | 로드맵 |
| `/ax/`, `/ax/<주제>/`, `/ax/projects/<프로젝트>/`, `/ax/lab/` | 도해와 퀴즈가 있는 강의, 실무 프로젝트, 설계 실습 | AX 실무 |
| `/lectures/`, `/lectures/<과목>/`, `/chapters/<폴더>/`, `/tips/`, `/extras/<폴더>/`, `/tips/harness/<주제>/` | 개발 기초 목록과 과목 소개(`content/course-intro.json`), 강의, 실전 심화(번외 강의와 에이전트 심화 목록), 번외 강의, 에이전트 심화 강의. `/tips/harness/`는 `/tips/#harness`로 보내요 | 강의 |
| `/cases/` | 실무 프로젝트, 업무 사례와 양식을 한곳에서 보는 첫 화면 | 사례와 자료 |
| `/library/`, `/library/cases/<id>/` | 업무 사례 목록과 상세 | 사례와 자료 |
| `/library/public/`, `/library/failures/`, `/library/templates/`(+`<양식>/`) | 공개 사례, 실패·중단, 템플릿 | 사례와 자료 |
| `/library/jobs/` | 채용 현황. 머리글 메뉴에만 두고 사례·자료 탭에는 넣지 않아요 | 채용 |
| `/updates/`, `/updates/<폴더>/`, `/legal/` | 소식, 이 사이트에 대해 | 공통 |
| `/blog/`, `/blog/<이름>/`, `/blog/feed.xml` | 강의에 넣지 않은 뉴스·팁·후기, 블로그 RSS | 공통 |
| `/search.json` | 찾기 창 목록(`lib/search.ts`) | 공통 |

## 폴더

| 폴더 | 내용 |
| --- | --- |
| `app/layout.tsx` | 상단 메뉴, 검색, 휴대폰 메뉴, 바닥글 |
| `app/navigation.css` | 화면 너비에 따른 메뉴와 강의 목차 배치 |
| `app/tokens.css` | 색 토큰. 밝은 화면과 어두운 화면(`[data-theme="dark"]`) 두 벌 |
| `app/globals.css` | 여러 화면이 같이 쓰는 모양(타일, 표지 카드, 펼쳐 보기, 거르기 버튼, 찾기 창) |
| `components/ui.tsx` | `Ic`(lucide 아이콘 이름으로), `Ict`(아이콘 칸), `Logo`, `Cover`, `More`(펼쳐 보기), `Crumb`, `PageHead`, `SecHead`, `Diff` |
| `components/` | `ReadingFrame`(강의 화면의 띠, 과목 목차, 제목, 이전·다음), `LessonToc`(이 글의 차례), `MobileMenu`, `Footer`(바닥글), `SearchDialog`, `FilterChips`(거르기), `DeckLayout`(슬라이드와 목차), `ChapterBody`(강의 탭), `LecCard`, `LibTiles` |
| `lib/` | `content.ts`(강의), `roadmap.ts`(로드맵 레포), `links.ts`, `chapter.ts`, `markdown.ts`, `search.ts`, `site.ts`(이름, 메뉴, 아이콘), `logos.ts` |
| `scripts/` | `copy-assets.mjs`, `copy-engines.mjs`, `check-build.mjs`, `check-frames.mjs`(예전 틀로 남은 화면이 있으면 빌드 실패), `practice-check.mjs`, `shoot-covers.mjs`, `shoot-parts.mjs`, `project-figures/`(미니 프로젝트 그림), `check-markdown.mjs`, `qa.cjs`, `practice/`(실습 칸 데이터 만들기) |
| `engines/` | 실습 칸 엔진 코드(파이썬 Pyodide, SQL PGlite, psql 화면 모양). 브라우저 워커와 `scripts/practice-check.mjs`가 같이 써요. `scripts/copy-engines.mjs`가 빌드 전에 `public/engines/`로 복사해요 |
| `app/library/` | 업무 사례, 공개 AX 사례, 실패·중단 사례, 실무 템플릿을 탭으로 연결해요. 채용 현황은 머리글 메뉴에서 열어요. 모양은 `library.css`, 데이터는 `lib/library.ts`(case.json, 공개·실패 사례 JSON, 월간 채용 JSON, 직무 해설과 추가 공고), 거르기는 `components/LibFilter.tsx`(묶음 여러 개와 찾기 칸, 주소 뒤 `?키=값`), 복사 버튼은 `components/CopyText.tsx` |

채용 현황의 전체 목록은 월별 자료와 [직무 해설](../../research/hiring-signals.json), [추가 수집분](../../research/hiring-additions.json)을 합쳐요. 같은 잡코리아 번호로 연결한 해설은 월간 공고에 한 번만 표시해요. 새 자료를 넣을 때는 기존 번호와 출처를 대조하고 보류·미채택 기록을 따로 남겨요. 저장소 루트에서 `npm run test:hiring`으로 중복과 분류를 검사할 수 있어요.

## 여러 작업이 동시에 고칠 때

- 한 화면에만 쓰는 모양은 그 화면 폴더에 `.css`를 두고 `page.tsx`에서 불러요. `globals.css`에는 여러 화면이 같이 쓰는 것만 더해요.
- `layout.tsx`, `tokens.css`, `components/ui.tsx`, `lib/roadmap.ts`는 공통 틀이에요. 고칠 때는 있던 이름을 바꾸지 말고 더하기만 해요.
- 작업 브랜치를 최신 main과 동기화한 뒤 변경 사항을 확인해요.
- 아이콘은 뜻이 있는 자리(단계, 기술 영역, 자료 묶음, 업무 분야)에만 써요. 색은 강조 파랑과 도구 로고 고유색만 써요.
- 숫자와 사례는 저장소에 있는 값만 써요. 지어낸 숫자, 점검 질문, 출력은 넣지 않아요. 사이트에는 옛 과정 이름을 쓰지 않아요.
- `components/ChapterBody.tsx`는 교안을 먼저 보여 주고 슬라이드, 실습, 확인 문제는 탭으로 나눠요. 파이썬 과목은 실습 자리에서 전체 화면 "직접 해 보기"를 열어요. 본문을 그림으로 다시 그린 강의는 `components/lesson/shows.tsx`에 있어요.
- 올리기 전에 `npm run build`와 `npm run qa`가 문제 0건으로 끝나는지 보고, 고친 화면은 1440과 390 폭 스크린샷을 직접 열어 봐요(밝은 화면, 어두운 화면 모두).

## 검색 결과에 보이는 값

- 새 화면은 `lib/seo.ts`의 `pageMeta`로 제목, 설명, 대표 주소를 적어요. `metadata`에 `alternates`를 따로 적으면 RSS 연결이 빠져요.
- 제목은 그 화면만의 말을 앞에 둬요. 길면 `fitTitle`이 사이트 이름부터 빼요. 강의 제목 앞의 과목 이름은 `lib/seo-text.ts`의 `lessonSubject`가 정해요.
- 수정일은 `lib/lastmod.ts`가 Git 기록에서 읽어요. 얕게 받은 레포에서는 비워 두니 손으로 채우지 않아요.
- 도입 시뮬레이션(`/ax/sim/`)은 학습자가 써 보기 전이라 noindex예요. 공개할 때 `scripts/check-seo.mjs`의 `SIMS`에서도 빼요.
- 소유 확인 값은 배포 환경 변수 `NEXT_PUBLIC_GOOGLE_SITE_VERIFICATION`, `NEXT_PUBLIC_NAVER_SITE_VERIFICATION`, `NEXT_PUBLIC_BING_SITE_VERIFICATION`에 넣어요.
- `scripts/check-seo.mjs`가 빌드 뒤에 제목과 설명의 중복, RSS 연결, 빵 부스러기, 날짜를 화면마다 확인해요.

## 확인 문제

챕터 화면의 "확인 문제"는 챕터 폴더의 `quiz.json`에서 와요(`components/quiz/`). 파트마다 2~3문제를 두고, 틀리면 "다시 보기" 버튼이 슬라이드 탭을 그 내용이 있는 쪽으로 열어요(`deck-go`). 고른 답은 화면에만 있고 저장하지 않아요.

```json
{
  "parts": [
    {
      "part": "문자열과 출력",
      "questions": [
        {
          "id": "s1",
          "q": "아래 코드를 실행하면 무엇이 찍히나요?",
          "code": "word = \"python\"\nprint(word[2:5])",
          "choices": ["`yth`", "`tho`", "`thon`"],
          "answer": 1,
          "notes": ["`yth`는 1번 선부터 자른 `word[1:4]`예요.", "", "`thon`은 끝까지 자른 `word[2:6]`이에요."],
          "explain": "`[2:5]`는 2번 선부터 5번 선까지 잘라요.",
          "page": 7,
          "verify": "py"
        }
      ]
    }
  ]
}
```

- `part`는 챕터 README 구성 표의 파트 이름에서 앞 번호를 뺀 것이에요. 들어가기와 정리 파트에는 문제를 두지 않아요.
- `notes`는 보기마다 왜 틀렸는지 적는 칸이에요. 틀린 보기를 고르면 그 줄이 먼저 나와요. 보기와 개수를 맞추고 정답 자리는 `""`로 비워요. 없어도 되지만, 새 문제에는 적어요.
- 번외 강의는 `extras/<이름>/quiz.json`에 같은 형식으로 둬요. `code`의 색은 정규 강의는 번호로, 번외는 이름으로 정해요(`react-`로 시작하면 tsx, 나머지는 bash).
- `answer`는 정답 보기 번호(0부터), `page`는 다시 볼 슬라이드 쪽이에요. 그 파트 쪽 안이어야 해요.
- 문제, 정답, 해설은 교안과 덱의 실제 출력에만 근거해요. 그 챕터까지 배운 범위(`training/scope/`의 범위 파일)를 넘지 않아요.
- `verify: "py"`를 붙이면 점검할 때 `code`를 python3로 실행해서 출력이 정답 보기와 같은지 봐요.
- `npm run quiz`(빌드 뒤에도 저절로 돌아요)가 형식, 파트 이름, 쪽 번호, 정답 번호, 실행 결과를 확인해요.
