# 파이썬 프로그래밍 18강 · 파이썬 명령줄 도구

> 주문 파일을 읽어 메뉴별 매출을 찍는 `report.py`를 만들어요. 처음에는 파일 이름이 코드에 박혀 있어서 다른 날을 보려면 코드를 고쳐야 해요. 옵션, 도움말, 파이프, 표준 오류, 종료 코드, 환경 변수를 하나씩 더하면서 같은 명령을 다시 쳐 보고, 무엇이 달라졌는지 견줘요. 함수(8강)와 `if __name__ == "__main__":`(17강)을 이어서 써요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/175-python-cli/python-cli-slides.html) · [PDF 받기](https://axroadmap.com/decks/175-python-cli/python-cli-slides.pdf) | [파이썬 프로그래밍 17강 · 미니 프로젝트: 장바구니 만들기](../28-python-modules) | [파이썬 프로그래밍 19강 · pytest로 코드 확인하기](../176-pytest) |

<!-- /curriculum:top -->

## 학습 목표

이 챕터를 마치면 다음을 할 수 있어요.

- 코드를 고치지 않고 명령 뒤에 적은 글로 파일과 조건을 바꿔요.
- `argparse`로 꼭 받는 값, 숫자를 받는 옵션, 값 없는 옵션을 만들고 `--help`를 읽어요.
- `|`로 프로그램을 잇고, 결과는 표준 출력으로, 안내와 오류는 표준 오류로 내보내요.
- 실패했을 때 `sys.exit(1)`로 알리고, `echo $?`와 `&&`로 확인해요.
- 자주 쓰는 값과 비밀 값을 환경 변수로 받고, 옵션과 환경 변수 중 누가 이기는지 말해요.
- 계산하는 함수와 명령줄을 다루는 `main()`을 나눠서 함수만 꺼내 써요.

## 시작하기 전에

- 터미널: `cat`, `echo`, `>`, `>>`([터미널과 Git 1강](../01-linux-terminal)), `uv init --no-package`와 `uv run`([터미널과 Git 10강](../09-python-uv))
- 파이썬: `split()`과 튜플(2강), 딕셔너리 `items()` `get()`(4강), 함수(8강), 컴프리헨션(12강), `import`와 `if __name__ == "__main__":`(17강)

파일을 여는 `with open(...)`은 여기서 한 줄로 뜻만 보고 써요. 예외 처리와 함께 자세한 내용은 [FastAPI 1강](../129-python-errors-files)에서 배워요. Windows는 Git Bash에서 명령을 쳐요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | :---: | --- |
| 들어가기 | 1–3 | 표지, 오늘의 순서, 주문 파일 세 개 만들기 |
| 1. 파일 이름이 코드 안에 있으면 | 4–9 | 처음 모양의 `report.py`, 명령은 같은데 결과가 다른 불편, 값이 드나드는 여섯 갈래, `sys.argv`, 빼먹었을 때의 `IndexError` |
| 2. 옵션과 도움말 (argparse) | 10–16 | 빠진 인자를 알려 주는 `argparse`, `--help`, `--min`, 잘못 친 명령, `--total`, 계산과 명령줄 나누기 |
| 3. 파이프와 표준 오류 | 17–24 | 파이프로 이틀 치 합치기, `-`와 `sys.stdin`, `bars.py`로 잇기, 틀린 줄 모으기, 안내가 섞여 멈춘 파이프, `file=sys.stderr`, 눌러 보기 |
| 4. 종료 코드 | 25–28 | 실패했는데 실행된 `&&`, `echo $?`, `sys.exit(1)`, 0과 1과 2 |
| 5. 환경 변수와 비밀 값 | 29–33 | `REPORT_MIN`, 옵션이 이기는 순서, 비밀 값, `.env`, 완성한 명령 |
| 정리 | 34–35 | 막힐 때, 한 장 요약 |

## 핵심 개념

### `sys.argv`로 되는데 왜 `argparse`를 쓰나요?

`sys.argv`는 명령에 쓴 글이 빈칸으로 나뉘어 담긴 리스트예요. 값은 모두 글자이고, 0번은 파일 이름이에요. 파일 이름 하나만 받는다면 `sys.argv[1]`로 충분해요. 옵션이 생기면 `--min`이 몇 번째에 있는지, 뒤에 숫자가 왔는지, 빠지지는 않았는지를 직접 살펴야 해요. `argparse`는 받을 값을 적어 두면 이 일을 대신 하고, 적어 둔 설명으로 `--help`까지 만들어요.

### 왜 안내 글을 표준 오류로 보내나요?

`print`는 표준 출력으로 글을 내보내요. 파이프 `|`와 `>`는 표준 출력만 받아 가요. 안내까지 표준 출력으로 내보내면 뒤 프로그램이 안내를 결과인 줄 알고 받아요. 표준 오류로 보낸 글은 화면에 바로 나와서, 사람은 안내를 보고 뒤 프로그램은 결과만 받아요.

### 종료 코드는 누가 보나요?

종료 코드는 프로그램이 끝날 때 남기는 번호예요. 0이면 잘 끝남, 0이 아니면 실패예요. 이 번호는 터미널의 `&&`가 봐요. 앞 명령의 번호가 0일 때만 뒤 명령을 실행해요. 자동으로 테스트를 돌리는 서버도 같은 번호로 성공과 실패를 갈라요. 화면에 "파일이 없어요"라고 적어도 번호가 0이면 다음 일이 그대로 이어져요. 사람에게 알리는 글과 프로그램에게 알리는 번호는 따로 챙겨야 해요.

### 옵션과 환경 변수는 어떻게 나눠 쓰나요?

이번 한 번만 바꿀 값은 옵션으로, 매번 같은 값은 환경 변수로 받아요. 둘 다 있으면 옵션이 이겨요. 환경 변수를 `default` 자리에 넣었고, 기본값은 옵션을 안 적었을 때만 쓰기 때문이에요. API 키 같은 비밀 값은 옵션으로 받지 않아요. 친 명령은 터미널 기록에 남아서 위 화살표로 다시 볼 수 있어요.

## 실습

### 1. 폴더와 주문 파일 만들기

홈 폴더에서 시작해요. 한 줄이 주문 하나이고, 메뉴와 가격과 잔수를 빈칸으로 띄워요.

```bash
cd ~
uv init --no-package cafe-report
cd cafe-report
echo "아메리카노 4500 2" > mon.txt
echo "라떼 5000 1" >> mon.txt
echo "아메리카노 4500 2" >> mon.txt
echo "모카 5500 1" >> mon.txt
echo "라떼 5000 3" > tue.txt
echo "아메리카노 4500 1" >> tue.txt
echo "모카 5500 2" >> tue.txt
echo "아메리카노 4500 3" > wed.txt
echo "모카 5500 두잔" >> wed.txt
echo "라떼 5000 2" >> wed.txt
cat mon.txt
```

월요일 주문 네 줄이 나오면 VS Code에서 File > Open Folder로 `cafe-report` 폴더를 열어요. 명령은 이 폴더의 터미널에서 쳐요.

### 2. 처음 모양 만들기

`report.py`를 새로 만들어요.

```python
def read_orders(lines):
    orders = []
    for line in lines:
        menu, price, qty = line.split()
        orders.append((menu, int(price), int(qty)))
    return orders


def sales_by_menu(orders):
    sales = {}
    for menu, price, qty in orders:
        sales[menu] = sales.get(menu, 0) + price * qty
    return sales


with open("mon.txt", encoding="utf-8") as f:
    orders = read_orders(f)

for menu, won in sales_by_menu(orders).items():
    print(menu, won)
```

`with open(이름) as f:`는 파일을 열어 `f`에 담고, 안쪽 줄이 끝나면 닫아요. `for`로 `f`를 돌면 한 줄씩 나와요. 괄호를 비운 `split()`은 빈칸으로 나누면서 줄 끝의 줄바꿈도 떼요.

`uv run report.py`를 치면 아메리카노 18000, 라떼 5000, 모카 5500이 한 줄씩 나와요. 화요일 매출을 보려면 어떻게 해야 할까요? `"mon.txt"`를 `"tue.txt"`로 고치고 다시 쳐요. 명령은 한 글자도 바뀌지 않았는데 라떼가 15000이 돼요. 며칠 뒤에 이 명령을 다시 치면 어느 날 매출인지 코드를 열어야 알 수 있어요.

### 3. 파일 이름을 명령에서 받기

맨 위에 `import sys`를 더하고, 파일을 여는 줄의 `"mon.txt"`나 `"tue.txt"`를 따옴표까지 지우고 `sys.argv[1]`로 바꿔요.

```bash
uv run report.py mon.txt
uv run report.py tue.txt
uv run report.py
```

앞의 두 명령은 코드를 고치지 않고 다른 날을 보여 줘요. 셋째는 `IndexError: list index out of range`로 멈춰요. 파일 이름을 안 적어서 리스트에 1번이 없어요.

### 4. argparse로 바꾸기

`import sys`를 `import argparse`로 바꿔요. 파일을 여는 줄의 `sys.argv[1]`은 `args.file`로 바꾸고, 그 줄 위에 세 줄을 적어요.

```python
parser = argparse.ArgumentParser(description="주문 파일을 읽어 메뉴별 매출을 찍어요")
parser.add_argument("file", help="주문 파일 이름")
args = parser.parse_args()
```

```bash
uv run report.py tue.txt
uv run report.py
uv run report.py --help
```

둘째 명령은 이제 `the following arguments are required: file`이라고 무엇이 빠졌는지 알려 줘요. `--help`를 찍는 코드는 적지 않았어요. 나온 글에서 `description`과 `help`에 적은 문장을 찾아봐요. `help`의 글을 바꾸고 다시 치면 도움말도 바뀌어요.

### 5. 옵션 두 개 더하고 main()으로 묶기

만 원 이상 판 메뉴만 보는 `--min`, 합계만 찍는 `--total`을 더해요. 명령줄을 다루는 줄은 모두 `main()` 안에 넣어요. `sales_by_menu` 아래에 있던 줄을 다 지우고 이렇게 적어요.

```python
def at_least(sales, minimum):
    return {menu: won for menu, won in sales.items() if won >= minimum}


def main():
    parser = argparse.ArgumentParser(description="주문 파일을 읽어 메뉴별 매출을 찍어요")
    parser.add_argument("file", help="주문 파일 이름")
    parser.add_argument("--min", type=int, default=0, help="이 금액 이상 판 메뉴만 찍어요")
    parser.add_argument("--total", action="store_true", help="합계만 찍어요")
    args = parser.parse_args()

    with open(args.file, encoding="utf-8") as f:
        orders = read_orders(f)

    sales = at_least(sales_by_menu(orders), args.min)
    if args.total:
        print(sum(sales.values()))
    else:
        for menu, won in sales.items():
            print(menu, won)


if __name__ == "__main__":
    main()
```

`type=int`는 받은 글자를 숫자로 바꾸고, `default`는 안 적었을 때 쓸 값이에요. `action="store_true"`인 옵션은 값 없이 적으면 `True`, 안 적으면 `False`예요. 세 명령의 결과를 먼저 예상하고 쳐요.

```bash
uv run report.py tue.txt --min 10000
uv run report.py tue.txt --total
uv run report.py tue.txt --min 만원
```

첫째는 라떼와 모카만, 둘째는 `30500`이 나와요. 셋째는 `argument --min: invalid int value: '만원'`으로 멈춰요. `type=int,`를 지우고 `--min 10000`을 다시 쳐 봐요. 명령은 맞는데 `TypeError`로 멈춰요. 명령으로 들어온 `10000`이 글자라서 숫자와 비교하지 못해요. 확인했으면 되돌려요.

계산 함수만 꺼내 쓸 수 있는지도 봐요. `try_min.py`를 만들어요.

```python
from report import at_least

print(at_least({"라떼": 5000, "모카": 5500}, 5500))
```

`uv run try_min.py`를 치면 `{'모카': 5500}`이 나와요. 기준과 똑같은 5500원은 남아요. 명령줄 부분이 `main()` 밖에 있었다면 import하는 순간 `parse_args()`가 실행되어 usage를 찍고 멈춰요.

### 6. 파이프로 받고 넘기기

`-`를 적으면 앞 명령이 보낸 글을 읽게 해요. `import argparse` 아래에 `import sys`를 더하고, `main()`에서 파일을 여는 두 줄을 이렇게 바꿔요. `"file"` 줄의 `help`도 `"주문 파일 이름. -를 적으면 파이프로 받아요"`로 고쳐요.

```python
    if args.file == "-":
        orders = read_orders(sys.stdin)
    else:
        with open(args.file, encoding="utf-8") as f:
            orders = read_orders(f)
```

결과를 막대로 그리는 `bars.py`도 만들어요. 1000원마다 `#` 하나예요.

```python
import sys

for line in sys.stdin:
    menu, won = line.split()
    print("#" * (int(won) // 1000), menu)
```

```bash
cat mon.txt tue.txt | uv run report.py - --total
cat mon.txt tue.txt | uv run report.py - | uv run bars.py
```

첫째는 이틀 치 합계 `59000`이 나와요. 둘째는 아메리카노에 `#`이 22개, 라떼에 20개, 모카에 16개 그려져요.

### 7. 틀린 줄이 섞여도 멈추지 않기

`uv run report.py wed.txt`를 치면 `두잔` 때문에 `ValueError`로 멈춰요. 나머지 두 줄의 매출도 못 봐요. `read_orders`를 이렇게 바꿔서 틀린 줄은 `bad`에 모아요.

```python
def read_orders(lines):
    orders = []
    bad = []
    for line in lines:
        parts = line.split()
        if len(parts) == 3 and parts[1].isdecimal() and parts[2].isdecimal():
            orders.append((parts[0], int(parts[1]), int(parts[2])))
        else:
            bad.append(line.strip())
    return orders, bad
```

`isdecimal()`은 글자가 모두 숫자면 `True`예요. `strip()`은 앞뒤 빈칸과 줄바꿈을 떼요. 돌려주는 값이 둘이 됐으니 `main()`에서 `orders =`으로 적은 두 곳을 `orders, bad =`로 고쳐요. 그 아래, `sales =` 줄 바로 위에 안내를 찍는 줄을 더해요.

```python
    for line in bad:
        print("건너뜀:", line)
```

```bash
uv run report.py wed.txt
uv run report.py wed.txt | uv run bars.py
```

첫째 명령은 괜찮아 보여요. 둘째는 `ValueError: too many values to unpack (expected 2, got 4)`로 멈춰요. `bars.py`가 `건너뜀: 모카 5500 두잔`을 매출 줄로 받아 둘로 나누려 했어요. 안내를 찍는 줄을 `print("건너뜀:", line, file=sys.stderr)`로 고쳐요. 같은 명령을 다시 치면 `건너뜀: 모카 5500 두잔`은 화면에 나오고, 막대는 아메리카노와 라떼 두 줄이 제대로 그려져요. `uv run report.py wed.txt > wed-report.txt`를 치고 `cat wed-report.txt`로 파일도 봐요. 파일에는 매출 두 줄만 있어요.

### 8. 실패를 번호로 알리기

없는 파일을 넣으면 `Traceback`이 길게 나와요. 안내 한 줄로 바꿔요. `import argparse` 아래에 `import os`를 더하고, 파일을 고르는 부분을 이렇게 고쳐요. `os.path.exists(이름)`은 그 파일이 있으면 `True`예요.

```python
    if args.file == "-":
        orders, bad = read_orders(sys.stdin)
    elif os.path.exists(args.file):
        with open(args.file, encoding="utf-8") as f:
            orders, bad = read_orders(f)
    else:
        print("파일이 없어요:", args.file, file=sys.stderr)
        return
```

`&&`는 앞 명령이 잘 끝났을 때만 뒤 명령을 실행해요. 보냈다는 글이 나올지 먼저 예상해요.

```bash
uv run report.py sun.txt > sun-report.txt && echo "보고서를 보냈어요"
uv run report.py sun.txt
echo $?
```

파일이 없는데도 `보고서를 보냈어요`가 나와요. `echo $?`로 본 번호가 `0`이라서 그래요. `return`을 `sys.exit(1)`로 바꾸고 세 명령을 다시 쳐요. 이번에는 보냈다는 글이 없고 번호는 `1`이에요.

### 9. 환경 변수로 기본값 정하기

`main()`의 `--min` 줄을 이렇게 고쳐요.

```python
    parser.add_argument("--min", type=int, default=os.environ.get("REPORT_MIN", "0"),
                        help="이 금액 이상 판 메뉴만 찍어요")
```

`export`한 값은 이 터미널에서 뒤에 치는 명령에 모두 걸려요. `unset`은 지우는 명령이에요.

```bash
export REPORT_MIN=10000
uv run report.py mon.txt
uv run report.py mon.txt --min 5500
unset REPORT_MIN
uv run report.py mon.txt
```

첫째는 아메리카노만, 둘째는 모카까지, 셋째는 세 메뉴가 모두 나와요. 옵션, 환경 변수, 기본값 순서로 봐요. 여기까지 고친 파일이 [완성한 report.py](./examples/cafe-report/report.py)와 같은지 견줘요.

### 10. 비밀 값은 있는지만 말하기

`key_check.py`를 만들어요. 다음에 API 키를 쓸 때 맨 앞에 두는 확인이에요.

```python
import os
import sys

key = os.environ.get("CAFE_API_KEY")
if not key:
    print("CAFE_API_KEY가 없어요", file=sys.stderr)
    sys.exit(1)
print("CAFE_API_KEY가 있어요")
```

값을 적을 `.env`를 만들기 전에 Git이 보지 않게 해요. `uv init`이 만든 `.gitignore`에는 `.env`가 없어요.

```bash
echo ".env*" >> .gitignore
echo '!.env.example' >> .gitignore
echo "CAFE_API_KEY=" > .env.example
```

VS Code에서 `.env` 파일을 새로 만들고 `CAFE_API_KEY=demo-secret-123` 한 줄을 적어 저장해요. 지어낸 연습용 값이에요. `echo`로 만들면 값이 터미널 기록에 남아요.

```bash
uv run --env-file .env key_check.py
uv run key_check.py
git status --short
```

첫째는 `CAFE_API_KEY가 있어요`, 둘째는 `CAFE_API_KEY가 없어요`예요. 파이썬이 스스로 `.env`를 찾아 읽지는 않아서 `--env-file`로 알려 줘야 해요. `git status` 목록에 `.env.example`은 있고 `.env`는 없어요. 비밀 값을 나누고 지키는 방법은 [터미널과 Git 17강](../125-secrets-sharing)에 있어요.

### 11. 사흘 치를 한 줄로

```bash
cat mon.txt tue.txt wed.txt | REPORT_MIN=20000 uv run report.py - | uv run bars.py
```

```
건너뜀: 모카 5500 두잔
#################################### 아메리카노
############################## 라떼
```

모카는 월요일과 화요일을 합쳐 16500원이라 빠졌어요. `cafe-report` 폴더는 다음 강의에서 이어 쓰니 지우지 말고 둬요. 막히면 완성 파일과 견줘요. [report.py](./examples/cafe-report/report.py), [bars.py](./examples/cafe-report/bars.py), [key_check.py](./examples/cafe-report/key_check.py), [try_min.py](./examples/cafe-report/try_min.py), [mon.txt](./examples/cafe-report/mon.txt), [tue.txt](./examples/cafe-report/tue.txt), [wed.txt](./examples/cafe-report/wed.txt)

## 명령어 요약

| 쓰는 말 | 하는 일 |
| --- | --- |
| `앞 \| 뒤` | 앞의 표준 출력을 뒤의 표준 입력으로 넘겨요 |
| `앞 && 뒤` | 앞이 0으로 끝나면 뒤를 실행해요 |
| `echo $?` | 바로 앞 명령의 종료 코드를 찍어요 |
| `이름=값 명령`, `export 이름=값`, `unset 이름` | 환경 변수를 그 명령에만 걸기, 이 터미널에 걸기, 지우기 |
| `uv run --env-file .env 파일.py` | `.env`를 읽어 환경 변수로 넣고 실행해요 |

## 문제 해결

| 보이는 것 | 원인 | 해결 |
| --- | --- | --- |
| `the following arguments are required: file` | 파일 이름을 안 적었어요 | 이름이나 `-`를 적어요 |
| 아무것도 안 나오고 멈춰 있어요 | `-`만 적고 파이프가 없어서 키보드 입력을 기다려요 | `Ctrl+C`로 나와서 `cat 파일 \|`을 앞에 붙여요 |
| `too many values to unpack` | 안내가 결과에 섞였어요 | 안내에 `file=sys.stderr`를 붙여요 |
| 파일이 있는데 `파일이 없어요`가 나와요 | 다른 폴더에서 쳤어요 | `cd ~/cafe-report`로 옮겨요 |
| `건너뜀:`에 주문 두 개가 붙어 나와요 | 앞 파일의 마지막 줄 끝에 줄바꿈이 없어요 | 마지막 줄 끝에서 `Enter`를 치고 저장해요 |
| 실패했는데 `echo $?`가 0이에요 | 파이프로 이으면 맨 뒤 프로그램의 번호가 남아요. `echo $?`를 두 번 치면 앞의 `echo`가 남긴 0이 나와요 | 그 명령만 따로 치고 바로 한 번 확인해요 |
| `REPORT_MIN`을 못 찾는다는 `command not found` | 등호 양쪽에 빈칸을 뒀어요 | `REPORT_MIN=10000`처럼 붙여 써요 |
| `모카`가 `紐⑥뭅`처럼 깨져 나와요 | Windows에서 파이썬 3.14 이하가 파이프의 한글을 다른 방식으로 읽었어요 | `export PYTHONUTF8=1`을 치고 다시 해요 |

## 강사용

<details>
<summary>파일 구조와 다시 만드는 법</summary>

단계마다의 `report.py` 코드는 `tools/stages.py`에 있고, 슬라이드와 실습 칸과 `examples/cafe-report/`가 모두 그 코드를 써요. `tools/demo.py`는 장면을 실제로 실행해서 `tools/out/`에 남기고, `--check`를 붙이면 그 결과가 지금도 같은지 봐요. `tools/gen.py`는 슬라이드를, `tools/practice.py`는 실습 칸을 만들어요.

터미널 출력은 2026-12-23 macOS에서 uv 0.14.0, 파이썬 3.15.3으로 실행했어요. 파이썬 3.14.11로도 돌려 보니 첫 `uv run`이 찍는 버전 줄만 달랐어요. 실제 터미널에서는 파이썬 3.14부터 argparse의 도움말과 오류에 색이 들어가요. 슬라이드에는 색을 뺀 글자를 실었어요. Windows는 영어 Windows Server 2025의 Git Bash에서 파이썬 3.15.3으로 따라 했고 결과가 같았어요. 한글이 깨지는 모습은 그 Windows의 파이썬 3.14.11을 한국어 코드 페이지(949)로 바꿔 흉내 냈고, `PYTHONUTF8=1`로 풀리는 것까지 확인했어요. 한국어 Windows에서는 돌려 보지 못했어요. 파이썬 3.15부터는 UTF-8이 기본이에요.

```bash
python3 tools/demo.py /tmp/cafe-demo --check
python3 tools/gen.py slides && node ../tools/build_player.js slides python-cli-slides.html
python3 tools/practice.py
```

확인한 문서(2026-12-23): [argparse](https://docs.python.org/3/library/argparse.html), [sys](https://docs.python.org/3/library/sys.html), [os.environ](https://docs.python.org/3/library/os.html#os.environ), [명령줄과 환경 변수](https://docs.python.org/3/using/cmdline.html), [파이썬 3.15의 새 기능](https://docs.python.org/3/whatsnew/3.15.html), [uv의 .env 파일](https://docs.astral.sh/uv/concepts/configuration-files/)

</details>

---

<!-- curriculum:nav -->

[← 이전: 파이썬 프로그래밍 17강 · 미니 프로젝트: 장바구니 만들기](../28-python-modules) · [커리큘럼](../README.md) · [다음: 파이썬 프로그래밍 19강 · pytest로 코드 확인하기 →](../176-pytest)

<!-- /curriculum:nav -->
