# 파이썬 프로그래밍 16강 · 캡슐화와 property

> 회원 포인트는 `add()`로만 적립하기로 했는데, 다른 파일에서 `kim.points = -5`를 실행해 포인트가 음수가 됐어요. 이번 강의에서는 메서드로만 속성을 바꾸게 해서 잘못된 값이 저장되지 않게 해요. 밑줄 하나 `_`와 밑줄 두 개 `__`의 차이를 확인하고, getter와 setter, `@property`로 값을 검사한 뒤에 저장해요. 13~15강에서 만든 회원 클래스 `Member`를 이어서 써요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/27-python-encapsulation/python-encapsulation-slides.html) · [PDF 받기](https://axroadmap.com/decks/27-python-encapsulation/python-encapsulation-slides.pdf) | [파이썬 프로그래밍 15강 · 상속과 클래스 변수](../26-python-inheritance) | [파이썬 프로그래밍 17강 · 미니 프로젝트: 장바구니 만들기](../28-python-modules) |

<!-- /curriculum:top -->

## 학습 목표

이 챕터를 마치면 다음을 할 수 있어요.

- `self._points`처럼 밑줄 하나를 붙여 클래스 안에서만 쓰는 속성이라고 표시해요.
- `self.__password`가 `_Secret__password`라는 이름으로 저장되는 것을 `__dict__`로 확인해요.
- 밑줄 두 개를 붙여도 `mypass._Secret__password`로 읽을 수 있다는 것을 알고, 밑줄을 쓰는 이유를 설명해요.
- `get_password()`로 값을 읽고, `set_password(new)`로 검사한 값만 저장해요.
- `@property`와 `@password.setter`로 메서드를 속성처럼 괄호 없이 써요.
- 자식 클래스에서 `__` 속성을 찾지 못하는 오류와 property에 괄호를 붙여서 나는 오류를 읽고 고쳐요.

## 시작하기 전에

| 할 일 | 챕터 |
| --- | :---: |
| `class`, `__init__`, `self`, 메서드 | 13강 |
| `__str__`, 메서드로 상태 바꾸기와 `if`로 막기 | 14강 |
| 상속, 클래스 변수 | 15강 |
| 딕셔너리 `{키: 값}` | 4강 |
| `if`, `else`, 범위 `1000 <= new <= 9999` | 6강 |

## 구성

| 파트 | 쪽 | 내용 |
| --- | :---: | --- |
| 들어가기 | 1–3 | 표지, 오늘의 순서, `basics.ipynb` 다시 열기 |
| 1. 왜 필요한가 | 4–5 | 회원 포인트를 밖에서 100, -5로 바꾸기, 속성은 클래스 안에 두고 메서드로 바꾸는 구조 그림 |
| 2. 밑줄 하나 `_` | 6–8 | `_points`와 `count()`, 안에서만 쓴다는 표시, 밖에서 바꿔도 오류가 나지 않는 것 확인 |
| 3. 밑줄 두 개 `__` | 9–13 | 밖에서 `AttributeError`, 안의 메서드에서는 그대로, `__dict__`로 본 저장된 이름, `_Secret__password`로 읽기, 눌러 보기(저장된 이름과 밖에서 읽을 이름) |
| 4. getter와 setter | 14–18 | getter, 검사하는 setter, `@property`, `@password.setter`, 다섯 가지 비교표 |
| 5. 오류와 함정 | 19–22 | 밖에서 `__password = 0`, 자식 클래스의 `__points`, property에 괄호, setter 없는 property |
| 6. 실습 | 23–26 | 10점까지만 적립하는 회원 두 장, 관리자 비밀번호 두 장 |
| 정리 | 27–28 | 막힐 때, 한 장 요약 |

## 핵심 개념

### 실무 상황 (4쪽)

한 회원의 포인트가 -5점으로 표시됐어요. 적립 메서드 `add()`는 1점씩 더하기만 해서 음수가 나올 수 없어요. 코드를 찾아보니 환불을 처리하는 다른 파일에서 `points`에 값을 직접 저장하고 있었어요.

```python
kim = Member("kim")
kim.add()
kim.points = -5
print(kim.name, kim.points)    # kim -5
```

지금까지 만든 클래스에서는 어느 파일에서든 속성을 이렇게 바꿀 수 있어요. 포인트가 틀린 원인을 찾으려면 `points`에 값을 저장하는 코드를 파일마다 확인해야 해요.

### 배우는 내용 (5쪽)

캡슐화(encapsulation)는 속성과 그 속성을 다루는 메서드를 클래스 하나에 묶고, 클래스 밖에서는 메서드로만 값을 바꾸게 하는 방법이에요.

먼저 속성 이름 앞에 밑줄을 붙여 클래스 안에서만 쓰는 속성이라고 표시해요. 그다음 값을 검사한 뒤에 저장하는 메서드를 만들고, `@property`로 그 메서드를 속성처럼 쓰는 방법을 배워요. 실습에서는 10점까지만 적립되는 회원 클래스와, 지금 비밀번호를 알아야 새 비밀번호로 바꿀 수 있는 관리자 클래스를 만들어요.

### 필요한 이유 (15쪽)

네 자리 비밀번호를 저장하는 클래스에 실수로 12를 넣었을 때의 결과예요.

| 12를 저장하는 코드 | 실행한 뒤의 비밀번호 |
| --- | --- |
| `mypass.password = 12` | `12` |
| `mypass.set_password(12)` | `1234` 그대로예요. "비밀번호는 네 자리 숫자예요"가 출력돼요 |

`set_password`에는 네 자리인지 검사하는 `if`가 들어 있어요. 속성을 직접 바꾸는 코드가 여러 파일에 있으면 파일마다 같은 검사를 넣어야 하고, 한 곳만 빠뜨려도 12가 저장돼요. 메서드로만 바꾸면 검사는 한 번만 적으면 되고, 비밀번호를 여섯 자리로 늘릴 때도 `set_password`만 고치면 돼요.

### 밑줄로 안에서만 쓰는 속성 표시하기 (6~12쪽)

| 클래스 안에 적은 이름 | 저장된 이름 | 클래스 밖에서 읽을 때 |
| --- | --- | --- |
| `self.password` | `password` | `mypass.password`로 읽어요 |
| `self._password` | `_password` | `mypass._password`로 읽을 수 있어요 |
| `self.__password` | `_Secret__password` | `mypass.__password`는 `AttributeError`가 나요 |

밑줄 하나는 클래스 안에서만 쓰는 속성이라는 표시예요. 밖에서 값을 바꿔도 오류가 나지 않지만, 밑줄로 시작하는 이름은 밖에서 쓰지 않는 것이 파이썬의 관례예요.

밑줄 두 개를 붙이면 파이썬이 이름 앞에 `_클래스이름`을 더해서 저장해요. 이 동작을 이름 바꾸기(name mangling)라고 해요. 클래스 안의 메서드에서는 `self.__password`를 그대로 쓰면 되고, 밖에서 같은 이름으로 읽으면 오류가 나요. `mypass._Secret__password`라고 적으면 밖에서도 읽을 수 있어서 비밀을 지키는 용도로는 쓸 수 없어요. 저장된 이름은 `print(mypass.__dict__)`로 확인해요.

### 값을 검사하고 저장하기 (14~15쪽)

값을 반환하는 메서드를 getter, 값을 바꾸는 메서드를 setter라고 불러요. setter 안에 `if`를 넣으면 조건에 맞는 값만 저장할 수 있어요.

```python
def get_password(self):
    return self.__password

def set_password(self, new):
    if 1000 <= new <= 9999:
        self.__password = new
    else:
        print("비밀번호는 네 자리 숫자예요")
```

### property로 속성처럼 쓰기 (16~17, 21~22쪽)

메서드 위에 `@property`를 붙이면 괄호 없이 값을 읽을 수 있어요. 같은 이름의 메서드를 하나 더 만들고 `@password.setter`를 붙이면 `=`로 저장할 때도 검사해요.

| 하는 일 | getter와 setter | property |
| --- | --- | --- |
| 읽기 | `mypass.get_password()` | `mypass.password` |
| 바꾸기 | `mypass.set_password(5678)` | `mypass.password = 5678` |

setter를 만들지 않으면 읽기 전용 속성이 돼요. 실습의 회원 클래스는 `points`를 읽기 전용으로 만들어서, 환불 코드가 `kim.points = -5`를 실행하면 `AttributeError`가 나요. 이때 나온 오류 기록에는 포인트를 직접 바꾸려던 파일과 줄 번호가 적혀 있어요.

### 자식 클래스와 함께 쓰기 (19~20쪽)

밑줄 두 개로 적은 속성은 자식 클래스의 메서드에서도 찾지 못해요. 부모 `Member`에 적은 `__points`는 `_Member__points`로 저장되는데, 자식 `VipMember`에 적은 `__points`는 `_VipMember__points`로 바뀌기 때문이에요. 부모와 자식이 함께 쓰는 속성은 `_points`처럼 밑줄 하나로 적어요.

밖에서 `mypass.__password = 0`을 실행하면 오류 없이 `__password`라는 새 속성이 생겨요. 클래스 밖에서는 이름이 바뀌지 않아서, 메서드가 읽는 `_Secret__password`는 1234 그대로예요.

### 장단점

| 방법 | 장점 | 단점 |
| --- | --- | --- |
| 밑줄 없는 속성 | 메서드를 따로 만들지 않아도 돼요 | 검사 없이 음수나 글자도 저장돼요 |
| 밑줄 하나 | 자식 클래스에서도 같은 이름으로 써요 | 밖에서 값을 바꿔도 오류가 나지 않아요 |
| 밑줄 두 개 | 자식 클래스가 같은 이름을 써도 부모의 속성을 덮어쓰지 않아요 | 자식 클래스에서 쓸 수 없고, 오류 메시지에 `_VipMember__points`처럼 바뀐 이름이 나와요 |
| getter와 setter | 괄호가 있어서 메서드가 실행된다는 걸 알 수 있어요 | 값을 읽고 바꿀 때마다 `get_`, `set_`과 괄호를 적어야 해요 |
| `@property` | 속성으로 쓰던 값에 검사를 추가해도 `mypass.password`로 읽는 코드는 그대로예요 | `mypass.password = 12`만 봐서는 검사가 실행되는지 알 수 없어요 |

### 선택 기준 (18쪽)

| 속성의 특징 | 방법 | 예 |
| --- | --- | --- |
| 밖에서 바꿔도 문제가 없어요 | 밑줄 없는 속성 | 회원 이름, 상품 설명 |
| 클래스 안에서만 쓰고, 자식 클래스도 써요 | 밑줄 하나 | VIP 회원도 함께 쓰는 포인트 |
| 자식 클래스의 속성과 이름이 겹치면 안 돼요 | 밑줄 두 개 | 다른 개발자가 상속해서 쓰는 클래스의 내부 값 |
| 저장하기 전에 검사해야 해요 | `@property`와 setter | 네 자리 비밀번호, 0 이상인 재고 |
| 밖에서는 읽기만 해야 해요 | setter 없는 `@property` | 적립한 포인트 |

모든 속성에 getter와 setter를 만들 필요는 없어요. 밑줄 없는 속성으로 시작하고, 검사가 필요해진 속성만 property로 바꿔요.

## 실습

VS Code에서 `hello-uv` 폴더를 열고 `basics.ipynb`를 열어요. 아래 코드를 셀 하나에 한 덩어리씩 적고 `Shift+Enter`로 실행해요. 주석(`#` 뒤)은 실제 출력이에요.

### 1. 밑줄 하나 `_`

```python
class Member:
    def __init__(self, name):
        self.name = name
        self._points = 0

    def add(self):
        self._points = self._points + 1

    def count(self):
        return self._points

kim = Member("kim")
kim.add()
kim.add()
print(kim.count())
# 2
```

```python
kim._points = 100
print(kim.count())
# 100
```

### 2. 밑줄 두 개 `__`와 저장된 이름

```python
class Secret:
    def __init__(self):
        self.__password = 1234

    def check(self, pw):
        return self.__password == pw

mypass = Secret()
print(mypass.check(1234))
print(mypass.check(1111))
# True
# False
```

```python
print(mypass.__password)
# AttributeError: 'Secret' object has no attribute '__password'
```

```python
print(mypass.__dict__)
print(mypass._Secret__password)
# {'_Secret__password': 1234}
# 1234
```

### 3. getter와 setter

```python
class Secret:
    def __init__(self):
        self.__password = 1234

    def get_password(self):
        return self.__password

    def set_password(self, new):
        if 1000 <= new <= 9999:
            self.__password = new
        else:
            print("비밀번호는 네 자리 숫자예요")

mypass = Secret()
mypass.set_password(12)
print(mypass.get_password())
mypass.set_password(5678)
print(mypass.get_password())
# 비밀번호는 네 자리 숫자예요
# 1234
# 5678
```

### 4. `@property`와 `@password.setter`

```python
class Secret:
    def __init__(self):
        self.__password = 1234

    @property
    def password(self):
        return self.__password

    @password.setter
    def password(self, new):
        if 1000 <= new <= 9999:
            self.__password = new
        else:
            print("비밀번호는 네 자리 숫자예요")

mypass = Secret()
mypass.password = 12
print(mypass.password)
mypass.password = 5678
print(mypass.password)
# 비밀번호는 네 자리 숫자예요
# 1234
# 5678
```

### 5. 실습: 10점까지만 적립하는 회원

```python
class Member:
    goal = 10

    def __init__(self, name):
        self.name = name
        self.__points = 0

    def add(self):
        if self.__points < Member.goal:
            self.__points = self.__points + 1

    @property
    def points(self):
        return self.__points

    def __str__(self):
        return f"{self.name}: 적립 {self.__points}/{Member.goal}점"

kim = Member("kim")
for i in range(12):
    kim.add()
print(kim)
print(kim.points)
# kim: 적립 10/10점
# 10
```

### 6. 실습: 관리자 비밀번호

```python
class Admin:
    def __init__(self, password):
        self.__password = password

    def login(self, pw):
        if pw == self.__password:
            print("관리자 화면을 열어요")
        else:
            print("비밀번호가 틀렸어요")

    def change(self, old, new):
        if old == self.__password:
            self.__password = new
            print("비밀번호를 바꿨어요")
        else:
            print("지금 비밀번호가 틀려서 못 바꿔요")

admin = Admin(1234)
admin.login(1111)
admin.change(1111, 5678)
admin.change(1234, 5678)
admin.login(5678)
# 비밀번호가 틀렸어요
# 지금 비밀번호가 틀려서 못 바꿔요
# 비밀번호를 바꿨어요
# 관리자 화면을 열어요
```

다 했으면 `Ctrl+S`(Mac `Cmd+S`)로 저장해요.

## 명령어 요약

| 코드 | 하는 일 |
| --- | --- |
| `self._points = 0` | 클래스 안에서만 쓰는 속성이라고 표시해요. 밖에서 바꿔도 오류는 나지 않아요 |
| `self.__password = 1234` | `_Secret__password`라는 이름으로 저장돼요 |
| `mypass.__dict__` | 객체에 저장된 속성 이름과 값을 확인해요 |
| `mypass._Secret__password` | 저장된 이름으로 밖에서 읽어요. 수업에서 확인할 때만 써요 |
| `def get_password(self):` | 값을 반환하는 메서드 (getter) |
| `def set_password(self, new):` | 값을 검사하고 저장하는 메서드 (setter) |
| `@property` | 메서드를 괄호 없이 속성처럼 읽어요 |
| `@password.setter` | `mypass.password = 값`으로 저장할 때 검사해요 |

## 문제 해결

| 메시지 | 원인 | 해결 |
| --- | --- | --- |
| `AttributeError: 'Secret' object has no attribute '__password'` | 밑줄 두 개로 적은 속성을 밖에서 그 이름으로 읽었어요 | 클래스에 getter나 `@property`를 만들어서 읽어요 |
| `AttributeError: 'VipMember' object has no attribute '_VipMember__points'` | 자식 클래스에서 부모의 `__points`를 썼어요. 자식 안에서는 `_VipMember__points`로 바뀌어요 | 부모와 자식이 함께 쓰는 속성은 `self._points`로 적어요 |
| `TypeError: 'int' object is not callable` | property에 괄호를 붙였어요 (`kim.points()`) | 괄호를 빼요 (`kim.points`) |
| `AttributeError: property 'points' of 'Member' object has no setter` | setter 없는 property에 `=`로 저장했어요 | 밖에서 바꿔야 하는 값이면 `@points.setter`나 `add()` 같은 메서드를 만들어요 |
| `RecursionError: maximum recursion depth exceeded` | `@property`나 setter 안에서 `self.password`를 써서 자기 자신을 계속 호출했어요 | 안에서는 `self.__password`를 읽고 바꿔요 |
| 밖에서 `mypass.__password = 0`을 실행했는데 비밀번호가 그대로예요 | 클래스 밖에서는 이름이 바뀌지 않아서 `__password`라는 새 속성이 생겼어요 | `print(mypass.__dict__)`로 속성 이름을 확인하고 setter로 바꿔요 |
| `_points`를 밖에서 바꿨는데 오류가 나지 않아요 | 밑줄 하나는 표시일 뿐이고 파이썬이 막지는 않아요 | 밖에서는 메서드로만 바꿔요 |

원인을 모르겠으면 `print(객체.__dict__)`로 저장된 이름과 값을 확인하세요.

## 강사용

<details>
<summary>파일 구조와 다시 만드는 법</summary>

```
slides/
  deck.json        슬라이드 순서와 파트 구분 (gen.py가 만들어요)
  *.html           한 장에 한 파일 (1920×1080, 발표자 노트는 <aside>)
tools/
  gen.py           모든 장과 deck.json 생성 (노트북 셀, 객체 속성 그림, 이름 바꾸기)
  demo.sh          hello-uv를 새로 만들고 노트북 셀을 실제로 실행해 출력 확인
  run_nb.py        셀을 프로젝트 커널로 실행 (demo.sh가 불러요)
  lab_name.js      13쪽 이름 바꾸기 눌러 보기의 버튼 동작 (gen.py가 그 장에 넣어요)
python-encapsulation-slides.html  배포용 HTML
python-encapsulation-slides.pdf   슬라이드 PDF
```

검사, HTML, PDF를 만드는 공용 도구는 맨 위 [tools/](../tools)에 한 벌만 있어요. 명령은 이 폴더에서 쳐요.

```bash
bash tools/demo.sh /tmp/encapsulation-demo > /tmp/encapsulation-demo.log 2>&1
python3 tools/gen.py slides
node ../tools/check.js slides shots
node ../tools/build_player.js slides python-encapsulation-slides.html
node ../tools/export.js slides python-encapsulation-slides.pdf
```

셀 출력은 `tools/demo.sh`가 hello-uv(Python 3.14.6)를 만들고 `tools/run_nb.py`로 그 커널에서 실제로 실행한 결과예요. 파트마다 새 커널에서 차례로 실행해서 셀 번호가 파트마다 [1]부터 시작해요. 오류는 Traceback 마지막 줄만 옮겼어요.

장마다 강조는 `tools/HIGHLIGHT.md`에서 골랐어요. 표지는 제목이 크게 들어오고 코드 블록에 빛이 지나가요. 목차, 들어가기, 27, 28쪽 목록은 차례로 나와요(시차). 4쪽 `points` 값은 1, 100, -5로 바뀌어요. 5쪽 화살표는 왼쪽부터 그려지고 `__points` 값이 두 번 강조돼요. 아래 목록은 지난 항목이 흐려져요. 6, 14, 23쪽 코드는 줄 스포트라이트로 비춰요. 8쪽 출력은 펜 동그라미, 9, 21쪽 오류는 네모로 두르고 9쪽은 한 번 흔들려요. 10쪽은 호출한 줄과 출력을 선으로 이어요. 11, 16, 20쪽은 이름이 그 자리에서 바뀌어요(코드 모핑). 13쪽은 커서가 누를 곳을 알려 줘요. 15, 26쪽은 실행 막대가 줄을 따라 내려가요. 18쪽 표와 25쪽 코드는 스포트라이트로 한 부분씩 비춰요. 19쪽은 코드와 저장된 속성을 같은 색으로 표시해요. 24쪽 포인트는 숫자가 올라가요.

눌러 보기 장은 장 안의 `<script type="text/slide-js">`를 `build_player.js`가 실행해서 움직여요. 그래서 버튼은 배포용 HTML에서만 누를 수 있고, PDF에는 처음 화면이 들어가요. 눌러 보기에 나오는 출력도 `tools/run_nb.py`로 실제로 실행한 결과예요.

범위: `_` 표시, `__` 이름 바꾸기와 `_Secret__password`로 읽기, `__dict__`로 확인하기, getter와 setter, `@property`, `@password.setter`를 처음 다뤄요. 데코레이터가 동작하는 원리, `deleter`, `property()` 함수 모양, `__slots__`, `classmethod`, `staticmethod`, `dataclass`는 다루지 않아요.

</details>

---

<!-- curriculum:nav -->

[← 이전: 파이썬 프로그래밍 15강 · 상속과 클래스 변수](../26-python-inheritance) · [커리큘럼](../README.md) · [다음: 파이썬 프로그래밍 17강 · 미니 프로젝트: 장바구니 만들기 →](../28-python-modules)

<!-- /curriculum:nav -->
