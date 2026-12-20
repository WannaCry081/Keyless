FROM python:3.15-slim

RUN apt-get update && apt-get install -y --no-install-recommends curl ca-certificates \
    && rm -rf /var/lib/apt/lists/*
COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv

# The claude CLI runs as a normal user and installs into ~/.local/bin.
RUN useradd -m keyless
USER keyless
RUN curl -fsSL https://claude.ai/install.sh | bash
ENV PATH="/home/keyless/.local/bin:/app/.venv/bin:$PATH"

WORKDIR /app
COPY --chown=keyless pyproject.toml uv.lock ./
RUN uv sync --locked --no-dev
COPY --chown=keyless app ./app

ENV HOST=0.0.0.0
EXPOSE 8000
CMD ["python", "-m", "app.main"]
