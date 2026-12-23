# 골목 플리마켓 안내 페이지

<!-- curriculum:top -->

| 과&#8288;목 | 난&#8288;이&#8288;도 | 예상 시간 | 복습 강의 |
| --- | --- | --- | --- |
| HTML과 CSS | 기초 | 3시간 | HTML과 CSS 1~12강 |

<!-- /curriculum:top -->

> 동네 플리마켓을 알리는 두 쪽짜리 페이지를 처음부터 만들어요. 행사 소개, 판매자 8팀, 칸을 합친 시간표, 참가 신청서를 HTML 태그로 짓고, `style.css` 하나로 꾸민 뒤 flex와 grid로 놓고 휴대폰 폭에 맞춰요. HTML과 CSS 과목에서 배운 태그와 속성을 한 사이트에서 다시 써요.

## 완성하면

`index.html`과 `apply.html`이 같은 메뉴와 같은 `style.css`를 나눠 쓰고, `apply.html`의 신청서는 적은 값을 주소에 실어 `index.html`로 넘겨요.

![완성 화면: 폭 390, 700, 1280에서 본 index.html 배치](./img/flea-market-three-widths.png)

**기대 결과**
- F5로 연 Chrome의 `127.0.0.1:3000/index.html` 탭 제목이 `골목 플리마켓`이고, 두 페이지 맨 위에 같은 메뉴(행사 소개, 판매자, 시간표, 오시는 길, 참가 신청)가 있어요. `apply.html`에서 시간표를 누르면 `index.html#schedule` 자리로 가요.
- 시간표 6줄(11:00~16:00)이 모두 3칸을 차지해요. 칸을 합친 곳은 `colspan="2"` 두 곳, `rowspan="2"` 두 곳이에요.
- 신청서를 채워 신청하기를 누르면 `index.html`이 다시 열리고, 주소 `?` 뒤에 `team=`, `owner=`, `email=`, `kind=`, `size=`, `rent=`, `people=`, `day=`, `msg=` 짝이 실려요. 빌릴 것을 둘 고르면 `rent=`가 두 번 나와요.
- [validator.w3.org/nu](https://validator.w3.org/nu/)에서 두 페이지 모두 Error가 0개예요.
- F12 기기 툴바로 폭을 390, 700, 1280으로 바꾸면 판매자 카드가 한 줄에 1장, 2장, 3장이고, 1280에서만 오시는 길이 오른쪽 칸에 있어요.

**결과물**
| 파일 | 자리 | 내용 |
| --- | --- | --- |
| `index.html` | `~/flea-market/index.html` | 행사 소개, 판매자 8팀, 시간표, 오시는 길 |
| `apply.html` | `~/flea-market/apply.html` | 참가 방법, 참가 신청서, 챙겨 오면 좋은 것 |
| `style.css` | `~/flea-market/style.css` | 두 페이지가 같이 쓰는 모양 |
| `market.png` | `~/flea-market/images/market.png` | 시작 파일로 받는 골목 그림 |
| `map.png` | `~/flea-market/images/map.png` | 시작 파일로 받는 지도 그림 |
| `launch.json` | `~/flea-market/.vscode/launch.json` | [HTML 문서 구조](../../54-html-basics)에서 만든 파일을 복사해요 |

창 폭에 따라 이렇게 놓여요.

- 컴퓨터(900px 이상): 맨 위에 메뉴, 제목, 인사말이 든 머리 띠가 있어요. 그 아래 왼쪽 넓은 칸에 본문이 있고, 오른쪽 260px 칸에 오시는 길(`apply.html`은 챙겨 오면 좋은 것)이 있어요. 행사 소개는 그림 옆에 글이 오고, 판매자 카드는 한 줄에 세 장이에요. 이번 달에 처음 온 B1 카드만 두 칸을 차지해서 세 줄이 꽉 차요. 맨 아래에 바닥 띠가 있어요.
- 태블릿(600px~899px): 판매자 카드가 한 줄에 두 장이고, 그림 옆에 글이 와요. 오시는 길은 본문 아래로 내려가요.
- 휴대폰(600px 미만): 모두 한 줄로 쌓여요. 메뉴는 폭이 모자라면 다음 줄로 넘어가고, 그림 아래에 글이, 판매자 카드는 한 줄에 한 장이에요.

## 준비

- VS Code와 확장: [HTML 문서 구조](../../54-html-basics)에서 설치한 Live Preview, 저장할 때 정리하는 Prettier를 그대로 써요. 브라우저는 Chrome이에요.
- 폴더: `mkdir ~/flea-market`로 만들고 File > Open Folder로 열어요.
- `launch.json`: [HTML 문서 구조](../../54-html-basics)에서 만든 `~/profile/.vscode` 폴더를 통째로 `~/flea-market` 안에 복사해요. `~/profile`을 지웠으면 그 강의의 "수업 launch.json 넣기" 내용대로 `.vscode/launch.json`을 새로 만들어요. F5를 누르면 Chrome이 `http://127.0.0.1:3000/지금 연 파일`을 열어요.
- [시작 파일](./starter/) 세 개를 받아요.
  - [info.txt](./starter/info.txt): 페이지에 들어갈 글감이에요. 행사 정보, 판매자 8팀, 시간표, 신청서에 받을 것이 적혀 있어요. 옆에 열어 두고 옮겨 써요.
  - [market.png](./starter/market.png), [map.png](./starter/map.png): 폴더에 `images` 폴더를 만들고 그 안에 넣어요. 둘 다 Pillow로 그린 그림이에요.
- 뼈대 코드는 없어요. 빈 파일에서 시작해요. JavaScript는 쓰지 않아요.

## 단계

### 1. 뼈대를 세우고 행사 소개를 적어요

**목표**: `index.html`에 행사 이름, 인사말, 행사 소개가 글자 모양까지 맞게 보여요.

**할 일**
1. `index.html`을 만들고 `!` + `Tab`으로 뼈대를 채워요.
2. `lang`은 `ko`로 바꾸고 `viewport` 줄은 지워요(7단계에서 다시 넣어요). 탭 제목(`title`)은 `골목 플리마켓`이에요.
3. `body`에 행사 이름(`h1`), 인사말(`p`), 행사 소개 제목(`h2`)과 소개 문단을 info.txt에서 옮겨 적어요.
4. 이번 장 날짜는 `strong`으로 감싸요.
5. 다음 장과 장소는 한 문단 안에 적고 `br`로 줄만 바꿔요.
6. "비가 오면 다음 주 토요일로 미뤄요"의 "다음 주"를 `em`으로 감싸요.
7. 맨 아래에 `&copy; 2026 골목 플리마켓` 한 줄을 두고 저장해요.
8. Show Preview로 서버를 켠 뒤 F5로 Chrome에서 `127.0.0.1:3000/index.html`을 열어요.

**완료 기준**
- Chrome 탭 제목이 `골목 플리마켓`이에요.
- `2027년 4월 10일 토요일`은 굵게, "다음 주"는 기울어져 보여요.
- 다음 장과 장소가 한 문단 안에서 두 줄로 나뉘어 보이고, 맨 아래에 `© 2026 골목 플리마켓`이 보여요.

<details><summary>힌트</summary>

info.txt처럼 엔터를 쳐도 화면에서는 한 줄로 붙어요. 문단이 바뀌면 `p`를 닫고 새로 열고, 문단 안에서 줄만 바꿀 때 `br`을 써요. 저장하면 Prettier가 `<br>`을 `<br />`로 바꿔 적어요.

</details>

다시 볼 강의: [HTML 문서 구조](../../54-html-basics), [텍스트 태그](../../55-html-text)

### 2. 메뉴로 두 쪽을 잇고 그림을 넣어요

**목표**: 두 페이지가 같은 메뉴로 이어지고, 골목 그림과 지도, 전화와 메일 링크가 들어가요.

**할 일**
1. `apply.html`을 같은 뼈대로 만들고 제목 `참가 신청`과 인사말만 적어요. 폼은 4단계에서 넣어요.
2. 두 페이지 `body` 맨 위에 같은 메뉴 줄을 넣어요. `행사 소개 | 판매자 | 시간표 | 오시는 길 | 참가 신청`처럼 `a`를 `|`로 나눠요.
3. `index.html`의 행사 소개 아래에 판매자 소개, 시간표, 오시는 길 제목(`h2`)을 먼저 적고 `id`(`sellers`, `schedule`, `contact`)를 붙여요. 판매자와 시간표의 내용은 3단계에서 채워요.
4. 메뉴의 주소는 `index.html`, `index.html#sellers`, `index.html#schedule`, `index.html#contact`, `apply.html`로 적어요.
5. 행사 소개 글 바로 아래에 `figure`로 `images/market.png`와 설명 한 줄(`figcaption`)을 넣어요. `alt`를 적고 `width`만 320으로 줘요.
6. 오시는 길에 `images/map.png`(예시 답안은 `width="240"`), 전화(`tel:`) 링크, 새 탭으로 여는 큰 지도 링크(`target="_blank"`)를 넣어요.
7. 맨 아래 저작권 줄에 메일(`mailto:`) 링크를 붙여요.

**꼭 지킬 것**
- 메뉴 주소에 `#sellers`만 적지 말고 앞에 `index.html`을 붙여요. 그래야 `apply.html`에서 눌러도 그 자리로 가요.
- 그림은 `images` 폴더 안에 두고 `images/market.png`처럼 소문자 경로로 불러요.

**완료 기준**
- 두 페이지의 메뉴로 서로 오가고, `apply.html`에서 "시간표"를 누르면 주소가 `index.html#schedule`이 되며 시간표 제목 자리로 가요.
- 골목 그림과 지도가 깨진 표시 없이 보이고, F12 Console에 그림 주소의 404가 없어요. `favicon.ico` 404 한 줄은 떠도 괜찮아요.
- "큰 지도에서 보기" 같은 지도 링크는 새 탭으로 열려요.

<details><summary>힌트</summary>

그림 자리에 깨진 표시와 alt 글만 보이면 F12 Console의 404 주소를 탐색기와 견줘요. `Images`와 `images`처럼 대소문자만 달라도 다른 폴더예요. `favicon.ico`는 Chrome이 탭에 그릴 작은 그림을 스스로 찾다가 못 찾은 것이라 고칠 곳이 없어요.

</details>

다시 볼 강의: [링크와 이미지](../../56-html-links-images)

### 3. 판매자 목록과 시간표를 넣어요

**목표**: 판매자 8팀이 목록으로, 시간표가 칸을 합친 표로 보여요.

**할 일**
1. 2단계의 `|` 메뉴를 `ul`과 `li`로 바꿔요. 두 페이지 모두예요.
2. 판매자 8팀을 팀마다 제목(`h3`, 자리 번호 포함), 한 줄 소개(`p`), 파는 것 목록(`ul`)으로 적어요. 예: `A1 할머니 손뜨개`.
3. `apply.html`에 참가 방법 제목(`h2`)과 세 줄을 `ol`로 적어요. 순서에 뜻이 있어서 `ol`이에요. 그 아래에 챙겨 오면 좋은 것도 제목(`h2`)과 `ul`로 적어요.
4. info.txt의 시간표를 `table`로 옮겨요. `caption`, `thead`, `tbody`를 쓰고, 시간 칸은 `th`예요.
5. "두 마당 같이"는 `colspan="2"`, "두 시간"은 `rowspan="2"`로 칸을 합쳐요.

**완료 기준**
- 판매자 소개에 `A1 할머니 손뜨개`부터 `B4 옛날 물건 가게`까지 8팀이 제목, 한 줄 소개, 글머리 점 목록으로 보여요.
- `apply.html`의 참가 방법 앞에 1, 2, 3 번호가 붙어요.
- 시간표 제목 줄 아래 6줄(11:00~16:00)이 모두 3칸 폭에 맞고, 오른쪽으로 튀어나온 칸이 없어요. `장 열기`, `장 닫기, 같이 치우기`는 두 마당에 걸치고, `거리 공연`, `업사이클 만들기`는 두 줄에 걸쳐요.

![시간표의 3칸 격자와 colspan, rowspan으로 합친 칸](./img/flea-market-timetable-cells.png)

<details><summary>힌트</summary>

줄마다 차지한 칸 수를 세어 모두 3칸인지 봐요. `rowspan="2"`를 준 칸은 아래 줄에서도 한 칸을 차지하니, 아래 줄에서는 그 칸을 빼고 적어요. 칸이 오른쪽으로 튀어나오면 아래 줄에 칸을 또 적은 거예요.

</details>

다시 볼 강의: [목록과 표](../../57-html-lists-tables)

### 4. 참가 신청서를 만들고 주소로 확인해요

**목표**: `apply.html`의 신청서를 보내면 적은 값이 `index.html` 주소 뒤에 `이름=값` 짝으로 실려요.

**할 일**
1. `apply.html`의 참가 방법과 챙겨 오면 좋은 것 사이에 신청서 제목(`h2`)과 `<form action="index.html">`을 만들어요. `method`는 적지 않아요(get).
2. info.txt의 "신청서에 받을 것"을 칸으로 만들어요. 글자 칸은 `text`, 이메일은 `email`, 함께 오는 사람은 `number`(`min` 1, `max` 4, `value` 1), 참가할 날은 `date`, 하고 싶은 말은 `textarea`예요.
3. 파는 물건은 `select`와 `option`, 자리 크기는 `radio`(한 칸에 `checked`), 빌릴 것은 `checkbox`예요.
4. 글자 칸마다 `label`의 `for`와 칸의 `id`를 맞춰요.
5. "꼭"이라고 적힌 칸(팀 이름, 대표자 이름, 이메일, 참가할 날)에 `required`를 붙여요.
6. 맨 끝에 `<button>신청하기</button>`을 `</form>` 안에 둬요.
7. 칸을 채우고 빌릴 것을 둘 고른 뒤 신청하기를 눌러 주소창을 읽어요. 팀 이름을 비우고도 한 번 눌러 봐요.

**꼭 지킬 것**
- `name`은 `team`, `owner`, `email`, `kind`, `size`, `rent`, `people`, `day`, `msg`예요. 예시 답안의 주소와 견줄 수 있게 이 이름을 써요.
- radio끼리, checkbox끼리 `name`이 같고 `value`가 달라야 해요. 빌릴 것의 `value`는 `table`, `chair`, `tent`예요.

**완료 기준**
- 신청하기를 누르면 `index.html`이 열리고, 주소 `?` 뒤에 `team=`부터 `msg=`까지 아홉 가지 짝이 실려요.
- 탁자와 의자를 고르면 주소에 `rent=table&rent=chair`처럼 `rent=`가 두 번 나와요.
- 팀 이름을 비우고 누르면 페이지가 넘어가지 않고 Chrome 말풍선이 떠요.

<details><summary>힌트</summary>

주소에 어떤 칸이 안 보이면 그 칸에 `name`이 없는 거예요. checkbox를 골랐는데 `rent=on`이 실리면 `value`가 빠졌어요. 신청하기를 눌러도 주소가 그대로면 `button`이 `</form>` 밖에 있는지 봐요.

</details>

다시 볼 강의: [입력 폼](../../58-html-forms)

### 5. 칸 태그로 나누고 검사기로 확인해요

**목표**: 두 페이지가 칸 태그로 나뉘고 HTML 검사기에서 Error가 0개예요.

**할 일**
1. 두 페이지 모두 메뉴 `ul`을 `nav`로 감싸고, `nav`와 제목과 인사말을 `header`로 감싸요.
2. 본문을 `main` 하나로 감싸요.
3. `h2`가 붙은 묶음(행사 소개, 판매자 소개, 시간표, 참가 방법, 신청서)을 `section`으로 감싸요. `id`는 `section`으로 옮겨도 돼요.
4. 판매자 한 팀은 떼어 내도 말이 되니 `article`로 감싸요.
5. 오시는 길(`apply.html`은 챙겨 오면 좋은 것)은 `aside`, 저작권 줄은 `footer`로 감싸요. 지금은 `aside`를 `main` 안 맨 끝에 둬요.
6. [validator.w3.org/nu](https://validator.w3.org/nu/)에서 Check by를 text input으로 고르고, 두 페이지를 하나씩 붙여 넣어 검사해요.

**완료 기준**
- 두 페이지 모두 검사 결과에 Error가 없고, `Document checking completed. No errors or warnings to show.`가 보여요. Info 줄은 있어도 돼요.
- 화면은 4단계와 똑같아요. 칸 태그는 모양을 바꾸지 않아요.

![header, nav, main, section, article, aside, footer가 페이지의 어디를 맡는지 보여 주는 지도](./img/flea-market-semantic-map.png)

<details><summary>힌트</summary>

Prettier가 붙인 `/>` 때문에 나오는 `Info: Trailing slash on void elements ...`는 그대로 둬도 돼요. `Duplicate ID`가 나오면 같은 `id`를 두 번 쓴 거예요. 칸 태그는 화면을 바꾸지 않으니, 저장해도 화면이 그대로인 게 맞아요.

</details>

다시 볼 강의: [시맨틱 태그로 페이지 구성하기](../../59-html-semantic)

### 6. style.css로 글자와 색, 상자를 꾸며요

**목표**: `style.css` 하나로 두 페이지의 글자, 색, 머리와 바닥 띠, 판매자 카드, 시간표 테두리가 꾸며져요.

**할 일**
1. `style.css`를 만들고 두 페이지의 `head`에 `<link rel="stylesheet" href="style.css" />`를 넣어요.
2. 맨 위에 `* { box-sizing: border-box; }`를 둬요.
3. `body`에 글꼴, 글자 색, 줄 간격, 바탕색을 주고, `max-width`와 `margin: 0 auto`로 가운데에 놓아요.
4. `h1`에 행사 색과 큰 글자를 줘요. 인사말 `p`에는 `class="hello"`를 붙여 굵게 해요.
5. 머리(`header`)에 바탕색 띠를 주고, 바닥(`footer`)은 어두운 바탕에 흰 글자, 가운데 맞춤으로 해요. 둘 다 `padding`과 둥근 모서리를 줘요.
6. 판매자 `article`에 테두리, 둥근 모서리, 안쪽 여백을 줘서 카드로 만들어요.
7. 시간표의 `th`와 `td`에 테두리와 `padding`을 줘요.
8. B1 카드에 `class="new"`를 붙이고 `.new`의 바탕색을 다른 카드와 다르게 해요.

**꼭 지킬 것**
- CSS는 `style.css` 한 파일에만 적어요. `style` 속성이나 `<style>` 태그는 쓰지 않아요.
- 색과 글꼴은 마음대로 골라도 돼요. 예시 답안은 행사 색 `#c2410c`, 머리 띠 `#fdeee4`, 바닥 띠 `#4a3b30`, 바탕 `#fbf8f3`, `max-width: 1080px`이에요.

**완료 기준**
- 두 페이지 모두 머리 띠에 바탕색이 있고, 바닥 띠는 어두운 바탕에 흰 글자가 가운데 있어요.
- 판매자 8팀이 테두리와 둥근 모서리가 있는 카드로 보이고, B1 카드만 바탕색이 달라요.
- 시간표의 모든 칸에 테두리가 있어요.
- 창을 넓히면 내용이 `max-width`에서 멈추고 가운데에 놓여요.

<details><summary>힌트</summary>

아무것도 안 바뀌면 `href`의 파일 이름과 F12 Console의 404부터 봐요. 규칙 하나만 안 먹으면 앞 줄 끝의 `;`가 빠졌는지 봐요. F12 Elements에서 `article`을 고르면 박스 그림에 padding, border, margin 숫자가 나와요.

</details>

다시 볼 강의: [CSS 기초: 글꼴과 색상](../../60-css-basics), [박스 모델: 여백과 테두리](../../61-css-box-model)

### 7. flex와 grid로 놓고, 휴대폰 폭에 맞추고, 정리해요

**목표**: 폭 390, 700, 1280에서 배치가 완성 화면처럼 바뀌고, `style.css`가 여섯 칸 순서로 정리돼요.

**할 일**
1. 가로로 놓기: 메뉴 `nav ul`에 `display: flex`, `gap`, `flex-wrap: wrap`을 주고 글머리 점과 기본 여백을 지워요. 저장하고 화면을 봐요.
2. 가로로 놓기: 행사 소개의 그림과 글을 `div class="intro"`로 묶어 flex로 옆에 놓아요.
3. 칸 나누기: 판매자 `article` 여덟 개를 `div class="cards"`로 묶어 grid 칸에 넣어요.
4. 칸 나누기: 두 페이지 모두 `aside`를 `</main>` 다음으로 꺼내고, `body`에 `grid-template-areas`로 머리, 본문, 옆 칸, 바닥을 나눠요. 저장하고 화면을 봐요.
5. 휴대폰 먼저: `head`에 viewport 줄(`<meta name="viewport" content="width=device-width, initial-scale=1.0" />`)을 다시 넣고, 그림에 `max-width: 100%`와 `height: auto`를 줘요. 글자 크기는 `rem`으로 바꾸고, 신청서의 `textarea`에는 `width: 100%`를 줘요.
6. 휴대폰 먼저: 기본 규칙은 모두 한 칸(카드 1칸, 그림 위 글 아래)으로 써요.
7. 휴대폰 먼저: 맨 아래에 `@media (width >= 600px)`(그림 옆 글, 카드 2칸)과 `@media (width >= 900px)`(카드 3칸, B1 카드 `grid-column: span 2`, 오른쪽 260px 옆 칸)을 더해요. 저장하고 화면을 봐요.
8. 마무리: [CSS 정리와 마무리](../../65-css-finish)의 여섯 칸(1 변수, 2 기본, 3 머리와 메뉴, 4 본문, 5 옆 칸과 바닥, 6 화면 폭) 순서로 규칙을 옮기고 칸마다 주석을 달아요.
9. 마무리: 여러 번 쓰는 색과 간격은 `:root`의 변수로 바꾸고, 900px `@media` 안에서는 `--gap` 값만 키워요.
10. 마무리: 메뉴와 카드에 `:hover`와 `transition`을 주고, 시간표에는 `border-collapse: collapse`를 줘요.
11. F5로 연 Chrome에서 F12 기기 툴바(`Ctrl+Shift+M`, Mac `Cmd+Shift+M`)를 켜고 폭을 390, 700, 1280으로 바꿔 가며 봐요.

**꼭 지킬 것**
- 화면 폭 기준은 600px과 900px 두 개예요. `@media` 두 개는 `style.css` 맨 아래(6번 칸)에 둬요.
- B1 카드의 `grid-column: span 2`는 900px `@media` 안에만 둬요.

**완료 기준**
- 폭 390: 모두 한 줄로 쌓이고, 그림 아래에 글, 판매자 카드는 한 줄에 1장이에요. `index.html`도 `apply.html`도 옆으로 밀리지 않아요.
- 폭 700: 그림 옆에 글이 오고, 판매자 카드는 한 줄에 2장, 오시는 길은 본문 아래에 있어요.
- 폭 1280: 판매자 카드가 한 줄에 3장이고 B1 카드가 두 칸을 차지해 세 줄이 꽉 차요. 오시는 길은 오른쪽 260px 칸에 있어요.
- 메뉴와 카드에 마우스를 올리면 색이 바뀌어요. `style.css`의 주석이 1번부터 6번 칸 순서예요.

<details><summary>힌트</summary>

휴대폰 폭에서 카드가 두 칸으로 찌그러지면 B1 카드의 `grid-column: span 2`가 900px `@media` 밖에 있는 거예요. 넓은 창인데 `@media`가 안 먹으면 `@media`가 기본 규칙보다 위에 있거나 `900px`의 `px`가 빠졌는지 봐요. 옆 칸이 오른쪽으로 안 가면 `aside`가 아직 `main` 안에 있어요.

`apply.html`만 휴대폰 폭에서 옆으로 밀리면 `textarea`를 봐요. `cols="40"`은 글자 40개 폭이라 글자를 `1rem`으로 키우면 휴대폰보다 넓어져요. grid의 `1fr` 칸은 안에 든 것보다 좁아지지 않으니 페이지 전체가 같이 늘어나요. `textarea { width: 100%; }`를 주면 칸 폭에 맞춰 줄어요.

</details>

다시 볼 강의: [flex로 가로 배치하기](../../62-css-flex), [grid로 칸 나누기](../../63-css-grid), [반응형 화면 만들기](../../64-css-responsive), [CSS 정리와 마무리](../../65-css-finish)

## 마무리 체크리스트

- [ ] 두 페이지의 메뉴로 서로 오가고, `apply.html`에서 시간표를 누르면 `index.html#schedule` 자리로 가요
- [ ] 시간표 6줄이 모두 3칸이고, `colspan="2"` 두 곳과 `rowspan="2"` 두 곳으로 칸을 합쳤어요
- [ ] 신청서를 보내면 주소에 `team=`부터 `msg=`까지 짝이 실리고, 빌릴 것을 둘 고르면 `rent=`가 두 번 나와요
- [ ] 검사기에서 두 페이지 모두 Error가 0개예요
- [ ] 폭 390, 700, 1280에서 판매자 카드가 한 줄에 1장, 2장, 3장이고, 1280에서만 오시는 길이 오른쪽에 있어요
- [ ] `style.css`가 여섯 칸 순서이고 `@media` 두 개가 맨 아래에 있어요

## 더 해 보기

- `thanks.html` 받는 페이지를 따로 만들고 신청서의 `action`을 바꿔 보세요. ([입력 폼](../../58-html-forms))
- 판매자 카드 칸을 `repeat(auto-fit, minmax(200px, 1fr))`로 바꿔 `@media` 없이 칸 수가 바뀌게 해 보세요. ([반응형 화면 만들기](../../64-css-responsive))
- `:root`의 `--main`과 `--band` 두 줄만 바꿔 계절마다 다른 색을 입혀 보세요. ([CSS 정리와 마무리](../../65-css-finish))

## 예시 답안

다 해 본 뒤에 비교해 보세요. 글과 색이 달라도 칸과 배치가 같으면 괜찮아요. 파일 전체는 [solution](./solution) 폴더에 있어요. 파일을 하나씩 받았으면 `market.png`와 `map.png`는 `images` 폴더에 넣고 열어요.

`index.html`의 칸 뼈대예요. 판매자 카드와 글은 줄였어요.

```html
<body>
  <header>
    <nav>
      <ul>
        <li><a href="index.html">행사 소개</a></li>
        <li><a href="index.html#sellers">판매자</a></li>
        <li><a href="index.html#schedule">시간표</a></li>
        <li><a href="index.html#contact">오시는 길</a></li>
        <li><a href="apply.html">참가 신청</a></li>
      </ul>
    </nav>
    <h1>골목 플리마켓</h1>
    <p class="hello">...</p>
  </header>
  <main>
    <section>
      <h2>행사 소개</h2>
      <div class="intro">
        <figure>...</figure>
        <div>...</div>
      </div>
    </section>
    <section id="sellers">
      <h2>판매자 소개</h2>
      <div class="cards">
        <article>
          <h3>A1 할머니 손뜨개</h3>
          <p>겨우내 뜬 뜨개 물건을 가져와요.</p>
          <ul>
            <li>털모자</li>
            <li>수세미</li>
            <li>컵 받침</li>
          </ul>
        </article>
        ...
        <article class="new">
          <h3>B1 동네 빵집</h3>
          ...
        </article>
        ...
      </div>
    </section>
    <section id="schedule">...</section>
  </main>
  <aside id="contact">...</aside>
  <footer>...</footer>
</body>
```

시간표예요. 줄마다 3칸이에요.

```html
<table>
  <caption>
    4월 10일 토요일 프로그램
  </caption>
  <thead>
    <tr>
      <th>시간</th>
      <th>큰 마당</th>
      <th>작은 마당</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th>11:00</th>
      <td colspan="2">장 열기</td>
    </tr>
    <tr>
      <th>12:00</th>
      <td rowspan="2">거리 공연</td>
      <td>그림책 읽어 주기</td>
    </tr>
    <tr>
      <th>13:00</th>
      <td>헌 옷 바꿔 입기</td>
    </tr>
    <tr>
      <th>14:00</th>
      <td>어린이 장터</td>
      <td rowspan="2">업사이클 만들기</td>
    </tr>
    <tr>
      <th>15:00</th>
      <td>깜짝 경매</td>
    </tr>
    <tr>
      <th>16:00</th>
      <td colspan="2">장 닫기, 같이 치우기</td>
    </tr>
  </tbody>
</table>
```

`apply.html`의 신청서 앞부분이에요. 나머지 칸(빌릴 것, 함께 오는 사람, 참가할 날, 하고 싶은 말)은 [solution/apply.html](./solution/apply.html)에 있어요.

```html
<form action="index.html">
  <p>
    <label for="team">팀 이름</label>
    <input type="text" id="team" name="team" required />
  </p>
  <p>
    <label for="owner">대표자 이름</label>
    <input type="text" id="owner" name="owner" required />
  </p>
  <p>
    <label for="email">이메일</label>
    <input
      type="email"
      id="email"
      name="email"
      placeholder="seller@example.com"
      required
    />
  </p>
  <p>
    <label for="kind">파는 물건</label>
    <select id="kind" name="kind">
      <option value="clothes">옷과 잡화</option>
      <option value="books">책</option>
      <option value="handmade">손으로 만든 물건</option>
      <option value="food">먹을거리</option>
      <option value="etc">그 밖의 것</option>
    </select>
  </p>
  <p>
    자리 크기
    <label>
      <input type="radio" name="size" value="one" checked />
      한 칸
    </label>
    <label>
      <input type="radio" name="size" value="two" />
      두 칸
    </label>
  </p>
  ...
  <p><button>신청하기</button></p>
</form>
```

`style.css`에서 배치를 맡는 규칙이에요. 기본 규칙은 휴대폰 한 칸이고, 넓은 창 규칙은 맨 아래 6번 칸에 있어요.

```css
/* 2. 기본: 모든 태그와 body */
body {
  margin: 0 auto;
  max-width: 1080px;
  /* 글꼴과 색 줄은 줄였어요 */
  display: grid;
  grid-template-columns: 1fr;
  grid-template-areas:
    "header"
    "main"
    "aside"
    "footer";
  gap: var(--gap);
}

/* 4. 본문 */
.intro {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  gap: var(--gap);
}
.cards {
  display: grid;
  grid-template-columns: 1fr;
  gap: 16px;
}

/* 6. 화면 폭: 항상 맨 아래 */
@media (width >= 600px) {
  .intro {
    flex-direction: row;
    align-items: center;
  }
  .cards {
    grid-template-columns: repeat(2, 1fr);
  }
}
@media (width >= 900px) {
  :root {
    --gap: 32px;
  }
  body {
    grid-template-columns: 1fr 260px;
    grid-template-areas:
      "header header"
      "main aside"
      "footer footer";
  }
  .cards {
    grid-template-columns: repeat(3, 1fr);
  }
  .new {
    grid-column: span 2;
  }
  aside {
    margin: 0 24px 0 0;
  }
}
```

검사기 결과예요. 웹 검사기와 같은 프로그램(vnu)을 터미널에서 `solution/index.html`에 돌렸어요. 터미널에서는 끝 문장이 웹 화면과 조금 달라요. Info는 모두 Prettier가 붙인 `/>` 이야기라서 그대로 둬요.

```text
Info: Trailing slash on void elements has no effect and interacts badly with unquoted attribute values.
From line 4, column 5; to line 4, column 28
Info: Trailing slash on void elements has no effect and interacts badly with unquoted attribute values.
From line 5, column 5; to line 5, column 76
Info: Trailing slash on void elements has no effect and interacts badly with unquoted attribute values.
From line 7, column 5; to line 7, column 46
Info: Trailing slash on void elements has no effect and interacts badly with unquoted attribute values.
From line 30, column 13; to line 34, column 14
Info: Trailing slash on void elements has no effect and interacts badly with unquoted attribute values.
From line 44, column 36; to line 44, column 41
Info: Trailing slash on void elements has no effect and interacts badly with unquoted attribute values.
From line 174, column 7; to line 178, column 8
Document checking completed. No errors found.
```

`apply.html`은 Info 13개에 Error는 없었고, `style.css`도 CSS 검사에서 `Document checking completed. No errors found.`가 나왔어요.

신청서를 보낸 주소예요. 폴더를 `python3 -m http.server 3000`으로 띄우고, 팀 이름 주말 공방, 대표자 이서연, 이메일 seoyeon@example.com, 손으로 만든 물건, 한 칸, 탁자와 의자, 2명, 2027년 4월 10일, "처음 참가해요"를 넣었어요. 브라우저 대신 작은 파이썬 스크립트가 폼의 `name`과 값을 브라우저와 같은 규칙으로 이어 붙여 요청했고, 서버 기록에 이렇게 남았어요.

```text
127.0.0.1 - - [21/Dec/2026 05:30:26] "GET /index.html?team=%EC%A3%BC%EB%A7%90+%EA%B3%B5%EB%B0%A9&owner=%EC%9D%B4%EC%84%9C%EC%97%B0&email=seoyeon%40example.com&kind=handmade&size=one&rent=table&rent=chair&people=2&day=2027-04-10&msg=%EC%B2%98%EC%9D%8C+%EC%B0%B8%EA%B0%80%ED%95%B4%EC%9A%94 HTTP/1.1" 200 -
```

한글은 `%`로, 띄어쓰기는 `+`로, `@`는 `%40`으로 바뀌어 실려요. Chrome 주소창은 이 주소를 한글로 풀어서 보여 줘요. `rent`는 고른 두 개가 따로 한 짝씩 실렸어요.

---

<!-- curriculum:nav -->

[미니 프로젝트 목록](../README.md) · [커리큘럼](../../README.md)

<!-- /curriculum:nav -->
