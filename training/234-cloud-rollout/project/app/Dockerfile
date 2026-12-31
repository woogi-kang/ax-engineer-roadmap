FROM astral/uv:python3.15-trixie-slim
WORKDIR /app
COPY pyproject.toml uv.lock .
RUN uv sync --locked --no-dev
COPY main.py .
ARG VERSION=v1
ENV VERSION=$VERSION
CMD ["uv", "run", "--no-dev", "fastapi", "run", "main.py"]
