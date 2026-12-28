# 일하는 방법

- 설명하지 말고 파일을 바로 써요. 허락은 이미 받았어요.

# Dockerfile 규칙

- 첫 줄은 `FROM astral/uv:python3.15-trixie-slim`이에요. uv와 파이썬이 들어 있어요.
- `WORKDIR /app` 다음에 `pyproject.toml`과 `uv.lock`만 먼저 복사하고 `RUN uv sync --locked --no-dev`를 써요.
- 그다음 나머지 코드를 복사해요.
- 켜는 명령은 `CMD ["uv", "run", "--no-dev", "fastapi", "run", "main.py"]` 모양이에요.
