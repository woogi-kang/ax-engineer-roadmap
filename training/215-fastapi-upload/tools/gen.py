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
REALN = real_note("Pillow") if "Pillow" in V["packages"] else real_note("pillow")
END = CODE["s215/photos.py"]
P1, P2, P3 = "1. 사진은 JSON에 안 들어가요", "2. 보낸 사람이 적은 말은 믿지 않아요", "3. 너무 큰 것은 일찍 막아요"
P4, P5, P6 = "4. 작고 바로 선 사진으로 저장해요", "5. 파일은 폴더에, 표에는 이름", "6. 서비스에 붙이기 전에"
AUTHS = ' -H "Authorization: Bearer $BOSS"'


def cut(cmd):
    """The command without its token header (the notes say so)."""
    return cmd.replace(AUTHS, " …").replace(AUTHS.replace("$BOSS", "$CUSTOMER"), " …")


def trow(scene, i=0, kind="out"):
    return [("cmd", cut(SC[scene][i]["cmd"]))] + [(kind, l) for l in out(scene, i).split("\n")]


TOKN = " 명령 끝의 점 세 개 자리에는 관리자 토큰을 붙이는 -H 옵션이 있어요. 전체 명령은 교안 실습에 있어요."
photo_b, text_b = (int(x.replace(",", "")) for x in re.findall(r"([\d,]+)바이트", out("base64")))
small_b = int(out("sizes").split("\n")[1].split()[0])
MEM = FACTS["memory"]

# ---------------------------------------------------------------- cover
art = [f'<div{rise(2)} style="position:absolute;left:1010px;top:330px;transform:rotate(-4deg)">' + pic("lying", 0, 0, 420, None).replace("position:absolute;left:0px;top:0px;", "") + "</div>",
       arrow(1450, 500, 1530, 500, "#7FA3E8", 3, 7, 24), pic("upright", 1550, 330, 270, 3, frame="#F6F5F1")]
d.cover(["사진", "한 장 받기"], ["휴대폰으로 찍은 상품 사진을", "안전하고 가볍게 받아 보여 줘요"], art,
        "쇼핑몰 상품 목록에 사진을 붙여요. 파일 하나를 받는 코드는 다섯 줄이면 되지만, 아무나 아무거나 보낼 수 있어서 확인할 것이 많아요. 왼쪽은 휴대폰이 저장한 모습 그대로라 누워 있고, 오른쪽은 서버가 바로 세우고 작게 만든 것이에요. 연습용 사진은 make_photos.py가 그려 줘요. 20강 끝의 ~/shop-api에서 이어 해요.")

# ================================================================ part 1
o = d.page("json", P1, "지금까지처럼 JSON에 넣으면 보내기도 전에 막혀요")
c1 = C(96, 196, 980, CODE["v/json"], "look.py", 27)
o.append(c1.html())
o.append(c1.box(1, c1.find("json.dumps"), "json.dumps", RED))
o.append(note_box(1130, 210, 694, "관리자가 " + b("상품 사진", OR) + "도 보여 달라고 했어요. 상품처럼 JSON으로 보내면 될까요?", OR, None, 34))
t1 = T(96, c1.top + c1.h + 30, 1728, [("cmd", "uv run look.py"), ("out", out("json").split("\n")[0]), ("dim", "Traceback (most recent call last): … (줄였어요)"), ("err", [l for l in out("json").split("\n") if l.startswith("TypeError")][0])], 30, "다른 터미널", fade(1))
o.append(t1.html())
o.append(t1.under(2, 1, r"b'\xff\xd8\xff\xe0", OR))
o.append(note_box(1130, 390, 694, "사진은 글자가 아니라 " + b("바이트", OR) + "예요. JSON에는 글자, 숫자, 참거짓, 목록, 묶음만 들어가요.", OR, 2, 34))
o.append(caption(t1.top + t1.h + 50, "글자가 아닌 것을 보내는 다른 길이 필요해요", 3, size=40))
d.save("json", o, "상품을 추가할 때는 이름과 가격을 JSON으로 보냈어요. 사진도 그렇게 해 봐요. 파일을 바이트로 읽어서 json.dumps에 넣으면 TypeError가 나요. bytes는 JSON으로 바꿀 수 없다는 뜻이에요. 화면의 백슬래시 x로 시작하는 것이 바이트예요. JPEG 파일은 늘 ff d8 ff로 시작해요. JSON은 글자로 된 약속이라 글자, 숫자, 참과 거짓, 없음, 목록과 묶음만 담아요." + REALN, part=("p1", "사진은 JSON에 안 들어가요"))

o = d.page("base64", P1, "글자로 바꿔 넣을 수는 있지만 3분의 1이 더 커져요")
t1 = T(96, 200, 1728, [("cmd", "uv run look.py")] + [("out", l) for l in out("base64").split("\n")], 32, "base64로 바꿔 보기")
o.append(t1.html())
yy = t1.top + t1.h + 60
W = 1300
o.append(bar(330, yy, W * photo_b / text_b, 100, SRV, 1, label_="사진 그대로", value=f"{photo_b / 1e6:.1f}MB", fs=32))
o.append(bar(330, yy + 140, W, 100, RED, 1, label_="base64", value=f"{text_b / 1e6:.1f}MB", fs=32))
o.append(note_box(96, yy + 310, 1728, "받는 쪽은 " + b("요청을 통째로 메모리에 올려", RED) + " 글자를 다 읽고 다시 사진으로 돌려야 해요. 아주 작은 것에만 써요.", RED, 2, 36))
d.save("base64", o, f"base64는 바이트를 글자 64가지로 바꿔 적는 방법이에요. 바이트 세 개를 글자 네 개로 적어서 3분의 1이 늘어요. {photo_b / 1e6:.1f}MB짜리 사진이 {text_b / 1e6:.1f}MB가 됐어요. 게다가 JSON은 끝까지 다 받아야 읽을 수 있어서, 큰 파일을 여러 명이 보내면 메모리가 금방 차요. 그림을 글자로 바꿔 보내는 방식은 LLM API에 사진을 보낼 때도 만나요. 그쪽은 한 장씩 보내는 도구라 이렇게 정해 둔 거예요. 우리는 파일을 보내는 원래 방법을 써요." + REALN)

o = d.page("form", P1, "파일은 폼(form)에 담아 바이트 그대로 보내요")
fr = out("form").split("\n")
bd = re.search(r"boundary=(\w+)", fr[0])[1]
short_ = lambda l: l.replace(bd, bd[:8] + "…")
t1 = T(96, 200, 1130, [("out", short_(l)) for l in fr], 29, "작은 글자 파일을 보내는 요청의 속", lh=1.6)
o.append(t1.html())
o += [t1.box(1, 0, "multipart/form-data", CLI), t1.under(2, t1.find("Content-Disposition"), 'filename="note.txt"', OR), t1.under(2, t1.find("Content-Type: text/plain"), "text/plain", OR), t1.box(3, t1.find("hello shop"), "hello shop", SRV)]
o.append(note_box(1280, 210, 544, b("여러 칸짜리 봉투", CLI) + "예요. 금 하나로 칸을 나누고, 칸마다 이름표를 붙여요.", CLI, 1, 32))
o.append(note_box(1280, 420, 544, b("파일 이름과 종류", OR) + "도 적혀 있어요. 보낸 쪽이 적은 글자예요.", OR, 2, 32))
o.append(note_box(1280, 590, 544, b("내용은 그대로", SRV) + "예요. 바꾸지 않아서 커지지 않아요.", SRV, 3, 32))
o.append(caption(850, "브라우저에서 파일을 고르고 보내기를 눌러도 이 모양이에요", 4, size=38))
d.save("form", o, "요청 본문을 보내는 모양이 JSON 말고도 있어요. 파일은 multipart/form-data라는 모양으로 보내요. boundary는 칸을 나누는 금이에요. 내용에 안 나올 긴 글자로 정해요. 화면에서는 길어서 줄였어요. 칸마다 이름, 파일 이름, 종류를 적고 빈 줄 다음에 내용을 바이트 그대로 넣어요. 13강에서 로그인할 때 쓴 폼은 글자만 담는 폼이었어요. 여기서 꼭 기억할 것은 filename과 Content-Type을 보낸 쪽이 적는다는 점이에요. 2파트에서 이 이야기를 이어요." + REALN)

