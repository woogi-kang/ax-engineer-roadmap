# 175 파이썬 명령줄 도구 범위

175 `python-cli`(파이썬 명령줄 도구, 파이썬 프로그래밍 18강)는 주문 파일을 읽어 메뉴별 매출을 찍는 `report.py` 하나를 끝까지 키워요. "파일 이름이 코드에 박혀 있어서 다른 파일로 돌리려면 코드를 고쳐야 한다"는 불편에서 시작해 옵션, 도움말, 표준 입력, 표준 오류, 종료 코드, 환경 변수를 하나씩 더해요.

## 끝나면 할 수 있는 일

- 코드를 고치지 않고 명령 뒤의 글로 파일 이름과 조건을 바꿔요.
- `argparse`로 인자, 값을 받는 옵션, 값 없는 옵션을 만들고 `--help`를 읽어요.
- 파이프로 받은 글을 읽고, 결과는 표준 출력으로, 안내와 오류는 표준 오류로 보내요.
- 실패했을 때 0이 아닌 종료 코드를 남기고 `echo $?`와 `&&`로 확인해요.
- 자주 쓰는 값과 비밀 값을 환경 변수로 받고, 값을 화면에 찍지 않아요.

## 앞에서 배운 것

- 리스트와 튜플, `split()`(2강), 딕셔너리 `items()` `get()`(4강), `if`(6강), `for`와 `continue`(7강), `def`와 `return a, b`(8강), 컴프리헨션(12강), 모듈과 `if __name__ == "__main__":`(17강), `uv init --no-package`와 `uv run`(터미널과 Git 10강), `cat` `echo` `>` `>>`(터미널과 Git 1강).
- 여기서 처음 나와서 한 줄로 뜻을 적는 것: `with open(..., encoding="utf-8")`(예외와 함께 FastAPI 1강에서 다시 배워요), `isdecimal()`, `strip()`, `os.path.exists()`.
- `sys.argv`, `argparse`, `|`, `&&`, `sys.stdin`, `sys.stderr`, `echo $?`, `sys.exit()`, `os.environ`, `export`는 이 강의가 처음이에요. 뒤의 MCP, 에이전트, 평가 강의가 이 말들을 그대로 써요.

## 다루는 것

- `sys.argv`가 글자 리스트라는 것과 빼먹었을 때의 `IndexError`.
- `argparse`: `ArgumentParser(description=...)`, `add_argument("file")`, `--min`(`type=int`, `default`), `--total`(`action="store_true"`), 저절로 생기는 `--help`, 잘못 쳤을 때의 usage와 종료 코드 2.
- `-`를 적으면 표준 입력에서 읽기, 프로그램 세 개를 잇는 파이프.
- 틀린 줄 하나 때문에 멈추는 장면, 안내를 표준 출력으로 보냈다가 뒤 프로그램 `bars.py`가 멈추는 장면, `file=sys.stderr`로 고치기.
- 실패했는데 종료 코드가 0이라 `&&` 뒤가 실행되는 장면과 `sys.exit(1)`. 0은 잘 끝남, 1은 파일 없음, 2는 명령을 잘못 침.
- `REPORT_MIN` 환경 변수, 옵션이 환경 변수보다 먼저라는 순서, 비밀 값 `CAFE_API_KEY`를 `.env`와 `uv run --env-file .env`로 넘기고 있는지만 찍기.

## 다루지 않는 것

- `try`와 `except`, 파일에 쓰기, JSON(FastAPI 1강). 틀린 줄과 없는 파일은 `if`로 먼저 물어봐요.
- 하위 명령(`git add`처럼 두 단계 이름), 짧은 옵션 `-m`, `choices`, `nargs`, `typer`와 `click`, 색 넣기, `pyproject.toml`로 명령 만들기.
- 로그 모듈, `2>`와 `2>&1`, `set -o pipefail`, 신호와 Ctrl+C 처리.
- 비밀 값이 Git에 올라갔을 때 할 일(터미널과 Git 17강), `python-dotenv`(LangChain·LangGraph 7강에서 `--env-file`로 이어 써요).
- 테스트 작성. 다음 강의 몫이에요.

## 다음 강의로 넘기는 모양

`examples/shop-report/report.py`에서 계산 함수 `read_orders(lines)`(주문 목록과 틀린 줄 목록을 돌려줘요), `sales_by_product(orders)`, `at_least(sales, minimum)`(경계값을 포함해요)는 파일을 열거나 화면에 찍지 않아요. 파일 열기, 찍기, 종료 코드는 모두 `main()`에 있어서 `from report import at_least`로 함수만 꺼내 쓸 수 있어요.

## 근거

- 터미널 출력은 2026-12-23 macOS에서 `tools/demo.py`로 uv 0.14.0과 파이썬 3.15.3에서 실제로 실행했어요. 파이썬 3.14.11에서도 돌렸고, 첫 `uv run`이 찍는 버전 줄만 달랐어요. 이 함수들의 코드는 단계마다 `tools/stages.py`에 있어요.
- argparse, sys, os, 명령줄 환경 변수는 docs.python.org의 3.15.3 문서와 3.15의 새 기능 문서를, `--env-file`의 순서는 docs.astral.sh/uv를 2026-12-23에 확인했어요.
- Windows는 2026-12-23에 영어 Windows Server 2025의 Git Bash에서 돌렸어요. 파이썬 3.14 이하에서 한글이 깨지는 모습은 파이썬의 코드 페이지를 949로 바꿔 흉내 냈어요. 한국어 Windows에서는 돌려 보지 못했어요.
