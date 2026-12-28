FROM astral/uv:python3.15-trixie-slim
WORKDIR /app
COPY pyproject.toml uv.lock .
RUN uv sync --locked
COPY agent.py .
CMD ["uv", "run", "fastapi", "run", "agent.py", "--port", "8080"]