o = d.page("first", P1, "UploadFile로 받으면 다섯 줄이에요")
c1 = C(96, 190, 1230, part_of(CODE["v/first"], '@router.post'), "photos.py", 26, lh=2.3)
o.append(c1.html())
sp, last_ = lspots(c1, [("def upload_photo", 1, CLI), ("with open", 2, OR), ("return {", 1, SRV)])
o += sp
o.append(note_box(1380, 210, 444, m("file: UploadFile", CLI) + "<br>폼에서 이름이 file인 칸을 받아요", CLI, 1, 30))
o.append(note_box(1380, 340, 444, m("file.file", OR) + "이 진짜 내용이에요. 조금씩 읽어 옮겨서 메모리를 안 채워요", OR, 2, 30))
o.append(note_box(1380, 520, 444, "이름, 종류, 크기가 따라와요", SRV, 3, 30))
t1 = T(96, max(c1.top + c1.h, 590) + 36, 1728, trow("first", 0) + trow("first", 1)[1:], 26, "관리자가 사진 올리기", fade(last_))
o.append(t1.html())
o.append(t1.box(last_ + 1, None, '"size":' + str(photo_b), SRV))
o.append(why("bytes로 받으면 파일을 통째로 메모리에 올려요. UploadFile은 1MB가 넘으면 디스크에 두고 읽게 해 줘요.", last_ + 2))
d.save("first", o, "photos.py를 새로 만들어요. UploadFile이라고 적으면 FastAPI가 폼에서 그 이름의 칸을 찾아 줘요. file.filename은 이름, file.content_type은 종류, file.size는 크기, file.file은 열린 파일이에요. shutil.copyfileobj는 열린 파일을 조금씩 읽어 다른 파일로 옮겨요. 관리자만 올리게 13강의 get_admin을 붙여요. main.py에는 import photos와 include_router 한 줄을 더해요. curl에서는 -F가 폼으로 보내라는 뜻이고 @ 뒤가 파일 경로예요. /docs를 열면 파일 고르기 단추도 생겨요. 잘 되지만 이대로 열어 두면 안 돼요. 다음 파트에서 부숴 봐요." + TOKN + REALN)

# ================================================================ part 2
o = d.page("evil", P2, "파일 이름에 ../를 적어 보내면 폴더 밖에 저장돼요")
t1 = T(96, 196, 1728, trow("evil", 0) + [("cmd", "cat hello.txt"), ("err", out("evil", 2))], 27, "이름을 바꿔 보내기")
o.append(t1.html())
o += [t1.box(1, 0, "filename=../hello.txt", RED), t1.box(2, t1.find(out("evil", 2)), out("evil", 2), RED)]
yy = t1.top + t1.h + 50
for k, (n, c_, x_) in enumerate((("shop-api/", INK, 0), ("main.py", SUB, 1), ("hello.txt", RED, 1), ("files/", INK, 1), ("pen.jpg", SRV, 2))):
    o.append(say(130 + x_ * 60, yy + k * 62, n, c_, 34, order=2 if n == "hello.txt" else None, mono=True))
o.append(say(480, yy + 124, "← 여기 생겼어요. files 폴더 밖이에요", RED, 32, order=2))
o.append(note_box(1130, yy + 6, 694, "연습에서는 글자 파일이지만 " + b("../main.py", RED) + "라고 적으면 서버 코드가 남이 보낸 것으로 바뀌어요.", RED, 3, 34))
o.append(note_box(1130, yy + 200, 694, m("file.filename") + "은 " + b("보낸 사람이 적은 글자", OR) + "예요. 저장할 이름으로 쓰지 않아요.", OR, 4, 34))
d.save("evil", o, "앞 장의 코드는 보낸 사람이 적은 파일 이름을 그대로 경로에 붙였어요. ../은 한 칸 위 폴더라는 뜻이라, files 폴더를 벗어나 shop-api 바로 아래에 파일이 생겼어요. main.py나 .env를 이름으로 적으면 우리 파일을 덮어써요. 이런 공격을 경로 조작이라고 불러요. 따라 할 때는 꼭 hello.txt로만 해요. 다른 이름을 적으면 내 코드가 정말 지워져요. 확인한 다음 hello.txt는 지워요. 이름을 고쳐 쓰는 것보다 새로 짓는 편이 확실해요." + TOKN + REALN, part=("p2", "보낸 사람이 적은 말은 믿지 않아요"))

o = d.page("note", P2, "글자 파일도 image/png라고 적혀서 와요")
t1 = T(96, 200, 1728, trow("note"), 30, "note.png는 글자가 든 파일이에요")
o.append(t1.html())
o.append(t1.box(1, 1, '"type":"image/png"', RED))
yy = t1.top + t1.h + 60
o.append(table(96, yy, 1728, [("보고 싶은 것", 460), ("누가 적었나요", 560), ("믿어도 되나요", 708)],
               [["파일 이름 note.png", "보낸 사람", "안 돼요. 마음대로 바꿔요"], ["종류 image/png", "보낸 사람의 브라우저나 curl", "안 돼요. 이름만 보고 적어요"], ["내용의 바이트", "파일 자신", "열어 보면 알아요"]], 34, 110, attrs=STAGGER(2, 100), colors={(0, 2): RED, (1, 2): RED, (2, 2): SRV}))
o.append(caption(yy + 500, "확장자나 종류로 거르는 코드는 막는 것처럼 보일 뿐이에요", 3, size=38))
d.save("note", o, "note.png는 메모장으로 쓴 글자 파일이에요. 이름만 png예요. 그런데 서버가 받은 종류는 image/png예요. curl이 확장자를 보고 적었기 때문이에요. 브라우저도 보통 확장자를 봐요. 그래서 content_type이 image로 시작하는지 보는 코드는 아무것도 못 막아요. 보낸 사람이 직접 적을 수도 있어요. 믿을 수 있는 것은 파일의 내용뿐이에요." + TOKN + REALN)

o = d.page("bytes", P2, "진짜 사진은 첫 바이트가 정해져 있어요")
t1 = T(96, 200, 1728, [("cmd", "uv run look.py")] + [("out", l) for l in out("bytes").split("\n")], 32, "앞의 열두 바이트만 찍어 보기", lh=1.7)
o.append(t1.html())
o += [t1.box(1, 1, r"\xff\xd8\xff", SRV), t1.box(1, 2, r"\x89PNG", SRV), t1.box(2, 3, out("bytes").split("\n")[2].split("b'")[1][:12], RED)]
yy = t1.top + t1.h + 60
for k, (n, s_, c_) in enumerate((("JPEG", "ff d8 ff로 시작", SRV), ("PNG", "89 뒤에 PNG 글자", SRV), ("note.png", "그냥 글자. 사진이 아니에요", RED))):
    o.append(card(96 + k * 586, yy, 556, 190, c_, n, s_, 1 if k < 2 else 2, 40, 32))
o.append(caption(yy + 260, "이런 검사는 직접 만들지 않아요. " + m("Pillow", RC) + "가 열어 보고 알려 줘요", 3, size=40))
d.save("bytes", o, "파일의 앞부분에는 어떤 파일인지 알려 주는 표시가 있어요. JPEG는 ff d8 ff, PNG는 89 다음에 PNG라는 글자예요. 확장자가 없어도 프로그램이 파일을 알아보는 까닭이에요. note.png는 한글을 저장한 바이트로 시작해요. 앞의 몇 바이트만 맞춘 가짜도 만들 수 있으니, 끝까지 풀어 봐야 진짜인지 알아요. Pillow는 파이썬에서 가장 많이 쓰는 사진 라이브러리예요. uv add pillow로 더해요." + REALN)

o = d.page("open", P2, "Pillow로 열어 보고, 안 열리면 400으로 답해요")
c1 = C(96, 190, 1240, part_of(END, "def make_small(file):"), "photos.py", 26, lh=1.6)
o.append(c1.html())
sp, last_ = lspots(c1, [("photo = Image.open", 1, SRV), ("photo = ImageOps", 1, OR), ("except (OSError", 2, RED)])
o += sp
o.append(note_box(1390, 210, 434, m("formats=KINDS", SRV) + "<br>JPEG, PNG, WebP로만 열어 봐요", SRV, 1, 30))
o.append(note_box(1390, 380, 434, "여기서 " + b("끝까지", OR) + " 풀어 봐요. 반쪽짜리도 걸려요", OR, 2, 30))
o.append(note_box(1390, 550, 434, "깨진 모양에 따라 오류 이름이 달라서 셋을 함께 잡아요", RED, 3, 30))
t1 = T(96, c1.top + c1.h + 24, 1728, trow("refused", 0, "err") + trow("refused", 2, "err"), 25, "글자 파일과 반만 남은 사진", fade(last_))
o.append(t1.html())
o.append(why("받을 종류를 적어 두면, 안 쓰는 수십 가지 형식의 버그까지 떠안지 않아요.", last_ + 1))
d.save("open", o, "make_small은 파일을 받아 작은 사진으로 돌려주는 함수예요. 오늘은 위에서부터 나눠 봐요. Image.open은 앞부분만 읽고 어떤 사진인지 알아내요. formats로 세 가지만 받아요. Pillow가 여는 형식은 수십 가지라, 안 쓰는 것까지 열어 줄 까닭이 없어요. 사진의 내용은 다음 줄의 exif_transpose에서 처음 풀려요. 그래서 중간에 끊긴 사진은 여기서 OSError가 나요. 깨진 파일 6,000개를 만들어 넣어 보니 OSError, SyntaxError, ValueError 세 가지와 너무 크다는 오류가 나왔어요. 화소 수를 보는 줄은 3파트에서, 나머지는 4파트에서 설명해요." + TOKN + REALN)

