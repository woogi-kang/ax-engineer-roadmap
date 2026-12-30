"""Generates every slide of the deck "사진 한 장 받기" (FastAPI 21강) and slides/deck.json.

Story: the admin wants photos on the product. Part 1: JSON has no place for a photo, a form has. Part 2: the file's name and kind are the
sender's words, so we open it and name it ourselves. Part 3: too big is stopped early, in bytes and in pixels. Part 4: a small upright copy
without the place it was taken. Part 5: the file in a folder, its name in a table, and what is left over when one of the two fails.
Part 6: refusals, tests, nginx. Then trouble, recap, cheatsheet.

Every terminal line, number and picture is real: tools/demo.py ran it and saved tools/out/res.json.
Usage: python3 tools/gen.py slides
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from apideck import *

use(__file__)
d = Deck(sys.argv[1], "사진 한 장 받기", subject="FastAPI", n=21, created="2026-12-30T07:00:00Z")
PK = V["packages"]
# said once, on the first slide with output
REALN = f" 출력은 {V['uv'].split(' (')[0]}, {V['python']}, FastAPI {PK['fastapi']}, Pillow {PK['pillow']}, PostgreSQL {V['server'].split()[0]}로 Linux에서 실행한 결과예요. 경로는 /Users/haneul로 바꿔 적었어요."
TIMEN = " 시간은 세 번 재서 가운데 값을 적었어요. 컴퓨터마다 달라요."
END = CODE["s215/photos.py"]
N1, N2, N3 = "폼으로 사진 받기", "파일 이름과 종류 확인하기", "파일 크기와 화소 수 제한하기"
N4, N5, N6 = "방향을 바로잡고 줄여서 저장하기", "파일은 폴더에, 이름은 테이블에", "배포 전에 확인하기"
P1, P2, P3, P4, P5, P6 = (f"{k + 1}. {n}" for k, n in enumerate((N1, N2, N3, N4, N5, N6)))
AUTHS = ' -H "Authorization: Bearer $BOSS"'


def cut(cmd):
    """The command without its token header (the notes say so)."""
    return cmd.replace(AUTHS, " …").replace(AUTHS.replace("$BOSS", "$CUSTOMER"), " …")


def trow(scene, i=0, kind="out"):
    return [("cmd", cut(SC[scene][i]["cmd"]))] + [(kind, l) for l in out(scene, i).split("\n")]


TOKN = " 명령 끝의 점 세 개는 관리자 토큰을 넣는 -H 옵션을 줄인 표시예요. 전체 명령은 강의의 실습에 있어요."
photo_b, text_b = (int(x.replace(",", "")) for x in re.findall(r"([\d,]+)바이트", out("base64")))
small_b = int(out("sizes").split("\n")[1].split()[0])
MEM = FACTS["memory"]

# ---------------------------------------------------------------- cover
art = [f'<div{rise(2)} style="position:absolute;left:1010px;top:330px;transform:rotate(-4deg)">' + pic("lying", 0, 0, 420, None).replace("position:absolute;left:0px;top:0px;", "") + "</div>",
       arrow(1450, 500, 1530, 500, "#7FA3E8", 3, 7, 24), pic("upright", 1550, 330, 270, 3, frame="#F6F5F1")]
d.cover(["사진", "한 장 받기"], ["휴대폰으로 찍은 상품 사진을", "안전하게 받아 작게 저장해요"], art,
        "쇼핑몰 상품에 사진을 등록하는 기능을 만들어요. 파일 하나를 받아 저장하는 코드는 다섯 줄이지만, 그 코드로는 300MB짜리 파일이나 이름을 바꾼 파일을 막지 못해요. 왼쪽은 휴대폰이 저장한 원본이라 옆으로 누워 있고, 오른쪽은 서버가 방향을 바로잡고 줄인 사진이에요. 연습용 사진은 make_photos.py를 실행하면 만들어져요. 20강까지 만든 ~/shop-api에서 이어서 해요.")

# ================================================================ part 1
o = d.page("json", P1, "사진을 JSON에 넣으면 TypeError가 나요")
c1 = C(96, 196, 980, CODE["v/json"], "look.py", 27)
o.append(c1.html())
o.append(c1.box(1, c1.find("json.dumps"), "json.dumps", RED))
o.append(note_box(1130, 210, 694, "상품의 이름과 가격은 " + b("JSON", OR) + "으로 보냈어요. 사진도 같은 방법으로 보내 봐요.", OR, None, 34))
t1 = T(96, c1.top + c1.h + 30, 1728, [("cmd", "uv run look.py"), ("out", out("json").split("\n")[0]), ("dim", "Traceback (most recent call last): … (줄였어요)"), ("err", [l for l in out("json").split("\n") if l.startswith("TypeError")][0])], 30, "다른 터미널", fade(1))
o.append(t1.html())
o.append(t1.under(2, 1, r"b'\xff\xd8\xff\xe0", OR))
o.append(note_box(1130, 390, 694, "사진 파일의 내용은 " + b("바이트", OR) + "예요. JSON에는 문자열, 숫자, 참거짓, null, 배열, 객체만 들어가요.", OR, 2, 34))
o.append(caption(t1.top + t1.h + 50, "바이트를 그대로 보내려면 JSON이 아닌 형식을 써야 해요", 3, size=40))
d.save("json", o, "상품을 추가할 때는 이름과 가격을 JSON으로 보냈어요. 사진도 JSON으로 보내려고 파일을 바이트로 읽어서 json.dumps에 넘기면, bytes는 JSON으로 바꿀 수 없다는 TypeError가 나요. 출력의 첫 줄에서 역슬래시 x로 시작하는 값이 바이트예요. JPEG 파일은 항상 ff d8 ff로 시작해요. JSON은 텍스트 형식이라 바이트를 표현하는 방법이 없어요." + REALN, part=("p1", N1))

o = d.page("base64", P1, "base64로 바꾸면 크기가 3분의 1 늘어요")
t1 = T(96, 200, 1728, [("cmd", "uv run look.py")] + [("out", l) for l in out("base64").split("\n")], 32, "사진을 base64 문자열로 바꾸기")
o.append(t1.html())
yy = t1.top + t1.h + 60
W = 1300
o.append(bar(330, yy, W * photo_b / text_b, 100, SRV, 1, label_="원본 사진", value=f"{photo_b / 1e6:.1f}MB", fs=32))
o.append(bar(330, yy + 140, W, 100, RED, 1, label_="base64", value=f"{text_b / 1e6:.1f}MB", fs=32))
o.append(note_box(96, yy + 310, 1728, "서버는 " + b("JSON 전체를 메모리에 올려", RED) + " 읽은 다음 다시 바이트로 바꿔야 해요. 아주 작은 파일에만 써요.", RED, 2, 36))
d.save("base64", o, f"base64는 바이트를 문자 64가지로 바꿔 적는 방식이에요. 바이트 세 개가 문자 네 개로 바뀌어서 크기가 3분의 1 늘어요. {photo_b / 1e6:.1f}MB 사진이 {text_b / 1e6:.1f}MB가 됐어요. JSON은 끝까지 받아야 읽을 수 있기 때문에, 여러 명이 큰 파일을 보내면 서버 메모리도 많이 써요. LLM API에 이미지를 보낼 때는 base64를 쓰는 경우가 많아요. 우리 서버에서는 다음 쪽의 multipart/form-data 형식으로 받아요.")

o = d.page("form", P1, "파일을 보낼 때는 multipart/form-data를 써요")
fr = out("form").split("\n")
bd = re.search(r"boundary=(\w+)", fr[0])[1]
short_ = lambda l: l.replace(bd, bd[:8] + "…")
t1 = T(96, 200, 1130, [("out", short_(l)) for l in fr], 25, "note.txt를 보내는 요청의 헤더와 본문", lh=1.6)
o.append(t1.html())
o += [t1.box(1, 0, "multipart/form-data", CLI), t1.under(2, t1.find("Content-Disposition"), 'filename="note.txt"', OR), t1.under(2, t1.find("Content-Type: text/plain"), "text/plain", OR), t1.box(3, t1.find("hello shop"), "hello shop", SRV)]
o.append(note_box(1280, 210, 544, "본문을 " + b("여러 필드", CLI) + "로 나눠요. boundary가 필드 사이의 구분선이에요.", CLI, 1, 32))
o.append(note_box(1280, 420, 544, "필드마다 " + b("파일 이름과 종류", OR) + "가 있어요. 클라이언트가 적은 값이에요.", OR, 2, 32))
o.append(note_box(1280, 590, 544, b("파일 내용", SRV) + "은 바꾸지 않고 넣어서 크기가 늘지 않아요.", SRV, 3, 32))
o.append(caption(850, "브라우저에서 파일을 골라 폼을 제출할 때도 같은 형식으로 보내요", 4, size=38))
d.save("form", o, "파일을 보내는 요청은 본문을 multipart/form-data 형식으로 만들어요. boundary는 필드를 나누는 구분선이라, 파일 내용과 겹치지 않게 긴 문자열로 정해요. 화면에는 앞부분만 적었어요. 필드마다 이름, 파일 이름, 종류를 적고, 빈 줄 다음에 파일의 바이트를 그대로 넣어요. 13강에서 로그인할 때 보낸 폼에는 문자열만 있었어요. filename과 Content-Type은 요청을 보내는 쪽에서 정해요. 이 값을 그대로 쓰면 생기는 문제를 2파트에서 확인해요.")

o = d.page("first", P1, "UploadFile로 파일을 받는 다섯 줄")
c1 = C(96, 190, 1230, part_of(CODE["v/first"], '@router.post'), "photos.py", 26, lh=2.3)
o.append(c1.html())
sp, last_ = lspots(c1, [("def upload_photo", 1, CLI), ("with open", 2, OR), ("return {", 1, SRV)])
o += sp
o.append(note_box(1380, 210, 444, m("file: UploadFile", CLI) + "<br>폼에서 이름이 file인 필드를 받아요", CLI, 1, 30))
o.append(note_box(1380, 370, 444, m("file.file", OR) + "에서 내용을 조금씩 읽어 새 파일에 복사해요", OR, 2, 30))
o.append(note_box(1380, 530, 444, "파일 이름, 종류, 크기로 응답해요", SRV, 3, 30))
t1 = T(96, max(c1.top + c1.h, 590) + 36, 1728, trow("first", 0) + trow("first", 1)[1:], 25, "관리자 토큰으로 사진 올리기", fade(last_))
o.append(t1.html())
o.append(t1.box(last_ + 1, None, '"size":' + str(photo_b), SRV))
o.append(why("bytes로 받으면 파일 전체가 메모리에 올라가요. UploadFile은 1MB가 넘는 내용을 디스크에 저장해요.", last_ + 2))
d.save("first", o, "photos.py를 새로 만들어요. 매개변수의 타입을 UploadFile로 적으면 FastAPI가 폼에서 같은 이름의 필드를 찾아 넣어요. file.filename은 파일 이름, file.content_type은 종류, file.size는 크기이고, file.file은 읽을 수 있게 열린 파일이에요. shutil.copyfileobj는 내용을 조금씩 읽어 다른 파일로 복사해요. 관리자만 올릴 수 있도록 13강의 get_admin을 의존성으로 넣고, main.py에는 import photos와 include_router 한 줄을 추가해요. curl에서 -F는 폼으로 보내는 옵션이고, @ 뒤에는 파일 경로를 적어요. /docs에서도 파일을 골라 올릴 수 있어요. 사진은 잘 저장됐지만, 파일 이름과 종류와 크기를 확인하지 않으니 아직 배포하면 안 되는 코드예요." + TOKN)

# ================================================================ part 2
o = d.page("evil", P2, "파일 이름에 ../를 넣으면 폴더 밖에 저장돼요")
t1 = T(96, 196, 1728, trow("evil", 0) + [("cmd", "cat hello.txt"), ("err", out("evil", 2))], 25, "파일 이름을 ../hello.txt로 보내기")
o.append(t1.html())
o += [t1.box(1, 0, "filename=../hello.txt", RED), t1.box(2, t1.find(out("evil", 2)), out("evil", 2), RED)]
yy = t1.top + t1.h + 50
for k, (n, c_, x_) in enumerate((("shop-api/", INK, 0), ("main.py", SUB, 1), ("hello.txt", RED, 1), ("files/", INK, 1), ("pen.jpg", SRV, 2))):
    o.append(say(130 + x_ * 60, yy + k * 62, n, c_, 34, order=2 if n == "hello.txt" else None, mono=True))
o.append(say(480, yy + 124, "← files 폴더 밖에 저장됐어요", RED, 32, order=2))
o.append(note_box(1130, yy + 6, 694, "이름을 " + b("../main.py", RED) + "로 보냈다면 서버 코드를 덮어썼을 거예요.", RED, 3, 34))
o.append(note_box(1130, yy + 170, 694, m("file.filename") + "은 " + b("클라이언트가 정한 문자열", OR) + "이에요. 저장할 경로에 쓰지 마세요.", OR, 4, 34))
d.save("evil", o, "앞에서 만든 코드는 요청에 적힌 파일 이름을 경로에 그대로 붙였어요. ../는 한 단계 위 폴더를 뜻해서, 파일이 files 폴더를 벗어나 shop-api 바로 아래에 저장됐어요. 이름을 ../main.py나 ../.env로 보내면 우리 파일을 덮어쓰게 돼요. 이런 공격을 경로 조작(path traversal)이라고 해요. 따라 할 때는 이름을 꼭 ../hello.txt로만 적으세요. 다른 이름을 적으면 내 코드가 정말 사라질 수 있어요. 확인한 뒤에는 hello.txt를 지워요. 이름에서 위험한 글자만 골라 지우면 빠뜨리는 글자가 생기기 쉬워서, 이 파트 끝에서는 이름을 아예 새로 만들어요.", part=("p2", N2))

o = d.page("note", P2, "텍스트 파일도 image/png로 표시돼요")
t1 = T(96, 200, 1728, trow("note"), 30, "note.png의 내용은 텍스트예요")
o.append(t1.html())
o.append(t1.box(1, 1, '"type":"image/png"', RED))
yy = t1.top + t1.h + 60
o.append(table(96, yy, 1728, [("확인할 값", 460), ("값이 나온 곳", 560), ("믿을 수 있나", 708)],
               [["파일 이름 note.png", "파일을 보내는 사람", "아니요. 마음대로 바꿀 수 있어요"], ["종류 image/png", "브라우저나 curl", "아니요. 확장자만 보고 정한 값이에요"], ["파일의 바이트", "실제 내용", "예. 열어서 확인해요"]], 34, 110, attrs=STAGGER(2, 100), colors={(0, 2): RED, (1, 2): RED, (2, 2): SRV}))
o.append(caption(yy + 500, "확장자나 content_type만 확인하면 사진이 아닌 파일도 저장돼요", 3, size=38))
d.save("note", o, "note.png는 텍스트를 저장하고 확장자만 png로 바꾼 파일이에요. 서버가 받은 종류는 image/png로 나왔어요. curl이 확장자를 보고 이 값을 정했기 때문이에요. 브라우저도 보통 확장자를 보고 정하고, 요청을 보내는 사람이 직접 적을 수도 있어요. content_type이 image로 시작하는지 확인하는 코드로는 이 파일을 거르지 못해서, 파일 내용을 직접 열어 봐야 해요.")

o = d.page("bytes", P2, "파일 형식마다 다른 첫 바이트")
t1 = T(96, 200, 1728, [("cmd", "uv run look.py")] + [("out", l) for l in out("bytes").split("\n")], 32, "파일마다 앞의 12바이트 출력하기", lh=1.7)
o.append(t1.html())
o += [t1.box(1, 1, r"\xff\xd8\xff", SRV), t1.box(1, 2, r"\x89PNG", SRV), t1.box(2, 3, out("bytes").split("\n")[2].split("b'")[1][:12], RED)]
yy = t1.top + t1.h + 60
for k, (n, s_, c_) in enumerate((("JPEG", "ff d8 ff로 시작해요", SRV), ("PNG", "89 다음에 PNG가 나와요", SRV), ("note.png", "텍스트를 저장한 바이트예요", RED))):
    o.append(card(96 + k * 586, yy, 556, 190, c_, n, s_, 1 if k < 2 else 2, 40, 32))
o.append(caption(yy + 260, "첫 바이트만 흉내 낸 파일도 있어서, " + m("Pillow", RC) + "로 끝까지 열어 확인해요", 3, size=40))
d.save("bytes", o, "사진 파일의 앞부분에는 형식을 나타내는 바이트가 있어요. JPEG는 ff d8 ff로 시작하고, PNG는 89 다음에 PNG라는 문자가 와요. 확장자가 없는 파일도 프로그램이 형식을 알아낼 수 있는 이유예요. note.png의 첫 바이트는 한글을 UTF-8로 저장한 값이에요. 앞의 몇 바이트만 맞춘 가짜 파일도 만들 수 있으니, 내용을 끝까지 풀어 봐야 해요. 이 일은 파이썬의 이미지 라이브러리인 Pillow에 맡기고, uv add pillow로 추가해요.")

o = d.page("open", P2, "Pillow로 열리지 않는 파일은 400으로 거절해요")
c1 = C(96, 190, 1240, part_of(END, "def make_small(file):"), "photos.py", 26, lh=1.6)
o.append(c1.html())
sp, last_ = lspots(c1, [("photo = Image.open", 1, SRV), ("photo = ImageOps", 1, OR), ("except (OSError", 2, RED)])
o += sp
o.append(note_box(1390, 210, 434, m("formats=KINDS", SRV) + "<br>JPEG, PNG, WebP만 열어요", SRV, 1, 30))
o.append(note_box(1390, 380, 434, "사진을 " + b("끝까지", OR) + " 읽어요. 잘린 파일은 여기서 오류가 나요", OR, 2, 30))
o.append(note_box(1390, 550, 434, "깨진 파일마다 다르게 나는 오류 세 가지를 함께 처리해요", RED, 3, 30))
t1 = T(96, c1.top + c1.h + 24, 1728, trow("refused", 0, "err") + trow("refused", 2, "err"), 25, "텍스트 파일과 절반만 있는 사진 올리기", fade(last_))
o.append(t1.html())
o.append(why("받을 형식을 정해 두면 쓰지 않는 수십 가지 형식의 버그에 영향을 받지 않아요.", last_ + 1))
d.save("open", o, "make_small은 파일을 받아 작은 사진을 반환하는 함수예요. 여기서는 파일을 확인하는 줄만 봐요. Image.open은 파일의 앞부분만 읽어 형식과 크기를 알아내요. Pillow가 여는 형식은 수십 가지라서, formats로 JPEG, PNG, WebP만 열게 했어요. 사진 내용은 다음 줄의 exif_transpose에서 처음으로 끝까지 읽어요. 그래서 중간에 잘린 사진은 이 줄에서 OSError가 나요. 깨진 파일 6,000개를 만들어 넣었을 때 나온 오류는 OSError, SyntaxError, ValueError와 사진이 너무 크다는 오류, 모두 네 가지였어요. 화소 수를 확인하는 줄은 3파트에서, 나머지 줄은 4파트에서 설명해요.")

o = d.page("name", P2, "저장할 이름은 서버에서 새로 만들어요")
c1 = C(96, 200, 1728, 'name = f"{uuid.uuid4().hex}.webp"', "photos.py", 38)
o.append(c1.html())
o.append(c1.box(1, 0, "uuid.uuid4().hex", SRV))
fname = out("good", 1).split()[0]
yy = c1.top + c1.h + 70
for k, n in enumerate(("pen.jpg", "../hello.txt", "내 사진 (1).JPG", "pen.jpg")):
    y = yy + k * 96
    o.append(nbox(96, y, 440, 76, n, RED if k == 1 else CLI, None, None, fs=28))
    o.append(arrow(556, y + 38, 760, y + 38, SUB, 2, 4, 16))
    nm = fname if k == 0 else ["", "9c1f…", "e07b…", "41aa…"][k]
    o.append(nbox(780, y, 640, 76, nm if k == 0 else nm[:4] + "…", SRV, None, 2, fs=23 if k == 0 else 28))
o.append(note_box(1470, yy + 4, 354, "요청마다 " + b("새 이름", SRV) + "을 만들어서, 이름이 같은 사진 두 장도 서로 덮어쓰지 않아요.", SRV, 2, 30))
o.append(caption(yy + 440, "원래 이름을 화면에 표시해야 하면 테이블에 문자열로만 저장해요", 3, size=36))
d.save("name", o, "uuid4는 겹칠 걱정이 거의 없는 긴 값을 무작위로 만들어요. 10강에서 멱등 키를 만들 때도 썼어요. 뒤에 .hex를 붙이면 줄표가 빠지고 영문 소문자와 숫자만 남아서, 어느 운영 체제의 파일 이름이나 주소에도 쓸 수 있어요. 요청에 적힌 이름은 저장할 이름에 한 글자도 들어가지 않아요. 맨 위의 긴 이름은 실제로 저장된 값이고, 아래 세 개는 설명하려고 적은 예시예요. 추측하기 어려운 이름이라고 해서 권한 확인을 빼면 안 돼요. 정해진 사람만 봐야 하는 파일은 요청이 올 때마다 권한을 확인해야 해요.")

# ================================================================ part 3
o = d.page("big", P3, "로그인하지 않은 요청도 300MB를 끝까지 받아요")
SENT = [("cmd", "curl … -F file=@samples/big.bin localhost:8000/products/1/photos"), ("out", out("big_before"))]
t1 = T(96, 200, 1728, SENT, 30, "토큰 없이 300MB 보내기")
o.append(t1.html())
o += [t1.box(1, 1, "401", SRV), t1.box(2, 1, "300000211바이트", RED)]
yy = t1.top + t1.h + 70
ST = [("본문 받기", "300MB를 끝까지", RED), ("폼 읽기", "내용은 임시 파일로", RED), ("Depends", "토큰 확인", SRV), ("401", "여기서 거절", SRV)]
for k, (a_, b_, c_) in enumerate(ST):
    x = 96 + k * 446
    o.append(nbox(x, yy, 390, 140, a_, c_, b_, 3, fs=34, mono=False))
    if k < 3:
        o.append(arrow(x + 396, yy + 70, x + 440, yy + 70, SUB, 3, 5, 16))
o.append(note_box(96, yy + 200, 1728, "로그인 확인은 " + b("본문을 모두 받은 뒤", RED) + "에 실행돼요. 거절할 요청에도 네트워크와 디스크를 써요.", RED, 4, 37))
o.append(caption(yy + 320, "열 명이 이 요청을 동시에 보내면 3GB를 받게 돼요", 5, size=38))
d.save("big", o, "big.bin은 300MB짜리 빈 파일이에요. 토큰 없이 보내면 401이 나오지만, curl이 출력한 보낸 양은 300MB예요. FastAPI는 폼을 읽은 다음 의존성을 실행하는데, 폼은 본문을 끝까지 받아야 읽을 수 있어요. 그래서 로그인을 확인하기 전에 300MB를 모두 받아요. 받는 동안에는 임시 파일로 디스크도 써요. 요청이 끝나면 지워지지만 여러 요청이 한꺼번에 오면 디스크가 가득 찰 수 있어요. 같은 컴퓨터 안에서 보내서 1초가 걸리지 않았고, 인터넷으로 보내면 더 오래 연결을 차지해요." + TIMEN, part=("p3", N3))

o = d.page("limit", P3, "max_body_size로 큰 요청을 413으로 거절하기")
c1 = C(96, 196, 1100, part_of(CODE["s215/main.py"], "app = FastAPI("), "main.py", 32, lh=1.7)
o.append(c1.html())
o.append(c1.box(1, c1.find("max_body_size"), "max_body_size=10 * 1024 * 1024", SRV))
o.append(note_box(1250, 214, 574, "모든 주소에서 " + b("10MB", SRV) + "가 넘는 요청을 거절해요. 휴대폰 사진은 보통 2~8MB예요.", SRV, 1, 34))
t1 = T(96, c1.top + c1.h + 36, 1728, [("cmd", SENT[0][1]), ("ok", out("big_after"))], 30, "서버를 다시 실행하고 같은 파일 보내기", fade(2))
o.append(t1.html())
o += [t1.box(3, 1, "413", SRV), t1.box(3, 1, "보낸 양 0바이트", SRV)]
yy = t1.top + t1.h + 60
o += [big(96, yy, 560, "300", "MB", "제한하기 전에 받은 양", RED, 3, 110), big(760, yy, 560, "0", "바이트", "제한한 뒤에 받은 양", SRV, 3, 110)]
o.append(note_box(1290, yy + 6, 534, "본문을 받기 전에 " + b("Content-Length", OR) + "를 보고 거절해요. 이 헤더가 없으면 10MB까지 받고 멈춰요.", OR, 4, 31))
o.append(why("nginx에서도 막을 수 있지만, 앱만 따로 실행할 때도 적용되도록 앱에도 설정해요.", 5))
d.save("limit", o, "FastAPI를 만들 때 max_body_size를 넣으면 본문이 그보다 큰 요청에 413으로 응답해요. 413은 본문이 너무 크다는 상태 코드예요. curl은 큰 파일을 보내기 전에 크기를 먼저 알리고 서버의 응답을 기다려요. 이번에는 서버가 바로 거절해서 보낸 양이 0바이트로 나왔어요. 기다리지 않고 바로 보내는 프로그램은 조금 보낸 뒤에 멈춰요. 크기를 알리지 않고 나눠 보내는 요청이면 서버가 받으면서 크기를 세다가 10MB를 넘는 순간 멈춰요. 10에 1024를 두 번 곱한 값이 10MB이고, 받을 파일에 맞춰 바꾸면 돼요. 주소마다 다르게 정하려면 router.post 안에도 같은 이름으로 넣어요." + TIMEN)

o = d.page("memory", P3, "bytes와 UploadFile의 메모리 사용량")
a0, a1 = MEM["in-memory"]; u0, u1 = MEM["on-disk"]
top_ = max(a1, u1)
for k, (n, code_, v_, base_, c_, s_) in enumerate((("bytes", "file: bytes = File()", a1, a0, RED, "300MB 파일 전체를 메모리에 올려요"), ("UploadFile", "file: UploadFile", u1, u0, SRV, "1MB가 넘는 내용은 디스크에 두고 조금씩 읽어요"))):
    y = 210 + k * 290
    o.append(say(96, y, code_, c_, 36, order=k + 1, mono=True))
    o.append(bar(96, y + 70, 1300 * v_ / top_, 104, c_, k + 1, value=f"{v_}MB", fs=36))
    o.append(say(96, y + 188, s_, INK, 32, order=k + 1, weight=400))
o.append(note_box(96, 800, 1728, "파일을 받기 전에도 서버는 " + b(f"{u0}MB", OR) + "를 써요. UploadFile로 300MB를 받는 동안에는 이 값이 늘지 않았어요.", OR, 3, 36))
d.save("memory", o, f"크기 제한을 넣기 전에 300MB 파일을 두 방법으로 받고, 서버가 가장 많이 쓴 메모리를 쟀어요. bytes로 받으면 {a1}MB까지 늘어요. UploadFile은 {u1}MB로, 서버를 막 실행했을 때와 같아요. 받은 내용이 1MB를 넘으면 임시 파일에 저장하고 코드가 읽을 때 조금씩 꺼내기 때문이에요. 몇 KB짜리 설정 파일만 받는다면 bytes로 받아도 괜찮아요. 메모리 사용량은 컴퓨터마다 달라요.")

o = d.page("pixels", P3, "17KB 파일의 압축을 풀면 432MB가 돼요")
t1 = T(96, 196, 1728, [("cmd", "uv run look.py")] + [("out", l) for l in out("wide").split("\n") if "화소" in l or "MB" in l], 32, "wide.png 열어 보기")
o.append(t1.html())
o.append(t1.box(1, 1, "144,000,000화소", RED))
yy = t1.top + t1.h + 60
o.append(f'<div style="position:absolute;left:150px;top:{yy + 150}px;width:14px;height:14px;background:{OR};border-radius:3px"></div>')
o.append(say(96, yy + 180, "파일 17KB", OR, 32))
o.append(arrow(330, yy + 157, 560, yy + 157, SUB, 2, 6, 20)); o.append(say(350, yy + 88, "압축 풀기", SUB, 32, order=2))
o.append(f'<div{WIPE(2)} style="position:absolute;left:590px;top:{yy}px;width:330px;height:330px;background:{RED};border-radius:12px"></div>')
o.append(say(620, yy + 118, "12000 × 12000<br>432MB", "#FFFFFF", 36, order=2))
o.append(note_box(990, yy, 834, "한 가지 색으로 채운 사진은 아주 작게 압축돼요. 파일이 17KB라 " + b("10MB 제한", OR) + "에 걸리지 않아요.", OR, 3, 34))
o.append(note_box(990, yy + 170, 834, "사진을 처리하려면 화소마다 색을 3바이트로 풀어야 해서 " + b("화소 수", RED) + "도 따로 제한해요.", RED, 3, 34))
o.append(caption(yy + 400, "작게 압축된 파일로 메모리를 채우는 공격을 압축 폭탄이라고 해요", 4, size=38))
d.save("pixels", o, f"wide.png는 검은색 한 가지로 채운 사진이에요. 파일은 17KB이지만 가로와 세로가 12,000이라 1억 4,400만 화소예요. 화소 하나를 빨강, 초록, 파랑에 1바이트씩, 모두 3바이트로 저장하면 432MB가 돼요. 실제로 색까지 풀었을 때 파이썬은 메모리를 {FACTS['wide_mb']}MB까지 썼어요. 메모리가 작은 서버는 이런 파일 몇 개만 받아도 꺼질 수 있어요. Pillow도 9천만 화소쯤부터 경고를 출력하고, 1억 8천만 화소가 넘으면 오류를 내요. 화면에서는 그 경고를 뺐어요. zip 같은 압축 파일로도 같은 공격을 해요.")

o = d.page("maxpix", P3, "압축을 풀기 전에 화소 수 확인하기")
c1 = C(96, 196, 1200, "MAX_PIXELS = 50_000_000", "photos.py", 34)
o.append(c1.html())
c2 = C(96, c1.top + c1.h + 24, 1200, part_of(END, "def make_small(file):", "        photo = ImageOps"), "photos.py", 29, lh=1.65)
o.append(c2.html())
o.append(c2.band(1, c2.find("if photo.width"), c2.find("raise Image"), RED))
o.append(note_box(1350, 210, 474, "휴대폰 사진은 보통 " + b("1,200만 화소", OR) + "라서 5천만까지 받아요.", OR, 1, 33))
o.append(note_box(1350, c2.top + 60, 474, m("Image.open", SRV) + "은 가로와 세로만 읽어요. " + b("432MB로 풀기 전", SRV) + "이라 메모리를 거의 쓰지 않고 거절해요.", SRV, 2, 33))
t1 = T(96, c2.top + c2.h + 36, 1728, trow("refused", 1, "err"), 29, "wide.png 올리기", fade(3))
o.append(t1.html())
o.append(t1.box(3, 1, "사진은 5천만 화소까지 올릴 수 있어요", RED))
o.append(why("Pillow와 같은 오류를 내면 Pillow가 거절한 사진도 같은 except에서 처리해요.", 4))
d.save("maxpix", o, "make_small의 앞부분이에요. Image.open은 파일 앞부분에 적힌 가로와 세로만 읽고, 화소는 아직 풀지 않아요. 바로 다음 줄에서 두 값을 곱해 제한을 넘는지 확인하면 메모리를 거의 쓰지 않고 거절할 수 있어요. 휴대폰 사진은 보통 1,200만 화소예요. 고화질 설정으로 찍은 더 큰 사진까지 받으려면 화소 수와 10MB 제한을 함께 늘려요. DecompressionBombError는 Pillow가 너무 큰 사진을 열 때 내는 오류예요. 우리 코드에서도 같은 오류를 내면 except 한 곳에서 400으로 응답할 수 있어요.")

# ================================================================ part 4
o = d.page("lying", P4, "휴대폰은 사진을 눕혀 저장하고 방향을 따로 적어요")
o.append(pic("lying", 96, 200, 620))
o.append(say(96, 690, "저장된 사진 4000 × 3000", INK, 32))
o.append(arrow(750, 430, 1000, 430, SRV, 2, 7, 24))
o.append(say(745, 340, "exif_transpose", SRV, 30, order=2, mono=True))
o.append(pic("upright", 1040, 200, 366, 2))
o.append(say(1040, 700, "방향을 바로잡은 사진", INK, 32, order=2))
o.append(note_box(1460, 210, 364, "사진에 " + b("방향 6", OR) + "이 적혀 있어요. 오른쪽으로 90도 돌려서 보여 주라는 뜻이에요.", OR, 1, 31))
o.append(note_box(1460, 460, 364, "방향 번호를 읽지 않는 프로그램에서는 누워 보여요.", RED, 1, 31))
o.append(caption(820, "새 파일에는 방향 번호가 남지 않으니 " + b("저장하기 전에", SRV) + " 돌려야 해요", 3, size=37))
d.save("lying", o, "휴대폰을 세워서 찍어도 원본은 옆으로 누운 상태로 저장되고, 어느 쪽으로 돌려야 하는지는 사진 안에 번호로 적혀요. 사진에 함께 저장되는 이런 정보를 EXIF라고 해요. 촬영 날짜, 카메라 이름, 방향이 여기에 들어 있어요. 휴대폰이나 브라우저는 방향 번호를 읽고 사진을 돌려서 보여 줘요. 그런데 사진을 줄여 새로 저장하면 이 번호가 빠져서 옆으로 누운 채로 보여요. exif_transpose는 번호를 읽고 화소를 실제로 돌려요. 왼쪽은 실습에 쓰는 원본이고 오른쪽은 우리 코드로 만든 결과예요.", part=("p4", N4))

o = d.page("gps", P4, "사진에 들어 있는 촬영 위치")
el = out("exif").split("\n")
t1 = T(96, 200, 1728, [("cmd", "uv run look.py")] + [("out", l) for l in el], 30, "pen.jpg와 새로 저장한 small.webp의 EXIF", lh=1.7)
o.append(t1.html())
g = el[1]
o += [t1.box(1, 2, g, RED), t1.box(2, 3, "남은 정보 {}", SRV)]
yy = t1.top + t1.h + 60
o.append(note_box(96, yy, 830, "북위 37도 34분, 동경 126도 58분은 " + b("서울 시청 근처", RED) + "예요. 집에서 찍은 사진이라면 집 위치가 나와요.", RED, 1, 36))
o.append(note_box(990, yy, 834, b("새로 저장한 사진", SRV) + "에는 위치가 없어요. 그래서 원본 대신 이 사진을 보여 줘요.", SRV, 2, 36))
o.append(caption(yy + 230, "고객이 올린 후기 사진을 다른 고객에게 보여 줄 때도 위치를 지워야 해요", 3, size=38))
d.save("gps", o, "휴대폰에서 위치 저장을 켜 두면 사진을 찍은 곳의 위도와 경도가 EXIF에 들어가요. 연습용 사진에는 서울 시청 근처의 좌표를 넣어 뒀어요. 후기나 중고 거래 사진을 원본 그대로 보여 주면, 사진을 내려받은 사람이 올린 사람의 집 위치를 알게 될 수도 있어요. Pillow로 WebP를 새로 저장할 때 EXIF를 따로 넘기지 않으면 새 파일에는 EXIF가 빠져요. 저장하는 형식에 따라 다를 수 있으니, 6파트의 테스트에서 위치가 정말 빠졌는지 확인해요.")

o = d.page("small", P4, f"긴 쪽을 1200화소로 줄이면 {photo_b / 1e6:.1f}MB가 {small_b / 1e3:.0f}KB가 돼요")
c1 = C(96, 196, 1140, "photo = ImageOps.exif_transpose(photo)\nphoto.thumbnail((1200, 1200))\nphoto.save(BOX / name)", "photos.py · 관련된 세 줄", 35, lh=1.8)
o.append(c1.html())
o += [c1.box(1, 1, "(1200, 1200)", OR), c1.under(2, 2, "name", SRV)]
o.append(note_box(1290, 206, 534, m("thumbnail", OR) + "은 비율을 지키면서 긴 쪽을 1200으로 줄여요. 더 작은 사진은 그대로 둬요.", OR, 1, 32))
o.append(note_box(1290, 400, 534, "이름이 " + m(".webp", SRV) + "로 끝나면 WebP로 저장해요.", SRV, 2, 32))
yy = c1.top + c1.h + 90
o.append(bar(330, yy, 1300, 100, RED, 3, label_="원본 JPEG", value=f"{photo_b / 1e6:.1f}MB", fs=34))
o.append(bar(330, yy + 140, 1300 * small_b / photo_b, 100, SRV, 3, label_="줄인 WebP", value=f"{small_b / 1e3:.0f}KB", fs=34))
o.append(caption(yy + 320, f"사진 30장이 있는 상품 목록이라면 {photo_b * 30 / 1e6:.0f}MB 대신 {small_b * 30 / 1e6:.0f}MB를 내려받아요", 4, size=40))
d.save("small", o, f"thumbnail은 비율을 지키면서 정한 크기 안에 들어오도록 줄여요. 4000 곱하기 3000 사진의 방향을 바로잡고 줄이면 900 곱하기 1200이 돼요. 1200은 상품 상세 화면에서 크게 봐도 흐리지 않을 만큼의 크기예요. save는 파일 이름의 확장자를 보고 저장할 형식을 정해요. WebP는 요즘 브라우저에서 모두 열리고, 화질이 같으면 JPEG보다 작아요. {photo_b / 1e6:.1f}MB였던 사진이 {small_b / 1e3:.0f}KB가 됐어요. 연습용 사진은 프로그램으로 그린 그림이라서 실제 사진은 줄어드는 비율이 달라요.")

o = d.page("kinds", P4, "HEIC, GIF, SVG 파일을 올렸을 때")
o.append(table(96, 196, 1728, [("보낸 파일", 300), ("서버의 응답", 620), ("설명", 808)],
               [["JPEG, PNG", "저장해요", "휴대폰 사진과 화면 캡처에 많이 쓰는 형식이에요"], ["WebP", "저장해요", "웹에서 내려받은 이미지에 많아요"], ["HEIC", "400. Pillow에서 열 수 없어요", "아이폰 설정의 카메라 포맷을 호환성 우선으로 바꿔요"],
                ["GIF", "400. 허용한 형식이 아니에요", "저장하면 첫 장면만 남아서 뺐어요"], ["SVG", "400. 이미지가 아닌 코드예요", "스크립트가 들어 있을 수 있어서 받지 않아요"]], 31, 116, attrs=STAGGER(1, 100),
               colors={(0, 1): SRV, (1, 1): SRV, (2, 1): RED, (3, 1): RED, (4, 1): RED}))
o.append(note_box(96, 920, 1728, "화면의 파일 입력에 " + m('accept="image/jpeg"', OR) + "를 넣으면 아이폰이 JPEG로 바꿔 보내기도 해요.", OR, 2, 32))
d.save("kinds", o, "아이폰은 기본 설정에서 사진을 HEIC로 저장해요. Pillow에는 HEIC를 여는 기능이 없어서 우리 서버는 400으로 응답해요. 그래서 오류 안내에 받을 수 있는 형식을 적어 뒀어요. HEIC를 꼭 받아야 하면 이 형식을 지원하는 패키지를 따로 설치해요. 아이폰의 브라우저에서 올릴 때 JPEG로 바꿔 보내는 경우가 있다고 하지만, 기기와 브라우저마다 다르고 이 강의에서는 확인하지 못했어요. SVG는 텍스트로 그린 그림이라 스크립트를 넣을 수 있어요. 고객이 올린 SVG를 그대로 보여 주면 다른 고객의 브라우저에서 그 스크립트가 실행될 수 있어요.")

# ================================================================ part 5
o = d.page("places", P5, "사진 파일과 파일 이름을 나눠 저장해요")
o.append(nbox(96, 240, 420, 130, "사진 업로드", SRV, "쇼핑몰 서버", fs=32, mono=False))
o.append(cyl(760, 200, 460, 210, "photos 테이블", DB, "id, product_id, name", rise(1)))
o.append(arrow(530, 300, 744, 300, DB, 1, 5, 18)); o.append(label(637, 262, "이름", DB, 1, 28, mono=False))
o.append(f'<div{rise(2)} style="position:absolute;left:760px;top:480px;width:460px;height:210px;box-sizing:border-box;border:4px solid {OR};border-radius:14px;background:#FFFFFF;padding:22px 28px">'
         + p(f"font-family:{MONO};font-size:32px;font-weight:700;color:{OR}", "files/") + p(f"font-family:{MONO};font-size:25px;line-height:1.7;color:{SUB}", fname[:18] + "….webp<br>4e90….webp") + "</div>")
o.append(arrow(310, 385, 744, 585, OR, 2, 5, 18)); o.append(label(480, 510, "파일", OR, 2, 28, mono=False))
o.append(note_box(1290, 210, 534, "테이블에는 " + b("상품 번호와 파일 이름", DB) + "을 저장해요. SQL로 상품의 사진을 찾아요.", DB, 1, 33))
o.append(note_box(1290, 490, 534, "용량이 큰 " + b("사진 내용", OR) + "은 폴더에 저장해요. 데이터베이스 백업이 커지지 않아요.", OR, 2, 33))
o.append(note_box(96, 770, 1728, "사진을 테이블에 바이트로 저장하는 방법도 있어요. 사진이 많아지면 데이터베이스와 백업이 몇 GB씩 커져서 보통은 나눠 저장해요.", SUB, 3, 34))
o.append(caption(910, "나눠 저장하면 한쪽만 저장되고 다른 쪽은 실패하는 경우를 처리해야 해요", 4, size=38))
d.save("places", o, "PostgreSQL에도 바이트를 저장하는 열 타입이 있어서 사진을 테이블에 넣을 수는 있어요. 하지만 사진이 만 장이면 테이블이 몇 GB가 되고 백업과 복사가 모두 느려져요. 그래서 파일은 폴더에 저장하고, 테이블에는 파일 이름과 상품 번호만 저장해요. 클라우드에서는 폴더 대신 S3나 Cloud Storage를 쓰는데, 테이블에 이름만 저장했다면 테이블은 바꾸지 않아도 돼요. 두 곳에 나눠 저장하면 한쪽만 저장되고 다른 쪽은 실패할 수 있어요. 그때 무엇이 남는지는 다음 장부터 확인해요.", part=("p5", N5))

o = d.page("sql", P5, "photos.sql로 테이블 추가하기")
c1 = C(96, 196, 1180, CODE["s215/photos.sql"], "photos.sql", 29, lh=1.65)
o.append(c1.html())
sp, last_ = lspots(c1, [("product_id integer", 1, DB), ("name text", 1, OR), ("CREATE INDEX", 1, SRV)])
o += sp
o.append(note_box(1330, 200, 494, m("REFERENCES products", DB) + "<br>없는 상품 번호는 저장되지 않아요. 상품을 삭제하면 이 행도 삭제돼요", DB, 1, 31))
o.append(note_box(1330, 410, 494, m("UNIQUE", OR) + "<br>같은 이름은 한 번만 저장돼요", OR, 2, 31))
o.append(note_box(1330, 540, 494, "20강에서 배운 " + b("두 열 인덱스", SRV) + "로 상품의 사진을 순서대로 찾아요", SRV, 3, 31))
t1 = T(96, max(c1.top + c1.h, 670) + 30, 1728, [("cmd", SC["table"][0]["cmd"]), ("out", "CREATE TABLE"), ("out", "CREATE INDEX")], 30, "다른 터미널", fade(last_))
o.append(t1.html())
o.append(why("shop.sql을 다시 실행하면 주문이 지워져서, 새 테이블은 별도 파일로 추가해요.", last_ + 1))
d.save("sql", o, "사진을 저장할 테이블을 추가해요. product_id는 products 테이블을 가리키는 외래 키예요. ON DELETE CASCADE를 적으면 상품을 삭제할 때 그 상품의 사진 행도 함께 삭제돼요. 주문은 지난 기록을 남겨야 해서 주문이 있는 상품을 삭제하지 못하게 했지만, 사진은 상품이 없어지면 쓸 일이 없어요. 테스트에서 쓰는 shop_test에도 같은 파일을 실행하세요. 이제 shop.sql을 다시 실행하려면 photos 테이블을 먼저 삭제해야 해요. 그대로 실행하면 주문과 회원은 지워지는데 products는 지워지지 않아서 상품이 두 번씩 들어가요. 테이블을 자주 바꾸게 되면 14강의 Alembic 같은 마이그레이션 도구를 써요.")

o = d.page("leftover", P5, "없는 상품에 올렸더니 파일만 남았어요")
c1 = C(96, 190, 1300, part_of(CODE["v/leftover"], "def upload_photo"), "photos.py · 파일을 먼저 저장하는 코드", 25, lh=1.6)
o.append(c1.html())
o += [c1.box(1, c1.find("photo.save"), "photo.save(BOX / name)", OR), c1.under(2, c1.find("return conn"), "conn.execute", RED)]
o.append(note_box(1430, 206, 394, b("파일을 먼저", OR) + " 저장해요", OR, 1, 30))
o.append(note_box(1430, 300, 394, b("999번 상품이 없어서", RED) + "<br>테이블에는 저장하지 못해요", RED, 2, 30))
t1 = T(96, c1.top + c1.h + 34, 1728, [("cmd", cut(SC["leftover"][0]["cmd"])), ("err", out("leftover", 0)), ("cmd", "ls files"), ("err", out("leftover", 1))], 28, "999번 상품에 사진 올리기", fade(2))
o.append(t1.html())
o.append(t1.box(3, 3, out("leftover", 1), RED))
yy = t1.top + t1.h + 40
o.append(note_box(96, yy, 1728, "트랜잭션은 테이블만 되돌려요. " + b("폴더에 저장한 파일은 그대로 남아요", RED) + ".", RED, 4, 36))
d.save("leftover", o, "사진을 줄여 폴더에 먼저 저장하고, 그다음 테이블에 저장하는 코드예요. 999번 상품은 없으니 테이블에 저장할 때 외래 키 오류가 나요. 요청을 보낸 쪽에는 19강에서 만든 대로 문의 번호가 적힌 500이 가요. 8강에서 본 것처럼 데이터베이스는 실패한 작업을 되돌리지만, 폴더에 저장한 파일은 지워지지 않아요. 이 파일은 테이블에 없어서 화면에 나오지 않고 우리 API로 지울 방법도 없어요. 같은 요청이 되풀이될 때마다 디스크에 파일이 하나씩 늘어나요.")

o = d.page("order", P5, "테이블에 먼저 저장하고 파일은 나중에 저장해요")
c1 = C(96, 190, 1240, part_of(END, "def upload_photo"), "photos.py", 26, lh=1.95)
o.append(c1.html())
sp, last_ = lspots(c1, [("photo = make_small", 1, OR), ("    try:", 4, DB), ("photo.save", 1, SRV)])
o += sp
o.append(note_box(1390, 206, 434, b("1. 사진 확인", OR) + "<br>사진이 아니면 400으로 끝나요", OR, 1, 30))
o.append(note_box(1390, 370, 434, b("2. 테이블에 저장", DB) + "<br>상품이 없으면 404로 끝나요", DB, 2, 30))
o.append(note_box(1390, 534, 434, b("3. 파일 저장", SRV) + "<br>실패하면 테이블에 저장한 행도 되돌려요", SRV, 3, 30))
t1 = T(96, max(c1.top + c1.h, 690) + 34, 1728, [("cmd", cut(SC["order"][0]["cmd"])), ("ok", out("order", 0))], 28, "순서를 바꾸고 다시 올리기 · files에 새 파일이 생기지 않았어요", fade(last_))
o.append(t1.html())
o.append(why("되돌릴 수 있는 테이블 저장을 먼저 하면, 중간에 실패해도 파일이 남지 않아요.", last_ + 1))
d.save("order", o, "파일을 저장하는 단계를 맨 뒤로 옮겼어요. 먼저 사진을 메모리에서 줄여 보고, 사진이 아니면 400으로 끝나요. 다음으로 테이블에 저장해요. 상품이 없으면 ForeignKeyViolation이 나고, 이 오류를 404로 바꿔 응답해요. 파일은 마지막에 저장해요. 디스크가 가득 차서 파일을 저장하지 못하면 get_conn이 트랜잭션을 되돌려서 테이블에 저장한 행도 사라져요. 다만 파일을 저장한 직후, 트랜잭션이 확정되기 전에 서버가 꺼지면 파일만 남을 수 있어요. 이렇게 남은 파일은 뒤에서 볼 sweep.py로 지워요. PHOTO_COLS는 db.py에, Photo는 models.py에 추가해요.")

o = d.page("show", P5, "사진 주소에는 파일 이름 대신 번호를 써요")
c1 = C(96, 190, 1728, part_of(END, '@router.get("/photos/'), "photos.py", 30, lh=1.6)
o.append(c1.html())
o += [c1.box(1, c1.find("def show_photo"), "photo_id: int", CLI), c1.box(2, c1.find("SELECT name"), "SELECT name FROM photos WHERE id = %s", DB), c1.box(3, c1.find("return FileResponse"), "FileResponse", SRV)]
yy = c1.top + c1.h + 50
for k, (t_, c_) in enumerate(((m("/photos/3", CLI) + "처럼 정수만 받아요. 문자를 넣으면 422로 응답해요", CLI), ("파일 이름은 " + b("테이블", DB) + "에서 조회해요. 주소로 다른 폴더에 접근하지 못해요", DB), (m("FileResponse", SRV) + "는 형식을 헤더에 적고 파일을 나눠 보내요", SRV))):
    o.append(note_box(96 + k * 586, yy, 556, t_, c_, k + 1, 33))
o.append(caption(yy + 230, m("/files/{이름}", RED) + "으로 받으면 " + m("..", RED) + "이 든 이름을 거르는 코드가 또 필요해요", 4, size=38))
d.save("show", o, "저장한 사진을 보내는 주소예요. 사진 번호를 받아 테이블에서 파일 이름을 조회하고, 그 파일로 응답해요. FileResponse는 16강에서 출고 화면의 HTML 파일을 보낼 때 썼어요. 파일의 확장자를 보고 Content-Type을 image/webp로 정해요. 주소에서 파일 이름을 직접 받으면 업로드할 때처럼 이름에 ../를 넣어서 다른 폴더의 파일을 읽으려는 요청이 올 수 있어요. 상품 사진은 누구에게나 공개하는 정보라서 로그인을 확인하지 않았어요. 신분증이나 영수증 사진이라면 get_user를 의존성으로 넣고 파일의 주인인지 확인해야 해요.")

o = d.page("seen", P5, "올린 사진을 고객 화면에 표시하기")
pid = FACTS["photo_id"]
t1 = T(96, 196, 1180, trow("good", 0) + trow("good", 2) + [("cmd", f"curl … localhost:8000/photos/{pid}"), ("ok", out("good", 3))], 27, "사진 올리기, 목록 조회, 사진 받기", lh=1.75)
o.append(t1.html())
o += [t1.box(1, 1, f'"id":{pid}', SRV), t1.box(3, len(t1.rows) - 1, "image/webp", OR)]
bx = 1330
o.append(f'<div{rise(2)} style="position:absolute;left:{bx}px;top:196px;width:494px;height:720px;border-radius:16px;background:#FFFFFF;border:3px solid {LINE};box-sizing:border-box;overflow:hidden"><div style="height:56px;background:#E8E5DC;display:flex;align-items:center;padding:0 20px;font-family:{MONO};font-size:21px;color:{INK}">localhost:8000/photos/{pid}</div></div>')
o.append(pic("upright", bx + 47, 280, 400, 2, r=6))
o.append(say(bx + 47, 834, "브라우저에서 사진 주소를 연 모습", SUB, 26, order=2, weight=400))
o.append(note_box(96, t1.top + t1.h + 50, 1180, "화면 코드에는 " + m(f'<img src="…/photos/{pid}">', CLI) + " 한 줄을 넣어요. React와 Next.js에서도 같아요.", CLI, 4, 34))
o.append(caption(t1.top + t1.h + 200, "사진은 관리자만 올리고, 보는 것은 누구나 할 수 있어요", 4, size=36, w=1180))
d.save("seen", o, f"관리자가 사진을 올리자 응답에 {pid}번이라는 사진 번호가 나왔어요. 앞에서 실패한 요청도 번호를 하나씩 썼기 때문에 1번이 아니에요. 트랜잭션을 되돌려도 이미 쓴 번호는 다시 쓰지 않아요. 목록 주소로 요청하면 상품에 등록된 사진 번호가 나와요. 브라우저에서 사진 주소를 열면 방향을 바로잡은 사진이 보여요. 오른쪽 브라우저 창은 설명하려고 그린 그림이고, 안에 든 사진은 우리 서버가 만든 결과예요. 마지막 curl의 점 세 개는 응답을 파일로 저장하고 상태 코드, 형식, 크기를 출력하는 옵션을 줄인 표시예요.")

o = d.page("sweep", P5, "상품을 삭제하면 사진 파일이 남아요")
n0, n1 = out("product", 2).strip(), out("product", 4).strip()
t1 = T(96, 196, 1728, [("cmd", cut(SC["product"][1]["cmd"])), ("cmd", "ls files | wc -l"), ("err", n0), ("cmd", "uv run sweep.py 0"), ("ok", out("product", 3)), ("cmd", "ls files | wc -l"), ("ok", n1)], 30, "사진이 있는 상품을 삭제한 뒤 파일 세기", lh=1.65)
o.append(t1.html())
o += [t1.box(1, 2, n0, RED), t1.box(2, 4, f"테이블에 없는 {int(n0) - int(n1)}개를 지웠어요", SRV)]
yy = t1.top + t1.h + 60
o.append(note_box(96, yy, 830, m("sweep.py", SRV) + "는 폴더와 테이블의 파일 이름을 비교해서 " + b("테이블에 없는 파일", SRV) + "을 지워요.", SRV, 2, 34))
o.append(note_box(990, yy, 834, "숫자 없이 실행하면 만든 지 " + b("60분이 넘은 파일", OR) + "만 지워요. 업로드 중인 파일을 지우지 않기 위해서예요.", OR, 3, 34))
o.append(caption(yy + 220, "삭제하는 코드마다 파일까지 지우는 대신, 하루에 한 번 실행해 정리해요", 4, size=38))
d.save("sweep", o, "상품을 삭제하면 ON DELETE CASCADE로 사진 행도 삭제돼요. 하지만 데이터베이스는 폴더를 관리하지 않으니 파일은 남아요. 상품을 삭제하는 코드에서 파일까지 지울 수도 있지만, 한 곳이라도 빠뜨리거나 중간에 실패하면 파일이 또 남아요. 그래서 테이블에 없는 파일을 지우는 프로그램을 따로 만들어 정기적으로 실행해요. 연습할 때는 0을 붙여서 방금 만든 파일도 바로 지워요. 실제로는 0을 빼고 하루에 한 번쯤 실행하세요. 폴더와 데이터베이스가 서로 다른 서버의 것이면 정상 사진까지 모두 지울 수 있어요. 처음에는 path.unlink()를 print(path)로 바꿔서 지울 파일의 이름부터 확인하세요.")

# ================================================================ part 6
o = d.page("refused", P6, "잘못된 요청을 거절하는 단계")
RF = [("300MB 파일", "max_body_size", "413", "본문을 받기 전"), ("로그인 안 함, 일반 고객", "get_admin", "401, 403", "폼을 읽은 뒤"), ("텍스트, 잘린 사진, GIF", "Image.open, exif_transpose", "400", "사진을 열 때"), ("1억 화소 사진", "MAX_PIXELS", "400", "압축을 풀기 전"), ("없는 상품", "ForeignKeyViolation", "404", "테이블에 저장할 때")]
o.append(table(96, 196, 1728, [("요청", 520), ("거절하는 코드", 600), ("응답", 260), ("시점", 348)], [[e(a_), m(b_), e(c_), e(d_)] for a_, b_, c_, d_ in RF], 33, 118, attrs=STAGGER(1, 110), colors={(k, 2): RED for k in range(5)}))
o.append(note_box(96, 930, 1728, "다섯 가지 모두 " + b("파일을 저장하기 전", SRV) + "에 거절해서 files 폴더에 남는 파일이 없어요.", SRV, 2, 35))
d.save("refused", o, "잘못된 요청을 어느 코드가 언제 거절하는지 정리한 표예요. 본문 크기는 받기 전에, 화소 수는 압축을 풀기 전에 확인해서 메모리와 디스크를 쓰기 전에 거절해요. 로그인 확인은 폼을 읽은 뒤에 실행되니, 로그인하지 않은 사람도 10MB까지는 보낼 수 있어요. 이런 요청까지 막으려면 서버 앞에 둔 프록시에서 거르거나, 22강 끝에서 볼 방법처럼 브라우저가 저장소로 바로 올리게 해요.", part=("p6", N6))

o = d.page("tests", P6, "잘못된 파일을 보내는 테스트")
TS = CODE["s215/test_photos.py"]
c1 = C(96, 190, 1130, part_of(TS, "def send(") + "\n\n\n" + part_of(TS, "def test_no_product") + "\n\n\n" + part_of(TS, "def test_name_and").split("\n    tags")[0] + "\n    …\n    " + part_of(TS, "def test_name_and").split("\n    ", 5)[5], "test_photos.py", 23, lh=1.5)
o.append(c1.html())
o += [c1.under(1, c1.find("files = {"), '(name, data, "image/jpeg")', CLI), c1.under(2, c1.find("assert saved_files() == []"), "saved_files() == []", SRV), c1.under(3, c1.find("assert \"evil\""), '"evil" not in path.name', OR)]
o.append(note_box(1280, 200, 544, m("files=", CLI) + "에 이름, 내용, 종류를 넣어 보내요", CLI, 1, 30))
o.append(note_box(1280, 320, 544, "실패한 요청 뒤에 " + b("폴더가 비어 있는지", SRV) + " 확인해요. 폴더는 테스트마다 새로 만들어요", SRV, 2, 30))
fl = [l for l in out("tests_broken").split("\n") if l.startswith("FAILED")]
t1 = T(1270, 500, 554, [("cmd", "uv run pytest -q …")] + [("err", "FAILED …" + l.split(" - ")[0].split("::test")[1]) for l in fl] + [("err", out("tests_broken").split("\n")[-1])], 22, "파일을 먼저 저장하도록 바꿨을 때", fade(4))
o.append(t1.html())
t2 = T(1270, t1.top + t1.h + 24, 554, [("cmd", "uv run pytest"), ("ok", re.search(r"\d+ passed in [\d.]+s", out("tests_all"))[0])], 28, "순서를 다시 고친 뒤", fade(5))
o.append(t2.html())
d.save("tests", o, "TestClient에서도 files로 파일을 보낼 수 있어요. 테스트에 쓰는 사진은 Pillow로 그때그때 만들어서 레포에 사진 파일을 넣지 않아도 돼요. conftest.py에서는 BOX를 pytest의 tmp_path로 바꿔요. tmp_path는 테스트마다 새로 만드는 임시 폴더라서 실제 files 폴더를 건드리지 않아요. 앞에서 확인한 문제마다 테스트를 하나씩 만들었어요. 파일을 먼저 저장하도록 순서를 되돌리면 없는 상품에 올리는 테스트가 실패해요. 코드의 점 세 개는 촬영 위치를 넣은 사진을 만드는 줄을 줄인 표시예요. 마지막 테스트는 요청에 적힌 이름이 저장할 이름에 들어가지 않았는지, 촬영 위치가 빠졌는지 확인해요.")

o = d.page("nginx", P6, "nginx는 기본으로 1MB까지만 받아요")
t1 = T(96, 196, 1080, [("cmd", "curl … localhost:8080/products/1/photos …"), ("err", "413 Request Entity Too Large"), ("err", re.search(r"nginx/[\d.]+", out("nginx_small"))[0])], 30, f"nginx를 거쳐 {photo_b / 1e6:.1f}MB 사진 보내기")
o.append(t1.html())
o.append(t1.box(1, 2, re.search(r"nginx/[\d.]+", out("nginx_small"))[0], RED))
o.append(note_box(1240, 206, 584, "이 413은 " + b("nginx가 보낸 응답", RED) + "이에요. 요청이 FastAPI 앱까지 오지 않아서 앱 로그에는 기록이 없어요.", RED, 1, 33))
c1 = C(96, t1.top + t1.h + 40, 1080, CODE["nginx.conf"], "nginx.conf", 25, lh=1.5, lang="nginx", path="shop-api")
o.append(c1.html())
o.append(c1.box(2, c1.find("client_max_body_size"), "client_max_body_size 10m;", SRV))
o.append(note_box(1240, c1.top + 30, 584, "앱과 " + b("같은 10MB", SRV) + "로 맞춰요. 둘이 다르면 작은 쪽에서 거절돼요.", SRV, 2, 33))
t2 = T(1230, c1.top + 190, 594, [("cmd", "curl … localhost:8080/…"), ("ok", out("nginx_big"))], 27, "설정을 추가하고 다시 보내기", fade(3))
o.append(t2.html())
d.save("nginx", o, "Docker 과목 3강에서 쓴 nginx를 FastAPI 앞에 뒀어요. 이렇게 요청을 먼저 받아서 앱으로 넘기는 서버를 프록시라고 하고, 배포할 때 많이 써요. 내 컴퓨터에서는 올라가던 사진이 배포한 뒤에 413으로 거절되면 프록시의 제한부터 확인하세요. nginx는 본문 크기를 기본으로 1MB까지만 허용해요. 응답에 nginx라고 적혀 있고 앱 로그에 기록이 없으면 nginx에서 거절된 거예요. client_max_body_size로 제한을 늘려요. host.docker.internal은 컨테이너 안에서 내 컴퓨터에 접속할 때 쓰는 이름이에요. 클라우드의 로드 밸런서나 서버리스 서비스에도 저마다 제한이 있으니 배포하기 전에 문서에서 찾아보세요. 명령의 점 세 개는 파일과 토큰 옵션을 줄인 표시예요.")

o = d.page("real", P6, "실제 서비스에서 더 정해야 하는 것")
RL = [("볼 수 있는 사람", "신분증이나 진단서처럼 공개하면 안 되는 파일은 요청마다 권한을 확인해요", RED), ("원본 보관", "나중에 더 큰 크기가 필요하면 원본도 저장하고, 외부에는 공개하지 않아요", OR), ("저장 위치", "서버가 두 대면 폴더를 함께 쓰지 못해요. S3 같은 저장소에 저장해요", CLI),
      ("문서 파일", "PDF와 엑셀도 크기, 종류, 저장할 이름을 확인하고 남는 파일을 정리해요", SRV), ("처리 시간", f"큰 사진 한 장을 줄이는 데 {FACTS['one_s']:.1f}초쯤 걸려요. 여러 장은 22강에서 다뤄요", PUR)]
for k, (a_, b_, c_) in enumerate(RL):
    y = 204 + k * 136
    o.append(f'<div{rise(1 + k // 2)} style="position:absolute;left:96px;top:{y}px;width:10px;height:96px;border-radius:5px;background:{c_}"></div>')
    o.append(say(136, y + 18, a_, c_, 38, order=1 + k // 2))
    o.append(p(f"position:absolute;left:460px;top:{y + 20}px;width:1364px;font-size:34px;line-height:1.4;color:{INK};word-break:keep-all", b_, rise(1 + k // 2)))
o.append(caption(900, "바이러스 검사와 동영상 변환은 전용 서비스를 쓰는 경우가 많아요", 4, size=36))
d.save("real", o, "이번 코드는 쇼핑몰 상품 사진에 맞춰 만들었어요. 실제 서비스에 쓰거나 다른 파일을 받으려면 화면의 다섯 가지를 더 정해야 해요. 폴더에 저장하는 방법은 서버가 한 대일 때만 쓸 수 있어요. 서버를 두 대로 늘리면 첫 번째 서버에 저장한 사진이 두 번째 서버에는 없기 때문이에요. S3에 파일을 저장하는 방법은 AWS와 GCP 7강에서 배워요. RAG 과목에서 PDF를 받을 때도 크기를 제한하고, 열어서 종류를 확인하고, 저장할 이름을 새로 만들고, 테이블과 저장소에 함께 저장해요. " + f"{FACTS['one_s']:.1f}초는 이 컴퓨터에서 사진 한 장을 줄이고 저장하는 데 걸린 시간이에요.")

d.trouble([("relation \"photos\" does not exist", "photos.sql을 실행하지 않았어요", "shop_demo와 shop_test에 각각 실행하기"), ("422와 Field required", "-F에 적은 이름이 file이 아니에요", "-F file=@samples/pen.jpg"), ("422와 Expected UploadFile", "@가 없어서 문자열로 보냈어요", "file= 뒤에 @ 추가하기"), ("413인데 앱 로그에는 없어요", "앞에 있는 nginx가 거절했어요", "client_max_body_size 늘리기"), ("cannot drop table products", "photos가 products를 가리켜요. 주문과 회원은 이미 지워졌어요", "DROP TABLE photos; 실행 뒤 모두 다시 넣기"),
           ("사진 주소가 500이에요", "테이블에는 있는데 files에 파일이 없어요", "서버를 실행한 폴더와 files 확인하기"), ("아이폰 사진이 400이에요", "HEIC 형식이에요", "JPEG로 바꿔서 보내기"), ("/products/1/photos가 InvalidURL", "Git Bash가 경로를 바꿨어요", "export MSYS_NO_PATHCONV=1")],
          "실습에서 자주 나오는 오류예요. 422는 폼의 필드 이름이 함수의 매개변수 이름인 file과 다를 때 나와요. 413이 나오면 어디에서 보낸 응답인지 먼저 확인하세요. 우리 앱이 거절했다면 앱 로그에 413이 남아요. shop.sql을 다시 실행하고 싶으면 photos 테이블을 먼저 삭제해요. 사진 주소가 500이면 테이블에 저장된 이름의 파일이 폴더에 없는 상태예요. 서버를 다른 폴더에서 실행했을 때도 그 폴더의 files를 찾기 때문에 같은 오류가 나요.")
d.recap([("파일 하나를 받을 때", "UploadFile", "curl -F file=@pen.jpg …", SRV),
         ("너무 큰 요청을 거절할 때", "max_body_size", "FastAPI(max_body_size=10 * 1024 * 1024)", RED),
         ("사진이 맞는지 확인할 때", "Image.open", 'formats=["JPEG", "PNG", "WEBP"], width * height', OR),
         ("화면에 보여 줄 크기로 줄일 때", "thumbnail", "exif_transpose → thumbnail → save", PUR),
         ("테이블과 폴더에 나눠 저장할 때", "테이블 먼저, 파일 나중", "INSERT … RETURNING, photo.save(…)", DB)],
        "22강에서는 사진 스무 장을 한꺼번에 올려요. 한 장이 잘못돼도 나머지는 저장하고, 6초쯤 걸리는 크기 줄이기는 작업자에게 맡겨요.",
        "변형 과제로 사진 삭제 기능을 만들어요. DELETE /photos/{photo_id}를 추가하고 관리자만 쓸 수 있게 해요. 테이블의 행과 파일 가운데 무엇을 먼저 지울지 정해야 해요. 업로드할 때처럼 되돌릴 수 있는 쪽을 먼저 처리해 보세요. DELETE FROM photos WHERE id = %s RETURNING name을 쓰면 삭제한 행의 파일 이름을 받을 수 있어요. 완성한 코드는 커밋해요. files와 samples는 .gitignore에 적어 레포에 올라가지 않게 해요.")
d.cheatsheet("파일 받기", ("받고 확인하기", SRV, [("file: UploadFile", "폼에서 file 필드 받기"), ("max_body_size=10 * 1024 * 1024", "앱에서 받을 본문 크기 제한"), ("Image.open(f, formats=[…])", "허용한 형식만 열기"), ("photo.width * photo.height", "압축을 풀기 전에 화소 수 확인"), ("uuid.uuid4().hex", "겹치지 않는 이름 만들기"), ("ImageOps.exif_transpose(photo)", "적힌 방향대로 사진 돌리기"), ("photo.thumbnail((1200, 1200))", "비율을 지키며 줄이기")]),
             ("보내고 응답하기", CLI, [("curl -F file=@pen.jpg …", "파일 하나 보내기"), ("FileResponse(path)", "파일로 응답하기"), ("client.post(…, files={…})", "테스트에서 파일 보내기"), ("tmp_path", "테스트마다 새로 만드는 폴더"), ("uv run sweep.py", "테이블에 없는 파일 지우기"), ("client_max_body_size 10m;", "nginx에서 받을 본문 크기 제한")]),
             "이번 강의에서 쓴 코드와 명령을 모았어요. 왼쪽은 업로드 코드에서 쓴 기능이고, 오른쪽은 파일을 보내거나 응답할 때 쓰는 기능이에요. 변형 과제를 할 때 필요한 줄을 찾아보세요. 22강에서는 이 코드에 여러 장 올리기와 작업 큐를 추가해요.", kw=(460, 420))

ORDER = ["cover", "toc", "json", "base64", "form", "first", "evil", "note", "bytes", "open", "name", "big", "limit", "memory", "pixels", "maxpix", "lying", "gps", "small", "kinds",
         "places", "sql", "leftover", "order", "show", "seen", "sweep", "refused", "tests", "nginx", "real", "trouble", "recap", "cheatsheet"]
d.finish(ORDER, [("PaperPlane", CLI, N1, "json", "first"), ("Warning", RED, N2, "evil", "name"), ("Lock", OR, N3, "big", "maxpix"),
                 ("Tool", PUR, N4, "lying", "kinds"), ("Archive", DB, N5, "places", "sweep"), ("Check", SRV, N6, "refused", "real")],
         "상품 사진 한 장을 올리는 기능을 만들어요. 1파트에서 파일을 보내는 요청의 형식을 확인하고, 다섯 줄짜리 코드로 사진을 받아요. 2파트와 3파트에서는 이름을 바꾼 파일, 사진이 아닌 파일, 너무 큰 파일을 보내 보고 하나씩 막아요. 4파트에서 사진의 방향을 바로잡고 줄여요. 5파트에서는 파일과 이름을 폴더와 테이블에 나눠 저장하고, 6파트에서 테스트와 nginx 설정을 추가해요. 마지막에는 오류 해결 표와 한 장 요약이 있어요.", wrap_label="오류 해결 표, 강의 내용 정리, 한 장 요약이에요.")
