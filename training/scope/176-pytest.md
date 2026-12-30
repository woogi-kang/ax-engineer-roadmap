# 176 pytest로 코드 확인하기 범위

176 `pytest`(pytest로 코드 확인하기, 파이썬 프로그래밍 19강)는 "눈으로 두 번 찍어 봤는데 맞았다"가 놓치는 자리에서 시작해요. 낼 돈을 돌려주는 함수 `pay(total)`에 테스트를 붙이고, 실패 화면을 읽어 고친 다음, 18강에서 만든 `report.py`를 동료가 망가뜨린 장면을 테스트로 찾아요.

## 끝나면 할 수 있는 일

- `test_`로 시작하는 함수에 `assert`로 약속을 적고 `uv run pytest`로 돌려요.
- 실패 화면에서 틀린 테스트, 멈춘 줄, 나온 값과 적은 값을 찾아 말해요.
- 함수가 틀렸는지 테스트가 틀렸는지 약속을 보고 정해요.
- `parametrize`로 값만 바꿔 여러 번 돌리고, 경계 양쪽 값을 골라요.
- 오류가 나야 맞는 경우를 `pytest.raises`로 확인해요.
- 고장 난 코드를 테스트로 찾아 고치고, `uv run pytest && git commit`으로 통과할 때만 저장해요.

## 앞에서 배운 것

- `if`와 비교(6강), 튜플을 도는 `for`(7강), 함수와 `return`(8강), 딕셔너리(4강), `@property`처럼 함수 위에 `@`를 붙이는 줄(16강), `from 파일 import 함수`(17강), `uv init --no-package`, `uv add`, `uv run`(터미널과 Git 10강), 커밋(터미널과 Git 2강).
- 18강에서 배운 것: `report.py`의 `read_orders`, `sales_by_product`, `at_least`, 종료 코드와 `echo $?`, `&&`. 18강을 건너뛰었으면 `examples/start/`의 파일로 시작해요. 종료 코드와 `&&`는 여기서도 한 줄로 뜻을 적어요.
- 여기서 처음 나와서 한 줄로 뜻을 적는 것: `raise ValueError("...")`(FastAPI 1강에서 `try`, `except`와 함께 배워요).

## 다루는 것

- `print`로 찍어 보기의 한계, `assert`가 맞으면 조용하고 틀리면 `AssertionError`로 멈추는 것.
- `uv add --dev pytest`와 `[dependency-groups]`, `test_*.py`와 `test_`로 시작하는 함수 이름, 이름이 틀렸을 때의 `no tests ran`(종료 코드 5).
- 실패 화면을 아래에서 위로 읽기: 마지막 줄의 개수, `short test summary info`, `>` 줄, `E` 줄.
- 경계값: 딱 그 값과 하나 아래. 통과한 테스트가 말해 주지 않는 것(없는 값은 모름).
- `for`로 돌리면 첫 실패에서 멈추는 장면과 `@pytest.mark.parametrize`, 이름 하나만 골라 돌리기(대괄호 때문에 큰따옴표).
- `pytest.raises(ValueError)`, `DID NOT RAISE`, `pytest.raises(Exception)`이 오타를 숨기는 장면.
- 이미 도는 코드에 테스트를 먼저 붙이고, 고친 뒤 다시 돌려 망가진 자리를 찾기. `uv run pytest && git commit`.

## 다루지 않는 것

- fixture, `conftest.py`, `tmp_path`, `capsys`, `monkeypatch`, 가짜 객체(mock), 테스트 클래스, `skip`과 `xfail`, 커버리지, `unittest`, `pytest-xdist` 같은 플러그인.
- `main()`과 명령줄 전체를 돌리는 테스트, DB나 서버가 필요한 테스트(FastAPI 과목 몫이에요).
- 실수 비교 `pytest.approx`, `parametrize`의 `ids`와 겹쳐 쓰기, 한글 값이 이름에서 `\uXXXX`로 바뀌는 것.
- `tests/` 폴더로 나누기는 문제 해결 표에서 한 줄로만 적어요. `pythonpath` 설정은 다루지 않아요.
- GitHub Actions에서 자동으로 돌리기.

## 다음 강의로 넘기는 모양

`examples/shop-report/`에 `price.py`(`pay(total)`), `test_price.py`(6개), `report.py`(18강 끝 모양에 함수마다 주석 한 줄을 더한 것), `test_report.py`(3개)가 있어요. 계산은 18강 끝 모양과 같아요. AX 코드 랩은 같은 `uv run pytest`로 돌고, `AX_LAB_TARGET=starter`를 앞에 붙여 채울 코드를 시험해요(AX 실습 준비).

## 근거

- 터미널 출력은 2026-12-23 macOS에서 `tools/demo.py`로 uv 0.14.0, 파이썬 3.15.3, pytest 9.2.0에서 실제로 실행했어요. 파이썬 3.14.11에서도 돌렸고, 버전을 적은 줄, 파일 경로, 커밋 번호, `No module named 'price'` 뒤에 3.15가 붙이는 `Did you mean: 'trace'?`만 달랐어요.
- 브라우저 실습 칸은 Pyodide(파이썬 3.14)에 들어 있는 pytest 9.0.2로 돌아요. 칸의 코드를 `test_price.py`로 저장하고 진짜 `pytest.main`을 불러요. 맞는 답과 틀린 답의 출력이 pytest 9.2.0을 명령으로 돌린 것과 같은지 `tools/practice.py`가 확인해요.
- pytest의 이름 규칙, 종료 코드, `parametrize`, `raises`는 docs.pytest.org의 9.2 문서를, `--dev`는 docs.astral.sh/uv를 2026-12-23에 확인했어요.
- Windows는 2026-12-23에 영어 Windows Server 2025의 Git Bash에서 돌렸어요. 한국어 Windows에서는 돌려 보지 못했어요.