o = d.page("name", P2, "저장할 이름은 서버가 새로 지어요")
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
o.append(note_box(1470, yy + 4, 354, "겹치지 않는 " + b("긴 이름", SRV) + "을 새로 지어요. 같은 이름의 사진 둘도 서로 덮지 않아요.", SRV, 2, 30))
o.append(caption(yy + 440, "원래 이름을 보여 줘야 하면 경로가 아니라 표의 칸에 글자로 적어 둬요", 3, size=36))
d.save("name", o, "uuid4는 겹칠 걱정이 없는 긴 이름을 무작위로 만들어 줘요. 10강의 멱등 키에서 써 봤어요. hex는 줄표 없이 영문 소문자와 숫자만 남겨요. 윈도우, 맥, 리눅스, 주소창 어디서도 문제없는 글자예요. 보낸 이름이 무엇이든 저장하는 이름에는 한 글자도 안 들어가요. 맨 위의 긴 이름은 실제로 저장된 이름이고, 아래 셋은 설명용이에요. 짐작할 수 없는 이름이지만 비밀은 아니에요. 아무나 보면 안 되는 파일이라면 보여 줄 때 권한을 확인해야 해요.")

# ================================================================ part 3
o = d.page("big", P3, "로그인도 안 한 사람이 보낸 300MB를 끝까지 받았어요")
SENT = [("cmd", "curl … -F file=@samples/big.bin localhost:8000/products/1/photos"), ("out", out("big_before"))]
t1 = T(96, 200, 1728, SENT, 31, "토큰 없이 300MB 보내기")
o.append(t1.html())
o += [t1.box(1, 1, "401", SRV), t1.box(2, 1, "300000211바이트", RED)]
yy = t1.top + t1.h + 70
ST = [("요청 받기", "300MB를 끝까지", RED), ("폼 풀기", "칸을 나눠 디스크에", RED), ("Depends", "토큰 확인", SRV), ("401", "여기서 거절", SRV)]
for k, (a_, b_, c_) in enumerate(ST):
    x = 96 + k * 446
    o.append(nbox(x, yy, 390, 140, a_, c_, b_, 3, fs=34, mono=False))
    if k < 3:
        o.append(arrow(x + 396, yy + 70, x + 440, yy + 70, SUB, 3, 5, 16))
o.append(note_box(96, yy + 200, 1728, "로그인 확인은 " + b("본문을 다 받은 다음", RED) + "에 해요. 거절할 요청인데도 인터넷과 디스크를 다 써 버려요.", RED, 4, 37))
o.append(caption(yy + 320, "거절은 했으니 안전하다고 생각하기 쉬워요. 열 명이 보내면 3GB예요", 5, size=38))
d.save("big", o, "big.bin은 300MB짜리 빈 파일이에요. 토큰 없이 보내면 401이 나와요. 그런데 curl이 알려 준 보낸 양이 300MB예요. FastAPI는 함수에 넣을 값을 모두 준비한 다음 의존성을 돌리는데, 폼은 본문을 끝까지 받아야 풀 수 있어요. 그래서 로그인 확인보다 받기가 먼저예요. 받는 동안 임시 파일로 디스크도 써요. 요청이 끝나면 지워지지만, 여럿이 한꺼번에 보내면 디스크가 차요. 내 컴퓨터 안에서 보내서 1초도 안 걸렸어요. 진짜 인터넷이면 그동안 연결도 붙잡혀요." + REALN + TIMEN, part=("p3", "너무 큰 것은 일찍 막아요"))

o = d.page("limit", P3, "max_body_size를 적으면 받기 전에 413으로 막아요")
c1 = C(96, 196, 1100, part_of(CODE["s215/main.py"], "app = FastAPI("), "main.py", 32, lh=1.7)
o.append(c1.html())
o.append(c1.box(1, c1.find("max_body_size"), "max_body_size=10 * 1024 * 1024", SRV))
o.append(note_box(1250, 214, 574, b("10MB", SRV) + "가 넘는 요청은 어느 주소로 오든 거절해요. 휴대폰 사진은 보통 2~8MB예요.", SRV, 1, 34))
t1 = T(96, c1.top + c1.h + 36, 1728, [("cmd", SENT[0][1]), ("ok", out("big_after"))], 31, "서버를 다시 켜고 같은 300MB", fade(2))
o.append(t1.html())
o += [t1.box(3, 1, "413", SRV), t1.box(3, 1, "보낸 양 0바이트", SRV)]
yy = t1.top + t1.h + 60
o += [big(96, yy, 560, "300", "MB", "전에 받은 양", RED, 3, 110), big(760, yy, 560, "0", "바이트", "이제 받은 양", SRV, 3, 110)]
o.append(note_box(1290, yy + 6, 534, "길이를 " + b("먼저 적어 보내니까", OR) + " 한 바이트도 안 받고 거절해요. 길이를 안 적으면 10MB까지만 받고 끊어요.", OR, 4, 31))
o.append(why("nginx를 앞에 두면 거기서도 막지만, 앱을 바로 켜는 날도 있어서 앱에도 적어요.", 5))
d.save("limit", o, "FastAPI를 만들 때 max_body_size를 적으면 본문이 그보다 큰 요청을 413으로 막아요. 413은 내용이 너무 크다는 상태 코드예요. curl은 큰 파일을 보낼 때 길이를 먼저 알리고 받아 주겠느냐고 물어봐요. 서버가 바로 거절하니 한 바이트도 안 보냈어요. 먼저 묻지 않는 프로그램은 조금 보낸 다음에 멈춰요. 길이를 숨기고 조금씩 보내는 요청도 있어요. 그때는 받으면서 세다가 10MB를 넘는 순간 끊어요. 숫자는 받을 파일에 맞춰요. 10 곱하기 1024 곱하기 1024가 10MB예요. 주소마다 다르게 하고 싶으면 router.post 안에도 같은 이름으로 적을 수 있어요." + REALN + TIMEN)

o = d.page("memory", P3, "bytes로 받으면 300MB가 메모리에 올라가요")
a0, a1 = MEM["in-memory"]; u0, u1 = MEM["on-disk"]
top_ = max(a1, u1)
for k, (n, code_, v_, base_, c_, s_) in enumerate((("bytes", "file: bytes = File()", a1, a0, RED, "파일을 통째로 메모리에 올려요"), ("UploadFile", "file: UploadFile", u1, u0, SRV, "1MB가 넘으면 디스크에 두고 조금씩 읽어요"))):
    y = 210 + k * 290
    o.append(say(96, y, code_, c_, 36, order=k + 1, mono=True))
    o.append(bar(96, y + 70, 1300 * v_ / top_, 104, c_, k + 1, value=f"{v_}MB", fs=36))
    o.append(say(96, y + 188, s_, INK, 32, order=k + 1, weight=400))
o.append(note_box(96, 800, 1728, "서버는 켜기만 해도 " + b(f"{u0}MB", OR) + "를 써요. UploadFile은 여기서 거의 안 늘어요. 메모리가 작은 서버일수록 차이가 커요.", OR, 3, 36))
d.save("memory", o, f"300MB 파일을 두 방법으로 받고 서버가 가장 많이 쓴 메모리를 쟀어요. bytes라고 적으면 {a1}MB까지 올라가요. UploadFile은 {u1}MB로, 막 켰을 때와 같아요. 받은 내용이 1MB를 넘으면 임시 파일로 옮겨 두고, 우리가 읽을 때 조금씩 꺼내 주기 때문이에요. 작은 설정 파일처럼 몇 KB짜리만 온다면 bytes도 괜찮아요. 크기를 막기 전에 잰 값이에요. 메모리는 컴퓨터마다 달라요." + REALN)

