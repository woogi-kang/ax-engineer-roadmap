# 터미널과 Git 17강 · API 키와 환경 변수 관리

> DB 주소 같은 비밀 값을 팀원에게 어떻게 건네는지, 단체방에 붙였거나 `.env.local`을 커밋했을 때 무엇부터 하는지 봐요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/125-secrets-sharing/secrets-sharing-slides.html) · [PDF 받기](https://axroadmap.com/decks/125-secrets-sharing/secrets-sharing-slides.pdf) | [터미널과 Git 16강 · pull 후 실행 오류 해결하기](../124-after-pull) | [터미널과 Git 18강 · 푸시한 커밋 되돌리기](../126-undo-after-push) |

<!-- /curriculum:top -->

순서대로 듣는 중이라면 `.env.local`과 Vercel을 아직 안 배웠어요. 지금은 먼저 볼 것만 보고 18강으로 넘어가요. Next.js 10강까지 마치면 이 강의로 돌아와 나머지를 봐요.

| 언제 | 볼 것 | 알아야 하는 것 |
| --- | --- | --- |
| 지금 | 3~6쪽과 3파트, 실습 1~4번 | 2강의 `git reset`, 5강의 `.gitignore` |
| Next.js 10강을 마친 뒤 | 7쪽, 2파트와 4파트, 실습 5번 | Next.js 9강의 `.env.local`과 `NEXT_PUBLIC_`, 10강의 Vercel 환경 변수 |

`DATABASE_URL`은 Supabase 2강에서 직접 만들어요. 그전에는 비밀번호가 든 DB 주소라고만 알아도 돼요. 팀 레포 `cafe-app` 하나로 kim, lee, park 세 사람이 작업하는 장면이에요.

## 이런 분께 맞아요

- 팀원이 DB 주소를 물어보면 단체방에 붙여 주고 있어요.
- `.env.local`을 커밋해 버렸는데 무엇부터 해야 할지 모르겠어요.
- push했더니 `GH013`, `Push cannot contain secrets`가 떴어요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | :---: | --- |
| 들어가기 | 3–5 | 단체방에 붙인 DB 주소, `.env.local`을 커밋한 레포, 코드와 값이 가는 길 |
| 1. 비밀 값 가려내기 | 6–7 | 남이 알면 곤란한 값, `NEXT_PUBLIC_`이 붙으면 브라우저로 나가요 |
| 2. 값 나눠 주기 | 8–11 | `.env.example`, 값을 건네는 네 가지 길, 무료 볼트 만들기, Vercel 프로젝트 환경 변수 |
| 3. GitHub push protection | 12–13 | `GH013` 메시지 읽기, 기본 설정으로는 못 막는 비밀 |
| 4. 새어 나갔을 때 | 14–19 | 키 바꾸기, 볼트와 Vercel에 새 값 넣기, `git rm --cached`, 팀원의 pull, 지난 커밋에 남은 값 |
| 정리 | 20–21 | 상황별 대처, 점검표 |

## 핵심 개념

### 비밀 값인지 가리는 기준

남이 이 값을 알면 곤란한 일이 생기면 비밀 값이에요. 헷갈리면 비밀로 다뤄요.

| 이름 | 비밀인가요 | 이유 |
| --- | :---: | --- |
| `MENU_API_URL=http://localhost:8000` | 아니에요 | 내 컴퓨터 주소라 남이 쓸 데가 없어요 |
| `NEXT_PUBLIC_SHOP_PHONE=02-123-4567` | 아니에요 | 화면에 이미 보여요 |
| `DATABASE_URL=postgresql://…:비밀번호@…` | 비밀 | DB를 읽고 고치고 지울 수 있어요 |
| GitHub 토큰, 결제나 AI 서비스의 API 키 | 비밀 | 내 이름으로 레포를 고치거나 돈을 써요 |

`NEXT_PUBLIC_`으로 시작하는 이름은 `next build` 때 브라우저로 가는 JS 파일에 글자 그대로 들어가요. 비밀 값에는 붙이지 않아요.

### 코드는 레포로, 값은 레포 밖으로

레포에는 코드와 `.gitignore`, 이름만 적은 `.env.example`을 올려요. 값은 팀 공유 볼트(팀 공유 기능이 있는 비밀번호 관리 도구)에서 받아 각자 `.env.local`에 넣고, 배포된 앱이 쓸 값은 Vercel 프로젝트 환경 변수에 넣어요.

| 값을 건네는 길 | 판정 |
| --- | --- |
| 단체방, 공개 채널에 붙여넣기 | 안 돼요. 방에 있는 모두와 나중에 들어온 사람이 봐요 |
| 1:1 메시지로 주고 바로 지우기 | 급할 때만. 지우기 전까지 양쪽에 남아요 |
| 팀 공유 볼트 | 팀 기본. 볼트 한 곳만 고치면 모두 새 값을 받아요 |
| Vercel 프로젝트 환경 변수 | 배포용. 바꾼 값은 새 배포부터 적용돼요 |

### 무료 볼트 만들기

학교나 회사에서 정한 비밀번호 관리 도구가 있으면 그걸 써요. 없으면 무료로 시작할 수 있는 도구 가운데 팀 인원에 맞는 것을 골라요.

| 도구 | 무료로 같이 쓰는 사람 | 무료로 만드는 칸 |
| --- | --- | --- |
| [Proton Pass](https://proton.me/pass/pricing) | 볼트마다 나까지 세 명 | 볼트 두 개 |
| [Bitwarden](https://bitwarden.com/help/about-organizations/) | 두 명 | 공유 폴더 두 개 |

Proton Pass를 예로 들면 이 순서예요.

1. Create vault를 눌러 팀 레포와 같은 이름(`cafe-app`)으로 볼트를 만들어요.
2. 그 볼트에 메모를 하나 만들고 `.env.local`에 넣을 줄을 그대로 적어요.
3. 볼트 이름 옆의 ⋮에서 Share를 누르고 팀원의 메일을 적어요.
4. 값을 읽기만 할 사람은 Can view, 고칠 사람은 Can edit로 두고 Share vault를 눌러요.
5. 초대받은 사람은 Join shared vault를 누르고, 메모의 값을 자기 `.env.local`에 옮겨요. 계정이 없으면 무료 계정부터 만들어요.

값이 바뀌면 메모만 고쳐요. 팀을 떠난 사람은 ⋮의 Manage access에서 빼고, 그 사람이 본 키도 바꿔요. 무료 한도와 버튼 이름은 2026년 12월 22일에 공식 문서에서 확인했어요. 화면 모양은 조금 다를 수 있어요.

### push protection

공개 레포에 형식이 정해진 비밀(예: `ghp_`로 시작하는 GitHub 토큰)이 든 커밋을 push하면 GitHub가 받기 전에 거절해요. 개인 계정에서는 기본으로 켜져 있어요. DB 연결 문자열이나 형식 없는 비밀번호는 기본 설정으로는 막지 않고, 비공개 레포는 유료 기능(GitHub Secret Protection)을 켜야 검사해요. 마지막 안전망일 뿐이라 처음부터 `.gitignore`로 막아요.

### 새어 나갔을 때의 순서

1. 키를 바꿔요. DB 비밀번호를 다시 만들거나 토큰을 다시 발급해요.
2. 새 값을 볼트와 Vercel 환경 변수에 넣어요. 팀원에게 이 순서를 알리고, 각자 `.env.local`은 아직 그대로 둬요.
3. 한 사람이 파일을 기록에서 빼요. `git rm --cached`로 빼고 `.gitignore`에 적은 뒤 push해요.
4. 팀원은 pull한 뒤 `cp .env.example .env.local`로 파일을 새로 만들고 볼트의 새 값을 넣어요. 3번을 한 사람도 이때 자기 파일을 고쳐요. `npm run dev`는 껐다 켜요.

각자 `.env.local`을 마지막에 고치는 데는 까닭이 있어요. 3번 전에는 이 파일이 아직 git 기록 대상이라, 새 비밀번호를 적고 평소처럼 `git add .`을 치면 방금 바꾼 값이 또 올라가요. 1번과 4번 사이에는 팀원의 앱이 DB에 접속하지 못하니까 미리 알리고 한 번에 끝내요.

3번만 하면 옛 값은 지난 커밋, 이미 clone한 컴퓨터, 캡처에 그대로 남아요. 기록을 고쳐 쓰는 도구(`git filter-repo` 등)도 이미 받은 사람의 복사본은 못 지워서 키 바꾸기를 대신하지 못해요. 고친 기록을 올리려면 force push가 필요해서 팀 전체가 영향을 받기 때문에 이 수업에서는 다루지 않아요.

## 실습

새 폴더 `~/practice/secrets-lab`에서 해요. `.env.local`을 일부러 커밋해 보는 실습이라 `cafe-app`에서는 하지 않아요. 아래 비밀번호는 모두 지어낸 값이에요. 진짜 비밀번호로 연습하지 않고, 이 폴더는 GitHub에 올리지 않아요.

### 1. 실수한 레포 만들기

`.gitignore` 없이 `git add .`을 쳐서 비밀 값이 같이 커밋되는 상황이에요.

```bash
mkdir -p ~/practice/secrets-lab
cd ~/practice/secrets-lab
git init
echo "# secrets-lab" > README.md
echo "MENU_API_URL=http://localhost:8000" > .env.local
echo "DATABASE_URL=postgresql://cafe_user:old-pass-1111@db.example.com:5432/cafe" >> .env.local
git add .
git commit -m "docs: README 추가"
```

커밋 결과에 `create mode 100644 .env.local`이 보여요. 커밋 메시지는 README 이야기뿐이라 비밀 값이 들어간 줄 모르고 지나가기 쉬워요.

### 2. 키를 바꾸고 기록 대상에서 빼기

진짜라면 가장 먼저 DB 비밀번호부터 새로 만들어요. 여기서는 새 비밀번호를 `new-pass-2222`라고 해 볼게요. 새 값을 `.env.local`에 넣기 전에, git이 이 파일을 더는 기록하지 않게 해요.

```bash
git rm --cached .env.local
echo ".env*" >> .gitignore
echo '!.env.example' >> .gitignore
echo "MENU_API_URL=http://localhost:8000" > .env.example
echo "DATABASE_URL=postgresql://cafe_user:[YOUR-PASSWORD]@db.example.com:5432/cafe" >> .env.example
git status --short
git check-ignore -v .env.local
```

`>>`는 파일 끝에 줄을 더해요. `>`로 적으면 원래 있던 `.gitignore`가 지워지니 조심해요. 느낌표가 든 줄은 작은따옴표로 감싸요. 큰따옴표로 감싸면 터미널이 느낌표를 다른 뜻으로 읽어요. `.env.example`은 `.env.local`을 복사하지 않고 이름과 자리 표시만 새로 적어요. 복사하면 값까지 올라가기 쉬워요.

`git status --short`와 `git check-ignore -v`가 이렇게 나오면 돼요.

```
D  .env.local
?? .env.example
?? .gitignore
.gitignore:1:.env*	.env.local
```

```bash
git add .gitignore .env.example
git commit -m "chore: .env.local을 기록에서 빼고 .env.example 추가"
```

이제 VS Code로 `.env.local`을 열어 `old-pass-1111`을 `new-pass-2222`로 바꿔요. `git status --short`에 아무것도 안 나오면 새 값은 기록되지 않아요.

### 3. 지난 커밋에 남은 값 확인하기

```bash
git log --oneline -- .env.local
git show HEAD~1:.env.local
```

`git log`에는 커밋이 두 개 나와요. 넣은 커밋과 뺀 커밋이에요. `git show`에는 옛 비밀번호 `old-pass-1111`이 그대로 보여요. 파일을 빼도 지난 커밋에는 남으니까, 키 바꾸기가 먼저예요.

### 4. 새 팀원이 받을 때

GitHub 대신 내 컴퓨터의 폴더를 받아서 팀원 lee 역할을 해요.

```bash
cd ~/practice
git clone secrets-lab secrets-lab-lee
cd secrets-lab-lee
ls -a
cp .env.example .env.local
git status --short
```

`ls -a`에 `.env.example`은 있고 `.env.local`은 없어요. 복사한 뒤 `[YOUR-PASSWORD]` 자리에 볼트에서 받은 값을 넣어요. 마지막 줄이 아무것도 안 보여 주면 `.env.local`이 무시되고 있다는 뜻이에요.

실습이 끝나면 `secrets-lab`과 `secrets-lab-lee` 폴더는 지워도 돼요.

### 5. 볼트로 값 주고받기

Proton Pass나 Bitwarden 계정이 필요해요. 짝이 있으면 둘이 하고, 혼자라면 메일 주소를 하나 더 써서 두 사람 역할을 해요. 진짜 비밀번호 대신 위의 `new-pass-2222`를 써요.

1. `cafe-app`이라는 볼트를 만들고, 메모에 `DATABASE_URL=postgresql://cafe_user:new-pass-2222@db.example.com:5432/cafe`를 적어요.
2. 다른 메일 주소를 Can view로 초대해요.
3. 초대받은 쪽에서 메모를 열어 `secrets-lab-lee`의 `.env.local`에 옮겨 적어요. 폴더를 지웠다면 4번 실습을 한 번 더 해요.
4. 볼트의 비밀번호를 `new-pass-3333`으로 고치고, 초대받은 쪽에도 새 값이 보이는지 확인해요.

메모를 고친 뒤 상대 화면에 `new-pass-3333`이 보이면 성공이에요. 상대의 `.env.local`은 저절로 바뀌지 않아요. 볼트를 보고 직접 고쳐야 해요.

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `git check-ignore -v .env.local` | `.gitignore` 몇째 줄이 이 파일을 막는지 보여 줘요 |
| `git rm --cached .env.local` | 파일은 두고 git 기록 대상에서만 빼요 (5강) |
| `git log --oneline -- 파일` | 그 파일을 건드린 커밋만 보여요 |
| `git show HEAD~1:파일` | 하나 전 커밋에 있던 그 파일의 내용을 보여요 |
| `cp .env.example .env.local` | 이름만 적힌 파일을 복사해서 내 값 파일을 만들어요 |
| `git reset HEAD~1` | push 전의 마지막 커밋을 풀어요. 파일은 그대로 남아요 (2강) |

## 문제 해결

| 메시지 | 원인과 해결 |
| --- | --- |
| `remote: error: GH013: Repository rule violations found for refs/heads/main.`<br>`remote:     - Push cannot contain secrets` | push protection이 커밋 안의 비밀을 찾았어요. GitHub에는 안 올라갔어요. `locations:` 아래 `commit`, `path` 줄에서 위치를 보고 그 커밋들에서 비밀을 빼요. 마지막 커밋 하나라면 `git reset HEAD~1`(2강)으로 풀고 고쳐서 다시 커밋해요 |
| `! [remote rejected] main -> main (push declined due to repository rule violations)` | 위 GH013과 같이 나오는 줄이에요. push 전체가 거절됐어요 |
| `error: password authentication failed for user "postgres"` (`code: '28P01'`) | 옛 비밀번호를 쓰고 있어요. 파일이 기록에서 빠진 커밋을 pull했는지 보고, 볼트에서 새 값을 받아 `.env.local`을 고치고 `npm run dev`를 다시 켜요. 비밀번호를 바꾼 직후라면 잠깐 뒤 다시 시도해요 |
| `fatal: pathspec '.env.local' did not match any files` | 이미 기록 대상에서 빠진 파일에 `git rm --cached`를 또 쳤어요. `git status --short`로 확인하면 돼요 |
| `error: Your local changes to the following files would be overwritten by merge:`<br>`.env.local` | 팀원이 `.env.local`을 기록에서 뺀 커밋을 받는데, 내 `.env.local`을 고친 상태예요. `mv .env.local .env.local.old`로 이름을 바꾸고 다시 pull한 뒤 `cp .env.example .env.local`로 새로 만들어요. `.env`로 시작하는 이름이어야 `.gitignore`의 `.env*`에 걸려서 레포에 안 올라가요. 필요한 값을 옮겼으면 `.env.local.old`는 지워요 |
| pull한 뒤 `.env.local`이 사라졌어요 | 팀원이 `.env.local`을 기록에서 뺀 커밋을 받으면 내 파일도 지워져요(슬라이드 18쪽). `cp .env.example .env.local` 뒤 볼트의 새 값을 넣어요 |
| Vercel에서 값을 바꿨는데 배포된 앱이 옛 값을 써요 | 환경 변수는 새 배포부터 적용돼요. Next.js 10강에서 본 Redeploy를 눌러요 |
| `git status`에 `.env.local`이 계속 보여요 | `.gitignore`에 `.env*`가 없거나, 이미 커밋된 파일이에요. 커밋된 파일은 `git rm --cached .env.local`로 먼저 빼요 |

## 강사용

<details>
<summary>파일 구조와 다시 만드는 법</summary>

```
slides/
  deck.json        슬라이드 순서와 파트 구분
  *.html           한 장에 한 파일 (1920×1080, 발표자 노트는 <aside>)
tools/
  gen.py           모든 장 생성 (터미널, 다시 그린 화면, 지시선)
  demo.sh          슬라이드에 넣은 git 출력을 임시 폴더에서 실제로 실행
  demo-output.txt  demo.sh가 남긴 출력 (gen.py가 읽어요)
secrets-sharing-slides.html  배포용 HTML
secrets-sharing-slides.pdf   슬라이드 PDF
```

장 배치는 Stageshow 원칙을 따라요. 장마다 주인공(터미널, 다시 그린 화면, 그림) 하나를 크게 두고, 설명은 카드 대신 지시선과 밑줄로 그 위에 붙여요. 강조는 `tools/HIGHLIGHT.md` 표에서 장마다 골라요. 단체방 장은 펜 동그라미와 숫자 올라가기, 커밋 장은 줄 스포트라이트와 옆에서 들어오는 팀원 터미널, 그림 장은 길을 따라 움직이는 점을 써요. push가 막히는 장은 터미널이 한 번 흔들리고 위치 부분을 확대해요. 비밀번호가 바뀌는 장은 값이 바뀌는 효과를 써요. 글자가 한 자씩 찍히는 효과는 쓰지 않아요.

검사, HTML, PDF를 만드는 공용 도구(`check.js`, `build_player.js`, `export.js`)는 맨 위 [tools/](../tools)에 한 벌만 있어요. 명령은 이 폴더에서 쳐요.

```bash
bash tools/demo.sh               # tools/demo-output.txt를 다시 만들어요
python3 tools/gen.py slides
node ../tools/check.js slides shots
node ../tools/build_player.js slides secrets-sharing-slides.html
node ../tools/export.js slides secrets-sharing-slides.pdf
```

`demo.sh`는 bash 3.2, git 2.54.0에서 실행했어요. GitHub 대신 임시 폴더의 로컬 저장소를 `https://github.com/kim/cafe-app.git` 주소로 연결해서 쓰고, 출력에는 그 주소로 적어요. 날짜를 고정해서 커밋 번호가 매번 같게 나와요. 터미널 창에서 보이는 모양대로 `ls -a`는 가로로 옮겼어요. 문제 해결 표의 `would be overwritten by merge` 메시지도 `demo.sh`의 마지막 단계에서 실제로 나온 것이에요. 저장된 파일에서는 표준 출력과 오류 출력이 섞여 `Updating` 줄이 맨 아래에 있지만, 터미널 창에서는 `Updating` 줄이 먼저 보여요.

실행하지 않고 가져온 것과 다시 그린 것은 이래요.

| 장 | 출처 |
| --- | --- |
| 7쪽 `NEXT_PUBLIC_` 빌드 결과 | Supabase 2강에서 Next.js 16.5.1로 실제로 실행한 결과(`114-supabase-database/tools/out/leak-cmd.txt`). 비밀번호는 그때 가린 그대로예요 |
| 16쪽 28P01 오류 | Supabase 2강의 실제 실행 결과(`114-supabase-database/tools/out/dev-wrongpw.log`)에서 몇 줄만 골랐어요 |
| 3쪽 단체방 | 특정 메신저가 아닌 흔한 모양으로 다시 그렸어요 |
| 10쪽 Proton Pass 볼트 | Proton Pass 문서의 버튼 이름(Create vault, Share, Can view, Can edit, Can manage, Share vault)으로 줄여서 다시 그렸어요. 계정을 만들어 눌러 보지는 않았어요 |
| 11쪽 Vercel 환경 변수 | Vercel 문서를 바탕으로 줄여서 다시 그렸어요. 환경 선택 칸은 뺐어요 |
| 12쪽 GH013 메시지 | GitHub 문서의 push protection 예시(토큰 종류, `locations`, `commit`, `path`)와 Microsoft TechWorkshop 자료에 실린 실제 출력의 GH013 줄을 합쳐 다시 그렸어요. 커밋 번호 `8728dbe67`은 문서 예시 값이에요. 우회 링크가 있는 줄은 `…`으로 줄였어요 |
| 15쪽 Supabase 비밀번호 재설정 | Supabase 문서와 대시보드 소스의 문구(Database password, Reset database password, Reset password, Successfully updated database password)를 바탕으로 줄여서 다시 그렸어요 |

확인한 문서(2026년 12월 기준)예요.

- Proton Pass 볼트 만들기와 나누기: https://proton.me/support/pass-vault , https://proton.me/support/pass-share-vault , https://proton.me/support/pass-browser-share
- Proton Pass 무료 요금제(볼트 두 개, 나 말고 두 명): https://proton.me/pass/pricing
- Bitwarden 무료 조직(두 명, 공유 폴더 두 개): https://bitwarden.com/help/about-organizations/
- GitHub push protection 개념: https://docs.github.com/en/code-security/concepts/secret-security/push-protection
- 명령줄에서 막혔을 때: https://docs.github.com/en/code-security/how-tos/secure-your-secrets/work-with-leak-prevention/push-protection-on-the-command-line
- 명령줄 push protection 개념(한 번에 다섯 개까지 표시): https://docs.github.com/en/code-security/concepts/secret-security/command-line-push-protection
- 지원 패턴 표(`postgres_connection_string`은 일반 패턴): https://docs.github.com/code-security/secret-scanning/secret-scanning-patterns
- 저장소에서 민감한 데이터 지우기(먼저 폐기하거나 교체): https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/removing-sensitive-data-from-a-repository
- GH013 실제 출력 예: https://microsoft.github.io/ 의 TechWorkshop 자료
- Supabase DB 비밀번호 재설정: https://supabase.com/docs/guides/troubleshooting/how-do-i-reset-my-supabase-database-password-oTs5sB
- Supabase Postgres Roles(대시보드에서 바꾸기, 멈추지 않음): https://supabase.com/docs/guides/database/postgres/roles
- Vercel 환경 변수(Config와 Secret, 새 배포부터 적용): https://vercel.com/docs/environment-variables
- Next.js 환경 변수(`NEXT_PUBLIC_`, `.gitignore`): https://nextjs.org/docs/app/guides/environment-variables

</details>

---

<!-- curriculum:nav -->

[← 이전: 터미널과 Git 16강 · pull 후 실행 오류 해결하기](../124-after-pull) · [커리큘럼](../README.md) · [다음: 터미널과 Git 18강 · 푸시한 커밋 되돌리기 →](../126-undo-after-push)

<!-- /curriculum:nav -->
