# Taken reference from the following Dockerfile examples:
#  * UV Docker Example - https://github.com/astral-sh/uv-docker-example/blob/main/multistage.Dockerfile
#  * SQLite MCP Server Dockerfile - https://github.com/modelcontextprotocol/servers/blob/main/src/sqlite/Dockerfile

FROM ghcr.io/astral-sh/uv:0.13-python3.14-trixie-slim AS builder

# Enable bytecode compilation
ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy

# Disable Python downloads, because we want to use the system interpreter
# across both images.
ENV UV_PYTHON_DOWNLOADS=0

WORKDIR /app

RUN --mount=type=cache,target=/root/.cache/uv \
--mount=type=bind,source=uv.lock,target=uv.lock \
--mount=type=bind,source=pyproject.toml,target=pyproject.toml \
--mount=type=bind,source=.python-version,target=.python-version \
uv sync --frozen --no-install-project --no-dev --no-editable

COPY uv.lock /app
COPY pyproject.toml /app
COPY README.md /app
COPY .python-version /app
ADD ./src/ /app/src

RUN --mount=type=cache,target=/root/.cache/uv \
uv sync --locked --no-dev

# Then, use a final image without uv
FROM python:3.14-slim-trixie

WORKDIR /app

RUN useradd --system --no-create-home app

# Copy the application from the builder. Root owns it, so the app user
# cannot change its own code.
COPY --from=builder /app /app

USER app

# Place executables in the environment at the front of the path
ENV PATH="/app/.venv/bin:$PATH"
ENV PYTHONPATH=/app

# Comes from 'pyproject.toml'
ENTRYPOINT ["mcp-wordle"]