o = d.page("pixels", P3, "17KB짜리 파일을 열면 432MB가 돼요")
t1 = T(96, 196, 1728, [("cmd", "uv run look.py")] + [("out", l) for l in out("wide").split("\n") if "화소" in l or "MB" in l], 32, "wide.png를 열어 보기")
o.append(t1.html())
o.append(t1.box(1, 1, "144,000,000화소", RED))
yy = t1.top + t1.h + 60
o.append(f'<div style="position:absolute;left:150px;top:{yy + 150}px;width:14px;height:14px;background:{OR};border-radius:3px"></div>')
o.append(say(96, yy + 180, "파일 17KB", OR, 32))
o.append(arrow(330, yy + 157, 560, yy + 157, SUB, 2, 6, 20)); o.append(say(372, yy + 88, "풀면", SUB, 32, order=2))
o.append(f'<div{WIPE(2)} style="position:absolute;left:590px;top:{yy}px;width:330px;height:330px;background:{RED};border-radius:12px"></div>')
o.append(say(620, yy + 118, "12000 × 12000<br>432MB", "#FFFFFF", 36, order=2))
o.append(note_box(990, yy, 834, "한 가지 색뿐인 사진은 아주 작게 줄어요. 파일 크기로는 " + b("10MB 제한", OR) + "을 가볍게 지나가요.", OR, 3, 34))
o.append(note_box(990, yy + 170, 834, "사진을 다루려면 화소마다 색 세 칸을 펴야 해요. " + b("화소 수", RED) + "도 따로 막아요.", RED, 3, 34))
o.append(caption(yy + 400, "압축을 풀면 터지는 파일이라 압축 폭탄이라고 불러요", 4, size=38))
d.save("pixels", o, f"wide.png는 검은색 한 가지로 채운 사진이에요. 파일은 17KB인데 가로세로가 12,000이라 1억 4,400만 화소예요. 화소 하나에 빨강, 초록, 파랑 1바이트씩 세 바이트라 펴면 432MB예요. 실제로 색까지 풀어 보니 파이썬이 메모리를 {FACTS['wide_mb']}MB까지 썼어요. 이런 파일 몇 개면 작은 서버는 꺼져요. Pillow도 9천만 화소쯤부터 경고를 찍고, 1억 8천만 화소가 넘으면 아예 안 열어요. 화면에서는 그 경고 줄을 뺐어요. 압축 파일에도 같은 공격이 있어요." + REALN)

o = d.page("maxpix", P3, "열자마자 화소 수부터 봐요")
c1 = C(96, 196, 1200, "MAX_PIXELS = 50_000_000", "photos.py", 34)
o.append(c1.html())
c2 = C(96, c1.top + c1.h + 24, 1200, part_of(END, "def make_small(file):", "        photo = ImageOps"), "photos.py", 29, lh=1.65)
o.append(c2.html())
o.append(c2.band(1, c2.find("if photo.width"), c2.find("raise Image"), RED))
o.append(note_box(1350, 210, 474, "휴대폰 사진은 보통 " + b("1,200만 화소", OR) + "예요. 5천만이면 넉넉해요.", OR, 1, 33))
o.append(note_box(1350, c2.top + 60, 474, m("Image.open", SRV) + "은 크기만 읽고 멈춰요. 아직 432MB를 펴기 전이라 " + b("여기서 막으면 싸요", SRV) + ".", SRV, 2, 33))
t1 = T(96, c2.top + c2.h + 36, 1728, trow("refused", 1, "err"), 29, "wide.png 올리기", fade(3))
o.append(t1.html())
o.append(t1.box(3, 1, "사진은 5천만 화소까지 올릴 수 있어요", RED))
o.append(why("Pillow의 오류를 그대로 빌려 던지면, Pillow가 스스로 막은 것과 한자리에서 처리돼요.", 4))
d.save("maxpix", o, "make_small의 앞부분이에요. Image.open은 파일의 머리말만 읽어서 가로와 세로를 알아내요. 화소는 아직 펴지 않았어요. 그래서 바로 다음 줄에서 곱해 보고 막으면 메모리를 거의 안 써요. 숫자는 받을 사진에 맞춰요. 휴대폰은 보통 1,200만 화소로 저장해요. 고화질 설정으로 찍은 큰 사진까지 받으려면 화소 수와 10MB 제한을 함께 올려요. DecompressionBombError는 Pillow가 너무 큰 사진에서 스스로 내는 오류예요. 우리도 같은 오류를 내면 아래의 except 한 곳에서 400으로 바꿀 수 있어요." + TOKN + REALN)

# ================================================================ part 4
o = d.page("lying", P4, "휴대폰은 사진을 눕혀 저장하고 방향을 따로 적어요")
o.append(pic("lying", 96, 200, 620))
o.append(say(96, 690, "저장된 모양 4000 × 3000", INK, 32))
o.append(arrow(750, 430, 1000, 430, SRV, 2, 7, 24))
o.append(say(745, 340, "exif_transpose", SRV, 30, order=2, mono=True))
o.append(pic("upright", 1040, 200, 366, 2))
o.append(say(1040, 700, "바로 세운 모양", INK, 32, order=2))
o.append(note_box(1460, 210, 364, "사진 속에 " + b("방향 6", OR) + "이라고 적혀 있어요. 오른쪽으로 90도 돌려서 보라는 뜻이에요.", OR, 1, 31))
o.append(note_box(1460, 460, 364, "이 글자를 모르는 프로그램에서는 누워 보여요.", RED, 1, 31))
o.append(caption(820, b("저장하기 전에", SRV) + " 세워요. 방향 번호가 사라진 뒤에는 어느 쪽이 위인지 몰라요", 3, size=37))
d.save("lying", o, "휴대폰을 세워 찍어도 센서는 누운 모양으로 저장하고, 사진 속에 방향 번호를 적어 둬요. 이렇게 사진에 딸린 정보를 EXIF라고 불러요. 찍은 날짜, 카메라 이름, 방향이 여기 있어요. 휴대폰이나 브라우저는 이 번호를 보고 돌려서 보여 줘요. 그런데 사진을 작게 다시 저장하면 이 정보가 빠져서, 누운 채로 남아요. 상품 사진이 옆으로 누워 보인다는 신고가 대개 이거예요. exif_transpose는 번호를 읽고 정말로 돌려 줘요. 왼쪽과 오른쪽은 실습에 쓰는 사진과 우리 코드가 만든 결과예요." + REALN, part=("p4", "작고 바로 선 사진으로 저장해요"))

o = d.page("gps", P4, "사진 속에는 찍은 곳도 적혀 있어요")
el = out("exif").split("\n")
t1 = T(96, 200, 1728, [("cmd", "uv run look.py")] + [("out", l) for l in el], 31, "pen.jpg와 새로 저장한 small.webp", lh=1.7)
o.append(t1.html())
g = el[1]
o += [t1.box(1, 2, g, RED), t1.box(2, 3, "남은 정보 {}", SRV)]
yy = t1.top + t1.h + 60
o.append(note_box(96, yy, 830, "북위 37도 34분, 동경 126도 58분. " + b("서울 한가운데", RED) + "예요. 집에서 찍은 사진이면 집 자리가 나와요.", RED, 1, 36))
o.append(note_box(990, yy, 834, "우리 서버가 " + b("새로 저장한 사진", SRV) + "에는 이 정보가 없어요. 원본을 그대로 내주지 않는 까닭이에요.", SRV, 2, 36))
o.append(caption(yy + 230, "고객이 올린 사진을 다른 사람에게 보여 주는 서비스라면 꼭 확인해요", 3, size=38))
d.save("gps", o, "휴대폰은 위치를 켜 두면 찍은 곳의 위도와 경도도 사진 속에 적어요. 연습용 사진에는 서울 시청 근처를 넣어 뒀어요. 중고 거래나 후기 사진을 원본 그대로 보여 주면, 받은 사람이 올린 사람의 집을 알 수 있어요. 큰 서비스들은 올릴 때 지워요. Pillow로 WebP를 새로 저장하면 따로 넘기지 않는 한 이 정보가 빠져요. 저장하는 형식에 따라 다를 수 있으니 테스트로 확인해 둬요. 6파트의 테스트에 있어요." + REALN)

