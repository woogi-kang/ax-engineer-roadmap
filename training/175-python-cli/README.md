# 파이썬 프로그래밍 18강 · 파이썬 명령줄 도구

> 주문 파일을 읽어 상품별 매출을 출력하는 `report.py`를 만들어요. 처음에는 파일 이름이 코드에 적혀 있어서 다른 날 매출을 보려면 코드를 고쳐야 해요. 옵션, 도움말, 파이프, 표준 오류, 종료 코드, 환경 변수를 하나씩 추가하고, 그때마다 같은 명령을 다시 실행해 결과를 비교해요. 함수(8강)와 `if __name__ == "__main__":`(17강)을 이어서 써요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/175-python-cli/python-cli-slides.html) · [PDF 받기](https://axroadmap.com/decks/175-python-cli/python-cli-slides.pdf) | [파이썬 프로그래밍 17강 · 미니 프로젝트: 장바구니 만들기](../28-python-modules) | [파이썬 프로그래밍 19강 · pytest로 코드 확인하기](../176-pytest) |

<!-- /curriculum:top -->

## 학습 목표

- 코드를 고치지 않고 명령에 적은 값으로 파일과 조건을 바꿔요.
- `argparse`로 꼭 받는 값, 숫자를 받는 옵션, 값을 적지 않는 옵션을 만들고 `--help`를 읽어요.
- `|`로 프로그램을 연결하고, 결과는 표준 출력으로, 안내와 오류는 표준 오류로 내보내요.
- 실패했을 때 `sys.exit(1)`로 알리고, `echo $?`와 `&&`로 확인해요.
- 자주 쓰는 값과 비밀 값을 환경 변수로 받고, 옵션과 환경 변수가 둘 다 있을 때 어느 값을 쓰는지 설명해요.
- 계산하는 함수와 명령줄을 다루는 `main()`을 나누고, 다른 파일에서 함수만 불러와요.

## 시작하기 전에

- 터미널: `cat`, `echo`, `>`, `>>`([터미널과 Git 1강](../01-linux-terminal)), `uv init --no-package`와 `uv run`([터미널과 Git 10강](../09-python-uv))
- 파이썬: `split()`과 튜플(2강), 딕셔너리 `items()` `get()`(4강), 함수(8강), 컴프리헨션(12강), `import`와 `if __name__ == "__main__":`(17강)

파일을 여는 `with open(...)`은 이번에 쓰는 만큼만 설명해요. 자세한 내용은 [FastAPI 1강](../129-python-errors-files)에서 예외 처리와 함께 배워요. Windows에서는 Git Bash로 명령을 실행해요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | :---: | --- |
| 들어가기 | 1–3 | 표지, 오늘의 순서, 주문 파일 세 개 만들기 |
| 1. 파일 이름이 코드 안에 있으면 | 4–9 | 처음 만든 `report.py`, 명령은 같은데 결과가 달라지는 문제, 입력 세 가지와 출력 세 가지, `sys.argv`, 파일 이름을 빠뜨렸을 때의 `IndexError` |
| 2. 옵션과 도움말 (argparse) | 10–16 | 빠진 인자를 알려 주는 `argparse`, `--help`, `--min`, 잘못 입력한 명령, `--total`, 계산과 명령줄 나누기 |
| 3. 파이프와 표준 오류 | 17–24 | 파이프로 이틀 치 합치기, `-`와 `sys.stdin`, `bars.py`로 연결하기, 틀린 줄 모으기, 안내가 섞여 멈춘 파이프, `file=sys.stderr`, 눌러 보기 |
| 4. 종료 코드 | 25–28 | 실패했는데 실행된 `&&`, `echo $?`, `sys.exit(1)`, 0과 1과 2 |
| 5. 환경 변수와 비밀 값 | 29–33 | `REPORT_MIN`, 값을 정하는 순서, 비밀 값, `.env`, 완성한 명령 |
| 정리 | 34–35 | 막힐 때, 한 장 요약 |

## 핵심 개념

### 실무 상황 (4~5쪽)

우리 문구는 매일 아침 전날 매출을 상품별로 정리해 팀에 공유해요. 주문은 `mon.txt`, `tue.txt`처럼 요일마다 다른 파일에 저장되고, 매출은 `report.py`로 계산해요. 그런데 읽을 파일 이름이 코드에 적혀 있어서, 매일 `report.py`를 열어 이름을 고친 뒤 실행해야 해요.

실행하는 명령은 언제나 `uv run report.py`예요. 터미널에 남은 명령을 봐도 어느 날 매출인지 알 수 없고, 파일 이름을 고치는 것을 잊으면 화요일 매출을 월요일 매출로 보고하게 돼요. 볼펜 매출은 월요일이 5,000원, 화요일이 15,000원이라 두 날을 헷갈리면 금액이 세 배 차이 나요.

### 배우는 내용 (6쪽)

명령줄 도구는 터미널에서 이름과 옵션을 적어 실행하는 프로그램이에요. 앞에서 쓴 `git`과 `uv`도 명령줄 도구예요. 이번 강의에서는 `report.py`에 아래 입력과 출력을 하나씩 추가해요.

| | 이름 | 하는 일 | 예 |
| --- | --- | --- | --- |
| 입력 | 인자와 옵션 | 명령 뒤에 적은 값을 받아요 | `tue.txt --min 10000` |
| 입력 | 표준 입력 | 앞 명령의 출력을 받아요 | `cat mon.txt tue.txt \|` |
| 입력 | 환경 변수 | 터미널에 저장해 둔 값을 읽어요 | `REPORT_MIN=10000` |
| 출력 | 표준 출력 | 결과를 내보내요 | `볼펜 15000` |
| 출력 | 표준 오류 | 안내와 오류를 내보내요 | `건너뜀: 필통 5500 두개` |
| 출력 | 종료 코드 | 성공하면 0, 실패하면 다른 번호를 남겨요 | `1` |

### 필요한 이유 (8, 12, 17쪽)

파일 이름과 조건을 명령에서 받으면 코드를 열지 않아도 돼요. 터미널 기록만 보고도 어느 파일을 어떤 조건으로 계산했는지 확인할 수 있어요.

| 하려는 일 | 값을 코드에 적었을 때 | 명령에서 받을 때 |
| --- | --- | --- |
| 화요일 매출 보기 | 파일 이름을 고치고 저장해요 | `uv run report.py tue.txt` |
| 만 원 이상 팔린 상품만 보기 | 조건을 코드에 추가해요 | `uv run report.py tue.txt --min 10000` |
| 월요일과 화요일 합치기 | 파일 두 개를 여는 코드를 추가해요 | `cat mon.txt tue.txt \| uv run report.py -` |

### 파일과 조건을 명령에서 받기 (7~16쪽)

`sys.argv`는 명령에 적은 값이 빈칸을 기준으로 나뉘어 들어 있는 리스트예요. 0번은 실행한 파일 이름이고, 값은 모두 글자예요. 옵션을 받으려면 `--min`이 몇 번째에 있는지, 뒤에 숫자가 왔는지를 직접 확인해야 해요. `argparse`에 받을 값을 등록해 두면 이 확인을 대신 하고, 빠진 값이나 잘못된 값이 있으면 이름을 알려 주며 멈춰요. 함께 적은 설명은 `--help` 화면에 나와요.

| `add_argument`에 넣는 값 | 명령에 적는 방법 | 코드에서 받는 값 |
| --- | --- | --- |
| `"file"` | `tue.txt`처럼 꼭 적어요 | `args.file`은 `'tue.txt'` |
| `"--min", type=int, default=0` | `--min 10000`처럼 필요할 때만 적어요 | `args.min`은 숫자 `10000`, 적지 않으면 `0` |
| `"--total", action="store_true"` | 뒤에 값 없이 `--total`만 적어요 | `args.total`은 `True`, 적지 않으면 `False` |

명령을 읽는 코드는 `main()`에 모으고 계산하는 함수와 나눠요. 나누지 않으면 다른 파일에서 `at_least`만 import해도 `parse_args()`까지 실행돼서, 파일 이름이 없다는 오류로 멈춰요.

### 결과와 안내를 나눠 내보내기 (17~24쪽)

파이프 `|`는 앞 명령의 표준 출력을 뒤 명령의 표준 입력으로 넘겨요. `print`는 따로 정하지 않으면 표준 출력으로 내보내기 때문에, 틀린 줄을 건너뛰었다는 안내도 매출과 함께 뒤 프로그램에 들어가요. `print(안내, file=sys.stderr)`로 바꾸면 안내만 표준 오류로 나가요. 표준 오류는 파이프와 `>`로 넘어가지 않고 화면에 나와요.

| 안내를 보낸 곳 | `> wed-report.txt`로 저장하면 | `\| uv run bars.py`로 넘기면 |
| --- | --- | --- |
| 표준 출력 | 안내가 보고서 파일에 들어가요 | `bars.py`가 `ValueError`로 멈춰요 |
| 표준 오류 | 파일에는 매출만 있고 안내는 화면에 나와요 | 막대 두 줄이 그려지고 안내는 화면에 나와요 |

### 종료 코드로 실패 알리기 (25~28쪽)

종료 코드는 프로그램이 끝날 때 남기는 번호예요. 터미널의 `&&`는 앞 명령의 종료 코드가 0일 때만 뒤 명령을 실행하고, 자동으로 테스트를 실행하는 서버도 이 번호로 성공과 실패를 판단해요. 파일이 없다고 안내한 뒤 `return`으로 끝내면 종료 코드는 0이에요. 그래서 보고서 파일이 비어 있는데도 `&&` 뒤의 "보고서를 보냈어요"가 출력돼요. `sys.exit(1)`로 끝내면 뒤 명령이 실행되지 않아요.

### 환경 변수로 기본값과 비밀 값 받기 (29~32쪽)

옵션의 `default`에 환경 변수를 넣으면 매번 적던 `--min 10000`을 터미널에 한 번만 저장해 두면 돼요. 옵션을 적으면 그 값을 쓰고, 적지 않으면 환경 변수, 환경 변수도 없으면 코드에 적은 `"0"`을 써요. API 키 같은 비밀 값은 옵션으로 받지 마세요. 입력한 명령이 터미널 기록에 남아서 위 화살표를 누르면 다시 보여요. 코드에 적으면 커밋에 함께 들어가요.

### 장단점

| 값을 받는 방법 | 장점 | 단점 |
| --- | --- | --- |
| `sys.argv` | `import sys`만 추가하면 바로 쓸 수 있어요 | 값을 빠뜨리면 `IndexError`만 나와서, 처음 쓰는 사람은 무엇을 더 적어야 하는지 몰라요 |
| `argparse` | 잘못된 값의 이름을 알려 주고 도움말을 만들어요 | 파일 이름 하나를 받는 데도 준비하는 코드가 세 줄 필요해요 |
| 환경 변수 | 같은 값을 매번 적지 않아도 되고, 비밀 값이 명령에 남지 않아요 | `export`한 것을 잊으면 `--min`을 적지 않았는데도 상품이 빠져서 이유를 찾기 어려워요 |

### 선택 기준

| 받을 값 | 방법 | 예 |
| --- | --- | --- |
| 실행할 때마다 달라지고 꼭 필요한 값 | 인자 | 주문 파일 이름 |
| 가끔 바꾸는 조건 | 옵션 | `--min 5500`, `--total` |
| 내 터미널에서 늘 같은 값, 비밀 값 | 환경 변수 | `REPORT_MIN`, API 키 |

한 번 실행하고 지울 코드라면 파일 이름을 코드에 적어도 괜찮아요. 터미널을 쓰지 않는 동료에게 줄 프로그램이라면 웹 화면으로 만드는 편이 나아요.

## 실습

### 1. 폴더와 주문 파일 만들기

홈 폴더에서 시작해요. 한 줄이 주문 하나이고, 상품과 가격과 수량을 빈칸으로 띄워요.

```bash
cd ~
uv init --no-package shop-report
cd shop-report
echo "스프링노트 4500 2" > mon.txt
echo "볼펜 5000 1" >> mon.txt
echo "스프링노트 4500 2" >> mon.txt
echo "필통 5500 1" >> mon.txt
echo "볼펜 5000 3" > tue.txt
echo "스프링노트 4500 1" >> tue.txt
echo "필통 5500 2" >> tue.txt
echo "스프링노트 4500 3" > wed.txt
echo "필통 5500 두개" >> wed.txt
echo "볼펜 5000 2" >> wed.txt
cat mon.txt
```

월요일 주문 네 줄이 나오면 VS Code에서 File > Open Folder로 `shop-report` 폴더를 열어요. 명령은 이 폴더의 터미널에서 실행해요.

### 2. 파일 이름이 적힌 report.py 만들기

`report.py`를 새로 만들어요.

```python
def read_orders(lines):
    orders = []
    for line in lines:
        product, price, qty = line.split()
        orders.append((product, int(price), int(qty)))
    return orders

def sales_by_product(orders):
    sales = {}
    for product, price, qty in orders:
        sales[product] = sales.get(product, 0) + price * qty
    return sales

with open("mon.txt", encoding="utf-8") as f:
    orders = read_orders(f)
for product, won in sales_by_product(orders).items():
    print(product, won)
```

`with open(이름) as f:`는 파일을 열어 `f`에 담고, 안쪽 줄이 끝나면 닫아요. `for`로 `f`를 반복하면 한 줄씩 나와요. 괄호를 비운 `split()`은 빈칸으로 나누면서 줄 끝의 줄바꿈도 없애요.

`uv run report.py`를 실행하면 스프링노트 18000, 볼펜 5000, 필통 5500이 한 줄씩 나와요. 화요일 매출을 보려면 `"mon.txt"`를 `"tue.txt"`로 고치고 다시 실행해요. 명령은 똑같은데 볼펜이 15000으로 바뀌어요. 며칠 뒤에 이 명령을 다시 실행하면 어느 날 매출인지 코드를 열어야 알 수 있어요.

### 3. 파일 이름을 명령에서 받기

맨 위에 `import sys`를 추가하고, 파일을 여는 줄의 `"mon.txt"`나 `"tue.txt"`를 따옴표까지 지우고 `sys.argv[1]`로 바꿔요.

`uv run report.py mon.txt`와 `uv run report.py tue.txt`를 차례로 실행하면, 코드를 고치지 않아도 명령에 적은 날의 매출이 나와요. 파일 이름 없이 `uv run report.py`만 실행하면 `IndexError: list index out of range`로 멈춰요. `sys.argv`에 0번만 있고 1번이 없기 때문이에요.

### 4. argparse로 바꾸기

`import sys`를 `import argparse`로 바꿔요. 파일을 여는 줄의 `sys.argv[1]`은 `args.file`로 바꾸고, 그 줄 위에 세 줄을 적어요.

```python
parser = argparse.ArgumentParser(description="주문 파일을 읽어 상품별 매출을 출력해요")
parser.add_argument("file", help="주문 파일 이름")
args = parser.parse_args()
```

`uv run report.py tue.txt`의 결과는 전과 같아요. 파일 이름 없이 `uv run report.py`만 실행하면 `the following arguments are required: file`이라고 무엇이 빠졌는지 알려 줘요. `uv run report.py --help`도 실행해 보세요. 도움말을 출력하는 코드는 적지 않았는데, `description`과 `help`에 적은 문장이 나와요. `help`의 글을 바꾸고 다시 실행하면 도움말도 바뀌어요.

### 5. 옵션을 추가하고 main()으로 묶기

만 원 이상 팔린 상품만 보는 `--min`, 합계만 출력하는 `--total`을 추가해요. 명령줄을 다루는 줄은 모두 `main()` 안에 넣어요. `sales_by_product` 아래에 있던 줄을 모두 지우고 다음 코드를 적어요.

```python
def at_least(sales, minimum):
    return {product: won for product, won in sales.items() if won >= minimum}

def main():
    parser = argparse.ArgumentParser(description="주문 파일을 읽어 상품별 매출을 출력해요")
    parser.add_argument("file", help="주문 파일 이름")
    parser.add_argument("--min", type=int, default=0, help="이 금액 이상 팔린 상품만 출력해요")
    parser.add_argument("--total", action="store_true", help="합계만 출력해요")
    args = parser.parse_args()
    with open(args.file, encoding="utf-8") as f:
        orders = read_orders(f)
    sales = at_least(sales_by_product(orders), args.min)
    if args.total:
        print(sum(sales.values()))
    else:
        for product, won in sales.items():
            print(product, won)

if __name__ == "__main__":
    main()
```

`uv run report.py tue.txt --min 10000`을 실행하면 볼펜과 필통만, `uv run report.py tue.txt --total`을 실행하면 `30500`이 나와요. `--min 만원`처럼 글자를 적으면 `argument --min: invalid int value: '만원'`으로 멈춰요. `type=int,`를 지우고 `--min 10000`을 다시 실행하면 명령은 맞는데 `TypeError`로 멈춰요. 명령으로 들어온 `10000`이 글자라서 숫자와 비교하지 못해요. 확인했으면 되돌려요.

다른 파일에서 함수만 불러올 수 있는지도 확인해요. `try_min.py`를 만들어요.

```python
from report import at_least
print(at_least({"볼펜": 5000, "필통": 5500}, 5500))
```

`uv run try_min.py`를 실행하면 `{'필통': 5500}`이 나와요. 기준과 똑같은 5500원은 남아요. 명령줄 부분이 `main()` 밖에 있었다면 import하는 순간 `parse_args()`가 실행되어 usage를 출력하고 멈춰요.

### 6. 파이프로 받고 넘기기

파일 이름 자리에 `-`를 적으면 앞 명령의 출력을 읽게 해요. `import argparse` 아래에 `import sys`를 추가하고, `main()`에서 파일을 여는 두 줄을 다음처럼 바꿔요. `"file"` 줄의 `help`도 `"주문 파일 이름. -를 적으면 파이프로 받아요"`로 고쳐요.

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
    product, won = line.split()
    print("#" * (int(won) // 1000), product)
```

`cat mon.txt tue.txt | uv run report.py - --total`을 실행하면 이틀 치 합계 `59000`이 나와요. `cat mon.txt tue.txt | uv run report.py - | uv run bars.py`를 실행하면 스프링노트에 `#`이 22개, 볼펜에 20개, 필통에 16개 그려져요.

### 7. 틀린 줄이 섞여도 멈추지 않기

`uv run report.py wed.txt`를 실행하면 `두개` 때문에 `ValueError`로 멈춰서 나머지 두 줄의 매출도 못 봐요. `read_orders`를 다음처럼 바꿔서 틀린 줄은 `bad`에 모아요.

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

`isdecimal()`은 글자가 모두 숫자면 `True`예요. `strip()`은 앞뒤 빈칸과 줄바꿈을 없애요. 반환하는 값이 둘이 됐으니 `main()`에서 `orders =`으로 적은 두 곳을 `orders, bad =`로 고쳐요. 그 아래, `sales =` 줄 바로 위에 안내를 출력하는 두 줄을 추가해요.

```python
    for line in bad:
        print("건너뜀:", line)
```

`uv run report.py wed.txt`의 결과는 괜찮아 보여요. `uv run report.py wed.txt | uv run bars.py`는 `ValueError: too many values to unpack (expected 2, got 4)`로 멈춰요. `bars.py`가 `건너뜀: 필통 5500 두개`를 매출 줄로 받아 둘로 나누려 했기 때문이에요. 안내를 출력하는 줄을 `print("건너뜀:", line, file=sys.stderr)`로 고치고 같은 명령을 다시 실행해요. 안내는 화면에 나오고, 막대는 스프링노트와 볼펜 두 줄이 그려져요. `uv run report.py wed.txt > wed-report.txt`를 실행하고 `cat wed-report.txt`로 파일도 확인해요. 파일에는 매출 두 줄만 있어요.

### 8. 실패하면 종료 코드 1 남기기

없는 파일을 넣으면 `Traceback`이 길게 나와요. 안내 한 줄로 바꿔요. `import argparse` 아래에 `import os`를 추가하고, `main()`의 `else:`부터 세 줄을 다음처럼 바꿔요. `os.path.exists(이름)`은 그 파일이 있으면 `True`예요.

```python
    elif os.path.exists(args.file):
        with open(args.file, encoding="utf-8") as f:
            orders, bad = read_orders(f)
    else:
        print("파일이 없어요:", args.file, file=sys.stderr)
        return
```

`&&`는 앞 명령이 성공했을 때만 뒤 명령을 실행해요. 보냈다는 글이 나올지 먼저 예상하고 `uv run report.py sun.txt > sun-report.txt && echo "보고서를 보냈어요"`를 실행해요. 파일이 없는데도 `보고서를 보냈어요`가 나와요. `uv run report.py sun.txt`를 실행하고 바로 `echo $?`를 실행하면 종료 코드가 `0`이에요. `return`을 `sys.exit(1)`로 바꾸고 세 명령을 다시 실행하면, 보냈다는 글이 없고 종료 코드는 `1`이에요.

### 9. 환경 변수로 기본값 정하기

`main()`의 `--min` 줄을 다음처럼 고쳐요.

```python
    parser.add_argument("--min", type=int, default=os.environ.get("REPORT_MIN", "0"),
                        help="이 금액 이상 팔린 상품만 출력해요")
```

`export`한 값은 이 터미널에서 뒤에 실행하는 명령에 모두 적용돼요. `unset`은 지우는 명령이에요.

```bash
export REPORT_MIN=10000
uv run report.py mon.txt
uv run report.py mon.txt --min 5500
unset REPORT_MIN
uv run report.py mon.txt
```

첫째는 스프링노트만, 둘째는 필통까지, 셋째는 세 상품이 모두 나와요. 여기까지 고친 파일이 [완성한 report.py](./examples/shop-report/report.py)와 같은지 비교해요. 빈 줄 수는 달라도 괜찮아요.

### 10. 비밀 값은 있는지만 확인하기

`key_check.py`를 만들어요. 다음에 API 키를 쓸 때 맨 앞에 두는 확인 코드예요.

```python
import os
import sys
key = os.environ.get("SHOP_API_KEY")
if not key:
    print("SHOP_API_KEY가 없어요", file=sys.stderr)
    sys.exit(1)
print("SHOP_API_KEY가 있어요")
```

값을 적을 `.env`를 만들기 전에 Git에서 제외해요. `uv init`이 만든 `.gitignore`에는 `.env`가 없어요.

```bash
echo ".env*" >> .gitignore
echo '!.env.example' >> .gitignore
echo "SHOP_API_KEY=" > .env.example
```

VS Code에서 `.env` 파일을 새로 만들고 `SHOP_API_KEY=demo-secret-123` 한 줄을 적어 저장해요. 지어낸 연습용 값이에요. `echo`로 만들면 값이 터미널 기록에 남아요.

이제 `uv run --env-file .env key_check.py`를 실행하면 `SHOP_API_KEY가 있어요`, `uv run key_check.py`를 실행하면 `SHOP_API_KEY가 없어요`가 나와요. 파이썬은 `.env`를 자동으로 읽지 않아서 `--env-file`로 알려 줘야 해요. `git status --short`의 목록에 `.env.example`은 있고 `.env`는 없어요. 비밀 값을 나누고 지키는 방법은 [터미널과 Git 17강](../125-secrets-sharing)에 있어요.

### 11. 사흘 치를 한 줄로

`cat mon.txt tue.txt wed.txt | REPORT_MIN=20000 uv run report.py - | uv run bars.py`를 실행하면 다음 결과가 나와요.

```
건너뜀: 필통 5500 두개
#################################### 스프링노트
############################## 볼펜
```

필통은 월요일과 화요일을 합쳐 16500원이라 빠졌어요. `shop-report` 폴더는 다음 강의에서 이어 쓰니 지우지 마세요. 막히면 완성 파일과 비교해요. [report.py](./examples/shop-report/report.py), [bars.py](./examples/shop-report/bars.py), [key_check.py](./examples/shop-report/key_check.py), [try_min.py](./examples/shop-report/try_min.py), [mon.txt](./examples/shop-report/mon.txt), [tue.txt](./examples/shop-report/tue.txt), [wed.txt](./examples/shop-report/wed.txt)

## 명령어 요약

| 쓰는 말 | 하는 일 |
| --- | --- |
| `앞 \| 뒤` | 앞의 표준 출력을 뒤의 표준 입력으로 넘겨요 |
| `앞 && 뒤` | 앞이 0으로 끝나면 뒤를 실행해요 |
| `echo $?` | 바로 앞 명령의 종료 코드를 출력해요 |
| `이름=값 명령`, `export 이름=값`, `unset 이름` | 환경 변수를 그 명령에만 적용하기, 이 터미널에 저장하기, 지우기 |
| `uv run --env-file .env 파일.py` | `.env`를 읽어 환경 변수로 넣고 실행해요 |

## 문제 해결

| 보이는 것 | 원인 | 해결 |
| --- | --- | --- |
| `the following arguments are required: file` | 파일 이름을 적지 않았어요 | 이름이나 `-`를 적어요 |
| 아무것도 안 나오고 멈춰 있어요 | `-`만 적고 파이프가 없어서 키보드 입력을 기다려요 | `Ctrl+C`로 나와서 `cat 파일 \|`을 앞에 추가해요 |
| `too many values to unpack` | 안내가 결과에 섞였어요 | 안내를 출력하는 `print`에 `file=sys.stderr`를 추가해요 |
| 파일이 있는데 `파일이 없어요`가 나와요 | 다른 폴더에서 실행했어요 | `cd ~/shop-report`로 옮겨요 |
| `건너뜀:`에 주문 두 개가 붙어 나와요 | 앞 파일의 마지막 줄 끝에 줄바꿈이 없어요 | 마지막 줄 끝에서 `Enter`를 누르고 저장해요 |
| 실패했는데 `echo $?`가 0이에요 | 파이프로 연결하면 맨 뒤 프로그램의 번호가 남아요. `echo $?`를 두 번 실행하면 앞의 `echo`가 남긴 0이 나와요 | 그 명령만 따로 실행하고 바로 한 번 확인해요 |
| `REPORT_MIN`을 못 찾는다는 `command not found` | 등호 양쪽에 빈칸을 뒀어요 | `REPORT_MIN=10000`처럼 붙여 써요 |
| `볼펜`이 `蹂쇳렂`처럼 깨져 나와요 | Windows에서 파이썬 3.14 이하가 파이프의 한글을 다른 방식으로 읽었어요 | `export PYTHONUTF8=1`을 실행하고 다시 해요 |

## 강사용

<details>
<summary>파일 구조와 다시 만드는 법</summary>

단계마다의 `report.py` 코드는 `tools/stages.py`에 있고, 슬라이드와 실습 셀과 `examples/shop-report/`가 모두 그 코드를 써요. `tools/demo.py`는 장면을 실제로 실행해서 `tools/out/`에 남기고, `--check`를 붙이면 그 결과가 지금도 같은지 확인해요. `tools/gen.py`는 슬라이드를, `tools/practice.py`는 실습 셀을 만들어요. 터미널 출력은 2026-12-23 macOS에서 uv 0.14.0, 파이썬 3.15.3으로 실행했어요. 파이썬 3.14.11로도 실행해 보니 첫 `uv run`이 출력하는 버전 줄만 달랐어요. 2026-12-30에 예제를 온라인 문구 쇼핑몰로 바꾸면서 Linux의 uv 0.11.32, 파이썬 3.13.18로 모든 장면을 다시 실행했어요. 파이썬 3.13에서 달라지는 세 줄(버전 줄, `ls` 목록의 모양, `too many values to unpack` 뒤의 `got 4`)은 3.15.3의 출력을 그대로 두었어요. 실제 터미널에서는 파이썬 3.14부터 argparse의 도움말과 오류에 색이 들어가요. 슬라이드에는 색을 뺀 글자를 실었어요. Windows는 영어 Windows Server 2025의 Git Bash에서 파이썬 3.15.3으로 바꾸기 전 예제를 따라 했고 결과가 같았어요. 한글이 깨지는 모습은 그 Windows의 파이썬 3.14.11을 한국어 코드 페이지(949)로 바꿔 재현했고, `PYTHONUTF8=1`로 해결되는 것까지 확인했어요. 한국어 Windows에서는 실행해 보지 못했어요. 파이썬 3.15부터는 UTF-8이 기본이에요.

```bash
python3 tools/demo.py /tmp/shop-demo --check
python3 tools/gen.py slides && node ../tools/build_player.js slides python-cli-slides.html
python3 tools/practice.py
```

확인한 문서(2026-12-23): [argparse](https://docs.python.org/3/library/argparse.html), [sys](https://docs.python.org/3/library/sys.html), [os.environ](https://docs.python.org/3/library/os.html#os.environ), [명령줄과 환경 변수](https://docs.python.org/3/using/cmdline.html), [파이썬 3.15의 새 기능](https://docs.python.org/3/whatsnew/3.15.html), [uv의 .env 파일](https://docs.astral.sh/uv/concepts/configuration-files/)

</details>

---

<!-- curriculum:nav -->

[← 이전: 파이썬 프로그래밍 17강 · 미니 프로젝트: 장바구니 만들기](../28-python-modules) · [커리큘럼](../README.md) · [다음: 파이썬 프로그래밍 19강 · pytest로 코드 확인하기 →](../176-pytest)

<!-- /curriculum:nav -->
