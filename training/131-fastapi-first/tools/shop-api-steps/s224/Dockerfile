FROM astral/uv:python3.15-trixie-slim
WORKDIR /app
COPY pyproject.toml uv.lock .
RUN uv sync --locked --no-dev
COPY . .
CMD ["uv", "run", "--no-dev", "fastapi", "run", "main.py"]