o = d.page("small", P4, f"상품 목록에 쓸 크기로 줄이면 {photo_b / 1e6:.1f}MB가 {small_b / 1e3:.0f}KB예요")
c1 = C(96, 196, 1140, "photo = ImageOps.exif_transpose(photo)\nphoto.thumbnail((1200, 1200))\nphoto.save(BOX / name)", "photos.py · 차례만 모았어요", 34, lh=1.8)
o.append(c1.html())
o += [c1.box(1, 1, "(1200, 1200)", OR), c1.under(2, 2, "name", SRV)]
o.append(note_box(1290, 206, 534, m("thumbnail", OR) + "은 긴 쪽을 1200에 맞추고 비율을 지켜요. 작은 사진은 그대로 둬요.", OR, 1, 32))
o.append(note_box(1290, 400, 534, "이름이 " + m(".webp", SRV) + "로 끝나면 WebP로 저장해요.", SRV, 2, 32))
yy = c1.top + c1.h + 90
o.append(bar(330, yy, 1300, 100, RED, 3, label_="원본 JPEG", value=f"{photo_b / 1e6:.1f}MB", fs=34))
o.append(bar(330, yy + 140, 1300 * small_b / photo_b, 100, SRV, 3, label_="줄인 WebP", value=f"{small_b / 1e3:.0f}KB", fs=34))
o.append(caption(yy + 320, f"상품 30개를 열 때 {photo_b * 30 / 1e6:.0f}MB 받던 것이 {small_b * 30 / 1e6:.0f}MB가 돼요", 4, size=40))
d.save("small", o, f"thumbnail은 정한 크기 안에 들어쇼핑몰 줄여요. 비율은 그대로예요. 4000 곱하기 3000 사진이 바로 선 다음 900 곱하기 1200이 돼요. 1200은 상품 목록에서 크게 눌러 봐도 흐리지 않을 만큼이에요. save는 파일 이름의 끝을 보고 형식을 골라요. WebP는 요즘 브라우저가 모두 보여 주고 같은 화질에서 JPEG보다 작아요. {photo_b / 1e6:.1f}MB가 {small_b / 1e3:.0f}KB가 됐어요. 연습용 사진은 그림이라 실제 사진과 줄어드는 비율이 달라요." + REALN)

o = d.page("kinds", P4, "아이폰 사진은 HEIC로 올 때가 있어요")
o.append(table(96, 196, 1728, [("보낸 파일", 300), ("우리 서버", 620), ("어떻게 하나요", 808)],
               [["JPEG, PNG", "받아요", "휴대폰과 화면 캡처가 대부분 이 둘이에요"], ["WebP", "받아요", "웹에서 저장한 그림이에요"], ["HEIC", "400. Pillow가 못 열어요", "아이폰 설정의 카메라 포맷에서 호환성 우선으로 바꿔요"],
                ["GIF", "400. 목록에 없어요", "움직이는 그림은 첫 장만 남아서 뺐어요"], ["SVG", "400. 사진이 아니라 코드예요", "안에 스크립트를 넣을 수 있어요. 고객 것은 받지 않아요"]], 31, 116, attrs=STAGGER(1, 100),
               colors={(0, 1): SRV, (1, 1): SRV, (2, 1): RED, (3, 1): RED, (4, 1): RED}))
o.append(note_box(96, 920, 1728, "화면에서 " + m('accept="image/jpeg"', OR) + "로 파일을 고르게 하면 아이폰이 JPEG로 바꿔 보내 주기도 해요.", OR, 2, 32))
d.save("kinds", o, "아이폰은 처음 설정이 HEIC라는 형식이에요. Pillow에는 HEIC를 여는 기능이 없어서 우리 서버는 400으로 답해요. 메시지에 받을 수 있는 형식을 적어 둔 까닭이에요. 꼭 받아야 하면 HEIC를 열게 해 주는 패키지를 따로 더해요. 아이폰에서 웹 페이지로 올릴 때는 JPEG로 바꿔 보내 주는 일이 많은데, 기기와 브라우저마다 달라서 저도 확인하지 못했어요. SVG는 글자로 그린 그림이라 스크립트가 들어갈 수 있어요. 고객이 올린 SVG를 그대로 보여 주면 다른 고객의 브라우저에서 실행돼요.")

# ================================================================ part 5
o = d.page("places", P5, "사진은 폴더에 두고, 표에는 이름만 적어요")
o.append(nbox(96, 240, 420, 130, "사진 업로드", SRV, "쇼핑몰 API", fs=32, mono=False))
o.append(cyl(760, 200, 460, 210, "photos 표", DB, "id, product_id, name", rise(1)))
o.append(arrow(530, 300, 744, 300, DB, 1, 5, 18)); o.append(label(637, 262, "이름", DB, 1, 28, mono=False))
o.append(f'<div{rise(2)} style="position:absolute;left:760px;top:480px;width:460px;height:210px;box-sizing:border-box;border:4px solid {OR};border-radius:14px;background:#FFFFFF;padding:22px 28px">'
         + p(f"font-family:{MONO};font-size:32px;font-weight:700;color:{OR}", "files/") + p(f"font-family:{MONO};font-size:25px;line-height:1.7;color:{SUB}", fname[:18] + "….webp<br>4e90….webp") + "</div>")
o.append(arrow(310, 385, 744, 585, OR, 2, 5, 18)); o.append(label(480, 510, "파일", OR, 2, 28, mono=False))
o.append(note_box(1290, 210, 534, b("어느 상품의 사진인지", DB) + "는 표가 알아요. 찾고 세고 지우기 쉬워요.", DB, 1, 33))
o.append(note_box(1290, 490, 534, b("큰 덩어리", OR) + "는 폴더가 맡아요. 백업도 조회도 가벼워져요.", OR, 2, 33))
o.append(note_box(96, 770, 1728, "사진을 표에 통째로 넣을 수도 있어요. 그러면 목록을 열거나 백업할 때마다 사진까지 끌려다녀서, 보통 이렇게 나눠요.", SUB, 3, 34))
o.append(caption(890, "대신 두 곳이 어긋날 수 있어요. 이 파트의 나머지가 그 이야기예요", 4, size=38))
d.save("places", o, "PostgreSQL에도 바이트를 담는 칸이 있어서 사진을 표에 넣을 수 있어요. 하지만 사진 만 장이면 표가 몇 GB가 되고, 백업과 복사가 모두 느려져요. 그래서 파일은 폴더에, 표에는 파일 이름과 어느 상품의 사진인지만 적어요. 클라우드에서는 폴더 자리에 S3나 Cloud Storage가 들어가요. 표에 이름만 적어 두면 그때도 표는 그대로예요. 나눠 두면 편한 대신, 하나만 저장되고 하나는 실패하는 일이 생겨요. 그럴 때 무엇이 남는지 이어서 봐요.", part=("p5", "파일은 폴더에, 표에는 이름"))

o = d.page("sql", P5, "photos.sql로 표를 하나 더해요")
c1 = C(96, 196, 1180, CODE["s215/photos.sql"], "photos.sql", 29, lh=1.65)
o.append(c1.html())
sp, last_ = lspots(c1, [("product_id integer", 1, DB), ("name text", 1, OR), ("CREATE INDEX", 1, SRV)])
o += sp
o.append(note_box(1330, 200, 494, m("REFERENCES products", DB) + "<br>없는 상품의 사진은 못 넣어요. 상품을 지우면 이 줄도 지워져요", DB, 1, 31))
o.append(note_box(1330, 390, 494, m("UNIQUE", OR) + "<br>같은 이름이 두 번 안 들어가요", OR, 2, 31))
o.append(note_box(1330, 530, 494, "20강에서 배운 " + b("두 칸 인덱스", SRV) + "예요. 상품의 사진을 순서대로 찾아요", SRV, 3, 31))
t1 = T(96, max(c1.top + c1.h, 670) + 30, 1728, [("cmd", SC["table"][0]["cmd"]), ("out", "CREATE TABLE"), ("out", "CREATE INDEX")], 30, "다른 터미널", fade(last_))
o.append(t1.html())
o.append(why("shop.sql을 다시 돌리면 주문이 지워져요. 새 표는 새 파일로 더해서 있던 것을 그대로 둬요.", last_ + 1))
d.save("sql", o, "표를 하나 더해요. product_id는 products 표를 가리켜요. ON DELETE CASCADE는 상품을 지울 때 그 상품의 사진 줄도 함께 지우라는 뜻이에요. 주문은 지난 기록이라 상품을 못 지우게 막았지만, 사진은 상품이 없으면 쓸모가 없어서 함께 지워요. shop_test에도 똑같이 넣어야 테스트가 돌아요. 이제 shop.sql을 다시 돌리려면 photos 표를 먼저 지워야 해요. 그냥 돌리면 주문과 회원은 지워지는데 products만 막혀서, 상품이 두 벌이 돼요. 표를 고칠 일이 잦아지면 14강의 Alembic 같은 도구를 써요." + REALN)

o = d.page("leftover", P5, "없는 상품에 올렸더니 파일만 남았어요")
c1 = C(96, 190, 1240, part_of(CODE["v/leftover"], "def upload_photo"), "photos.py · 처음 쓴 순서", 25, lh=1.6)
o.append(c1.html())
o += [c1.box(1, c1.find("photo.save"), "photo.save(BOX / name)", OR), c1.under(2, c1.find("return conn"), "conn.execute", RED)]
o.append(note_box(1390, 206, 434, b("파일을 먼저", OR) + " 저장하고", OR, 1, 33))
o.append(note_box(1390, 300, 434, "표에 적으려는데 " + b("999번 상품이 없어서", RED) + " 실패해요", RED, 2, 33))
t1 = T(96, c1.top + c1.h + 34, 1728, [("cmd", cut(SC["leftover"][0]["cmd"])), ("err", out("leftover", 0)), ("cmd", "ls files"), ("err", out("leftover", 1))], 28, "999번 상품에 올리기", fade(2))
o.append(t1.html())
o.append(t1.box(3, 3, out("leftover", 1), RED))
yy = t1.top + t1.h + 40
o.append(note_box(96, yy, 1728, "표는 스스로 되돌리지만 " + b("폴더는 되돌리지 못해요", RED) + ". 아무도 가리키지 않는 파일이 조용히 쌓여요.", RED, 4, 36))
d.save("leftover", o, "처음에는 이렇게 쓰기 쉬워요. 사진을 작게 만들어 저장하고, 그다음 표에 적어요. 999번 상품은 없으니 표에 적는 데서 외래 키 오류가 나요. 19강에서 만든 대로 고객에게는 문의 번호가 적힌 500이 가요. 8강에서 본 것처럼 데이터베이스는 실패하면 없던 일로 되돌려요. 그런데 폴더에 저장한 파일은 그대로 남아요. 표에 없으니 화면에도 안 보이고, 지울 방법도 없어요. 디스크만 차요." + TOKN + REALN)

o = d.page("order", P5, "표에 먼저 적고, 파일을 나중에 저장해요")
c1 = C(96, 190, 1240, part_of(END, "def upload_photo"), "photos.py", 26, lh=1.95)
o.append(c1.html())
sp, last_ = lspots(c1, [("photo = make_small", 1, OR), ("    try:", 4, DB), ("photo.save", 1, SRV)])
o += sp
o.append(note_box(1390, 206, 434, b("1. 사진부터 확인", OR) + "<br>사진이 아니면 아무것도 안 남아요", OR, 1, 30))
o.append(note_box(1390, 370, 434, b("2. 표에 적기", DB) + "<br>상품이 없으면 404로 답하고 끝나요", DB, 2, 30))
o.append(note_box(1390, 534, 434, b("3. 파일 저장", SRV) + "<br>여기서 실패하면 표의 줄도 되돌아가요", SRV, 3, 30))
t1 = T(96, max(c1.top + c1.h, 690) + 34, 1728, [("cmd", cut(SC["order"][0]["cmd"])), ("ok", out("order", 0))], 28, "순서를 바꾼 뒤 · files 폴더에 새로 생긴 파일이 없어요", fade(last_))
o.append(t1.html())
o.append(why("되돌릴 수 있는 일을 먼저, 되돌릴 수 없는 일을 마지막에 해요.", last_ + 1))
d.save("order", o, "순서만 바꿨어요. 먼저 사진을 메모리에서 작게 만들어 봐요. 사진이 아니면 여기서 400이에요. 다음은 표에 적어요. 상품이 없으면 ForeignKeyViolation이 나니 404로 바꿔요. 마지막에 파일을 저장해요. 디스크가 꽉 차서 저장이 실패하면 오류가 나고, get_conn이 트랜잭션을 되돌려서 표의 줄도 없어져요. 8강의 되돌리기를 파일에도 이어 쓴 거예요. 파일을 저장한 다음 표를 확정하는 아주 짧은 사이에 서버가 꺼지면 파일만 남을 수 있어요. 그건 뒤의 청소로 치워요. PHOTO_COLS와 Photo는 db.py와 models.py에 한 줄씩 더해요." + TOKN + REALN)

o = d.page("show", P5, "보여 줄 때는 이름이 아니라 번호로 받아요")
c1 = C(96, 190, 1728, part_of(END, '@router.get("/photos/'), "photos.py", 29, lh=1.6)
o.append(c1.html())
o += [c1.box(1, c1.find("def show_photo"), "photo_id: int", CLI), c1.box(2, c1.find("SELECT name"), "SELECT name FROM photos WHERE id = %s", DB), c1.box(3, c1.find("return FileResponse"), "FileResponse", SRV)]
yy = c1.top + c1.h + 50
for k, (t_, c_) in enumerate(((m("/photos/3", CLI) + "처럼 숫자만 받아요. 글자를 적으면 422예요", CLI), ("파일 이름은 " + b("우리 표", DB) + "에서 꺼내요. 주소로는 폴더를 못 돌아다녀요", DB), (m("FileResponse", SRV) + "가 종류를 적고 조금씩 읽어 보내요", SRV))):
    o.append(note_box(96 + k * 586, yy, 556, t_, c_, k + 1, 33))
o.append(caption(yy + 230, m("/files/{이름}", RED) + "처럼 이름을 받으면 " + m("..", RED) + "을 막는 코드를 또 짜야 해요", 4, size=38))
d.save("show", o, "사진을 보여 주는 주소예요. 번호를 받아 표에서 이름을 찾고, 그 파일을 돌려줘요. FileResponse는 16강의 출고 화면에서 HTML 파일을 줄 때 썼어요. 파일 이름의 끝을 보고 image/webp라고 적어 줘요. 이름을 주소로 받으면 올릴 때와 똑같은 문제가 생겨요. 점 두 개로 다른 폴더의 파일을 읽어 가려는 요청이 와요. 상품 사진은 고객 누구나 봐도 돼서 로그인을 확인하지 않았어요. 영수증이나 신분증 사진이라면 여기에 get_user를 붙이고 주인인지 확인해요.")

o = d.page("seen", P5, "올린 사진이 고객 화면에 보여요")
pid = FACTS["photo_id"]
t1 = T(96, 196, 1180, trow("good", 0) + trow("good", 2) + [("cmd", f"curl … localhost:8000/photos/{pid}"), ("ok", out("good", 3))], 27, "올리고, 목록 보고, 사진 받기", lh=1.75)
o.append(t1.html())
o += [t1.box(1, 1, f'"id":{pid}', SRV), t1.box(3, len(t1.rows) - 1, "image/webp", OR)]
bx = 1330
o.append(f'<div{rise(2)} style="position:absolute;left:{bx}px;top:196px;width:494px;height:720px;border-radius:16px;background:#FFFFFF;border:3px solid {LINE};box-sizing:border-box;overflow:hidden"><div style="height:56px;background:#E8E5DC;display:flex;align-items:center;padding:0 20px;font-family:{MONO};font-size:21px;color:{INK}">localhost:8000/photos/{pid}</div></div>')
o.append(pic("upright", bx + 47, 280, 400, 2, r=6))
o.append(say(bx + 47, 834, "브라우저 주소창에 넣은 모습", SUB, 26, order=2, weight=400))
o.append(note_box(96, t1.top + t1.h + 50, 1180, "화면에서는 " + m(f'<img src="…/photos/{pid}">', CLI) + " 한 줄이면 돼요. React와 Next.js 화면에도 그대로 붙여요.", CLI, 4, 34))
o.append(caption(t1.top + t1.h + 200, "올리는 사람은 관리자, 보는 사람은 고객 누구나예요", 4, size=36, w=1180))
d.save("seen", o, f"관리자가 올리면 사진 번호 {pid}번이 돌아와요. 번호가 1이 아닌 것은 앞에서 실패한 시도가 번호를 하나씩 썼기 때문이에요. 되돌린 번호는 다시 안 써요. 목록 주소는 상품마다 사진 번호를 알려 줘요. 브라우저 주소창에 사진 주소를 넣으면 바로 선 사진이 떠요. 오른쪽은 그 모습을 그린 그림이고 사진은 우리 서버가 만든 진짜 결과예요. curl의 점 세 개 자리에는 파일로 받고 상태와 종류와 크기를 찍는 옵션이 있어요." + TOKN + REALN)

o = d.page("sweep", P5, "상품을 지우면 줄은 지워지고 파일은 남아요")
n0, n1 = out("product", 2).strip(), out("product", 4).strip()
t1 = T(96, 196, 1728, [("cmd", cut(SC["product"][1]["cmd"])), ("cmd", "ls files | wc -l"), ("err", n0), ("cmd", "uv run sweep.py 0"), ("ok", out("product", 3)), ("cmd", "ls files | wc -l"), ("ok", n1)], 31, "사진이 있는 상품 지우기", lh=1.65)
o.append(t1.html())
o += [t1.box(1, 2, n0, RED), t1.box(2, 4, f"표에 없는 {int(n0) - int(n1)}개를 지웠어요", SRV)]
yy = t1.top + t1.h + 60
o.append(note_box(96, yy, 830, m("sweep.py", SRV) + "는 폴더의 이름과 표의 이름을 견줘서 " + b("표에 없는 파일", SRV) + "을 지워요. 나눠 드리는 파일이에요.", SRV, 2, 34))
o.append(note_box(990, yy, 834, "그냥 치면 만든 지 " + b("60분이 넘은 것", OR) + "만 지워요. 방금 만든 파일은 아직 올리는 중일 수 있어요.", OR, 3, 34))
o.append(caption(yy + 220, "두 곳을 늘 똑같이 맞추기는 어려워요. 하루 한 번 치우는 쪽이 단순해요", 4, size=38))
d.save("sweep", o, "상품을 지우면 ON DELETE CASCADE로 사진 줄이 함께 지워져요. 데이터베이스는 폴더를 모르니 파일은 남아요. 지우는 코드마다 파일도 지우게 할 수 있지만, 하나라도 빠뜨리거나 중간에 실패하면 또 남아요. 그래서 많은 서비스가 표에 없는 파일을 가끔 치우는 프로그램을 따로 둬요. 연습에서는 0을 붙여 바로 지워요. 실제로는 하루에 한 번, 시간 여유를 두고 돌려요. 폴더와 표가 다른 서버를 보고 있을 때 돌리면 멀쩡한 사진을 다 지울 수 있으니, 처음에는 path.unlink()를 print(path)로 바꿔서 이름만 찍어 봐요." + TOKN + REALN)

# ================================================================ part 6
o = d.page("refused", P6, "나쁜 요청은 어디에서 막히나요")
RF = [("300MB 파일", "max_body_size", "413", "받기 전"), ("로그인 안 함, 고객", "get_admin", "401, 403", "폼을 푼 다음"), ("글자 파일, 반쪽 사진, GIF", "Image.open, exif_transpose", "400", "열어 볼 때"), ("1억 화소 사진", "MAX_PIXELS", "400", "펴기 전"), ("없는 상품", "ForeignKeyViolation", "404", "표에 적을 때")]
o.append(table(96, 196, 1728, [("온 요청", 520), ("막는 것", 600), ("답", 260), ("언제", 348)], [[e(a_), m(b_), e(c_), e(d_)] for a_, b_, c_, d_ in RF], 33, 118, attrs=STAGGER(1, 110), colors={(k, 2): RED for k in range(5)}))
o.append(note_box(96, 930, 1728, "모두 " + b("파일을 저장하기 전", SRV) + "에 막혀요. 그래서 폴더에 아무것도 안 남아요.", SRV, 2, 35))
d.save("refused", o, "오늘 만든 확인을 순서대로 모았어요. 위에서부터 싼 것이 먼저예요. 크기는 받기 전에, 화소 수는 펴기 전에 봐요. 비싼 일은 확인이 다 끝난 뒤에 해요. 로그인 확인이 폼을 푼 다음인 것은 FastAPI가 그렇게 움직여서예요. 그래서 로그인 안 한 사람도 10MB까지는 보낼 수 있어요. 더 막고 싶으면 앞에 둔 프록시에서 거르거나, 22강 끝에서 볼 바로 올리기를 써요.", part=("p6", "서비스에 붙이기 전에"))

o = d.page("tests", P6, "나쁜 파일을 보내는 테스트를 남겨요")
TS = CODE["s215/test_photos.py"]
c1 = C(96, 190, 1130, part_of(TS, "def send(") + "\n\n\n" + part_of(TS, "def test_no_product") + "\n\n\n" + part_of(TS, "def test_name_and").split("\n    tags")[0] + "\n    …\n    " + part_of(TS, "def test_name_and").split("\n    ", 5)[5], "test_photos.py", 23, lh=1.5)
o.append(c1.html())
o += [c1.under(1, c1.find("files = {"), '(name, data, "image/jpeg")', CLI), c1.under(2, c1.find("assert saved_files() == []"), "saved_files() == []", SRV), c1.under(3, c1.find("assert \"evil\""), '"evil" not in path.name', OR)]
o.append(note_box(1280, 200, 544, m("files=", CLI) + "에 이름, 내용, 종류를 넣어 보내요", CLI, 1, 30))
o.append(note_box(1280, 320, 544, "실패한 뒤 " + b("폴더가 비었는지", SRV) + "도 봐요. 폴더는 테스트마다 새로 만들어요", SRV, 2, 30))
fl = [l for l in out("tests_broken").split("\n") if l.startswith("FAILED")]
t1 = T(1270, 500, 554, [("cmd", "uv run pytest -q …"), ("dim", "(파일을 먼저 저장하게 바꾼 뒤)")] + [("err", "FAILED …" + l.split(" - ")[0].split("::test")[1]) for l in fl] + [("err", out("tests_broken").split("\n")[-1])], 22, "순서를 되돌려 놓으면", fade(4))
o.append(t1.html())
t2 = T(1270, t1.top + t1.h + 24, 554, [("cmd", "uv run pytest"), ("ok", re.search(r"\d+ passed in [\d.]+s", out("tests_all"))[0])], 28, "다시 고친 뒤", fade(5))
o.append(t2.html())
d.save("tests", o, "TestClient도 files로 파일을 보낼 수 있어요. 사진은 Pillow로 그 자리에서 만들어요. 레포에 사진 파일을 넣지 않아도 돼요. conftest.py에서는 BOX를 테스트마다 새로 생기는 임시 폴더로 바꿔요. tmp_path라는 pytest의 도구예요. 그래서 진짜 files 폴더를 건드리지 않아요. 앞에서 겪은 문제를 하나씩 테스트로 남겼어요. 파일을 먼저 저장하도록 순서를 바꿔 보면 없는 상품 테스트가 바로 잡아요. 점 세 개 자리에는 위치를 적은 사진을 만드는 줄이 있어요. 위치 정보가 빠졌는지, 이름에 보낸 글자가 안 들어갔는지도 봐요." + REALN)

o = d.page("nginx", P6, "nginx를 앞에 두면 1MB에서 한 번 더 막혀요")
t1 = T(96, 196, 1080, [("cmd", "curl … localhost:8080/products/1/photos …"), ("err", "413 Request Entity Too Large"), ("err", re.search(r"nginx/[\d.]+", out("nginx_small"))[0])], 30, f"nginx를 거쳐 {photo_b / 1e6:.1f}MB 보내기")
o.append(t1.html())
o.append(t1.box(1, 2, re.search(r"nginx/[\d.]+", out("nginx_small"))[0], RED))
o.append(note_box(1240, 206, 584, "우리 앱의 413이 아니에요. " + b("nginx가 처음부터 1MB", RED) + "까지만 받아서, 앱에는 요청이 오지도 않았어요.", RED, 1, 33))
c1 = C(96, t1.top + t1.h + 40, 1080, CODE["nginx.conf"], "nginx.conf", 25, lh=1.5, lang="nginx", path="shop-api")
o.append(c1.html())
o.append(c1.box(2, c1.find("client_max_body_size"), "client_max_body_size 10m;", SRV))
o.append(note_box(1240, c1.top + 30, 584, "앱과 " + b("같은 10MB", SRV) + "로 맞춰요. 작은 쪽이 먼저 막아요.", SRV, 2, 33))
t2 = T(1230, c1.top + 190, 594, [("cmd", "curl … localhost:8080/…"), ("ok", out("nginx_big"))], 27, "줄을 더하고 다시", fade(3))
o.append(t2.html())
d.save("nginx", o, "Docker 과목 3강의 nginx예요. 배포하면 앱 앞에 이런 프록시가 서요. 내 컴퓨터에서는 되는데 배포하면 큰 사진만 실패한다는 말의 가장 흔한 까닭이 이거예요. nginx는 본문 크기를 처음부터 1MB로 막아 둬요. 답에 nginx라고 적혀 있고 우리 앱의 기록에는 아무것도 없어서 알 수 있어요. client_max_body_size로 맞춰요. host.docker.internal은 컨테이너 안에서 내 컴퓨터를 부르는 이름이에요. 클라우드의 로드 밸런서나 서버리스에도 저마다 제한이 있으니 먼저 찾아봐요. 명령의 점 세 개 자리는 파일과 토큰 옵션이에요." + REALN)

o = d.page("real", P6, "실제 서비스에서는 이만큼을 더 생각해요")
RL = [("보여 줄 사람", "상품 사진은 누구나 봐요. 신분증이나 진단서는 볼 때마다 권한을 확인해요", RED), ("원본", "나중에 더 큰 크기가 필요하면 원본도 남겨요. 대신 밖으로는 안 내줘요", OR), ("둘 곳", "서버가 둘이면 폴더를 같이 못 봐요. S3 같은 저장소로 옮겨요", CLI),
      ("문서 파일", "PDF나 엑셀도 같은 순서로 막아요. 크기, 종류, 이름, 남는 파일", SRV), ("시간", f"큰 사진은 줄이는 데 {FACTS['one_s']:.1f}초쯤 걸려요. 스무 장이면 22강 이야기예요", PUR)]
for k, (a_, b_, c_) in enumerate(RL):
    y = 204 + k * 136
    o.append(f'<div{rise(1 + k // 2)} style="position:absolute;left:96px;top:{y}px;width:10px;height:96px;border-radius:5px;background:{c_}"></div>')
    o.append(say(136, y + 18, a_, c_, 38, order=1 + k // 2))
    o.append(p(f"position:absolute;left:460px;top:{y + 20}px;width:1364px;font-size:34px;line-height:1.4;color:{INK};word-break:keep-all", b_, rise(1 + k // 2)))
o.append(caption(900, "바이러스 검사와 동영상은 전용 서비스에 맡기는 일이 많아요", 4, size=36))
d.save("real", o, "오늘 코드는 쇼핑몰의 상품 사진에 맞춘 거예요. 다른 서비스에서는 이 다섯 가지를 더 생각해요. 폴더는 서버 한 대일 때만 통해요. 서버를 두 대로 늘리면 첫 서버에 올린 사진이 둘째 서버에는 없어요. AWS와 GCP 7강에서 S3로 옮겨요. RAG 과목에서 PDF를 받을 때도 순서는 같아요. 크기를 막고, 열어서 종류를 확인하고, 이름을 새로 짓고, 표와 어긋나지 않게 해요. " + f"{FACTS['one_s']:.1f}초는 이 컴퓨터에서 사진 한 장을 줄이고 저장하는 데 걸린 시간이에요.")

d.trouble([("relation \"photos\" does not exist", "photos.sql을 안 넣었어요", "shop_demo와 shop_test 두 곳에 넣기"), ("422와 Field required", "-F의 이름이 file이 아니에요", "-F file=@samples/pen.jpg"), ("422와 Expected UploadFile", "@를 빼먹어서 글자로 갔어요", "file= 뒤에 @ 붙이기"), ("413인데 앱 기록에는 없어요", "앞에 있는 nginx가 막았어요", "client_max_body_size 맞추기"), ("cannot drop table products", "photos가 products를 가리켜요. 주문과 회원은 이미 지워졌어요", "DROP TABLE photos; 뒤에 모두 다시"),
           ("사진 주소가 500이에요", "표에는 있는데 files에 파일이 없어요", "폴더를 옮겼거나 지웠는지 보기"), ("아이폰 사진이 400이에요", "HEIC 형식이에요", "JPEG로 바꿔 보내기"), ("/products/1/photos가 InvalidURL", "Git Bash가 경로를 바꿨어요", "export MSYS_NO_PATHCONV=1")],
          "오늘 자주 만나는 화면이에요. 422는 폼의 칸 이름이 함수의 매개변수 이름과 달라서 나와요. 우리 함수는 file이에요. 413이 나오면 누가 보낸 답인지부터 봐요. 우리 앱이 막았으면 앱의 기록에 413이 남아요. shop.sql을 다시 넣고 싶을 때는 photos 표를 먼저 지워요. 사진 주소가 500이면 표와 폴더가 어긋난 거예요. 다른 폴더에서 서버를 켜면 files도 다른 곳을 봐요.")
d.recap([("파일 하나를 받을 때", "UploadFile", "curl -F file=@pen.jpg …", SRV),
         ("너무 큰 요청을 막을 때", "max_body_size", "FastAPI(max_body_size=10 * 1024 * 1024)", RED),
         ("진짜 사진인지 볼 때", "Image.open", 'formats=["JPEG", "PNG", "WEBP"], width * height', OR),
         ("보여 줄 크기로 저장할 때", "thumbnail", "exif_transpose → thumbnail → save", PUR),
         ("표와 폴더에 나눠 둘 때", "표 먼저, 파일 나중", "INSERT … RETURNING, photo.save(…)", DB)],
        "22강에서는 스무 장을 한꺼번에 올려요. 하나가 틀리면 어떻게 되는지, 줄이는 6초를 누가 기다리는지 봐요.",
        "사진 한 장을 받는 데 확인할 것이 이만큼이에요. 해 보기는 사진 지우기예요. DELETE /photos/{photo_id}를 만들어 관리자만 지우게 해요. 표의 줄과 파일 가운데 무엇을 먼저 지울지 생각해 봐요. 힌트는 오늘의 순서예요. 되돌릴 수 있는 것이 먼저예요. DELETE FROM photos WHERE id = %s RETURNING name을 쓰면 이름을 받아 파일을 지울 수 있어요. 끝낸 코드는 커밋해요. files와 samples는 .gitignore에 적어서 레포에 안 올려요.")
d.cheatsheet("파일 받기", ("받고 확인하기", SRV, [("file: UploadFile", "폼의 file 칸 받기"), ("max_body_size=10 * 1024 * 1024", "앱이 받을 본문 크기"), ("Image.open(f, formats=[…])", "정한 종류로만 열기"), ("photo.width * photo.height", "펴기 전에 화소 수 보기"), ("uuid.uuid4().hex", "겹치지 않는 새 이름"), ("ImageOps.exif_transpose(photo)", "방향대로 바로 세우기"), ("photo.thumbnail((1200, 1200))", "비율을 지켜 줄이기")]),
             ("보내고 돌려주기", CLI, [("curl -F file=@pen.jpg …", "파일 하나 보내기"), ("FileResponse(path)", "파일을 조금씩 읽어 답하기"), ("client.post(…, files={…})", "테스트에서 파일 보내기"), ("tmp_path", "테스트마다 새 폴더"), ("uv run sweep.py", "표에 없는 파일 치우기"), ("client_max_body_size 10m;", "nginx가 받을 크기")]),
             "오늘 쓴 것만 모았어요. 왼쪽은 서버가 받는 순서대로예요. 크기, 열기, 화소, 이름, 방향, 줄이기 순서로 읽으면 make_small과 upload_photo가 그대로 떠올라요. 오른쪽은 보내는 쪽과 돌려주는 쪽이에요. 22강에서는 이 코드에 여러 장과 작업 큐를 더해요.", kw=(460, 420))

ORDER = ["cover", "toc", "json", "base64", "form", "first", "evil", "note", "bytes", "open", "name", "big", "limit", "memory", "pixels", "maxpix", "lying", "gps", "small", "kinds",
         "places", "sql", "leftover", "order", "show", "seen", "sweep", "refused", "tests", "nginx", "real", "trouble", "recap", "cheatsheet"]
d.finish(ORDER, [("PaperPlane", CLI, "사진은 JSON에 안 들어가요", "json", "first"), ("Warning", RED, "보낸 사람이 적은 말은 믿지 않아요", "evil", "name"), ("Lock", OR, "너무 큰 것은 일찍 막아요", "big", "maxpix"),
                 ("Tool", PUR, "작고 바로 선 사진으로 저장해요", "lying", "kinds"), ("Archive", DB, "파일은 폴더에, 표에는 이름", "places", "sweep"), ("Check", SRV, "서비스에 붙이기 전에", "refused", "real")],
         "상품 사진 한 장을 올려요. 1파트에서 파일이 요청에 실리는 모양을 보고 다섯 줄로 받아요. 2파트와 3파트에서 그 다섯 줄을 부수면서 이름, 종류, 크기를 막아요. 4파트에서 사진을 세우고 줄이고, 5파트에서 폴더와 표에 나눠 저장해요. 6파트는 테스트와 nginx, 실제로 더 생각할 것이에요. 끝에는 막힐 때 보는 표와 한 장 요약이 있어요.")
