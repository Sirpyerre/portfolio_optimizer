FROM ghcr.io/astral-sh/uv:0.13.14@sha256:c27ad011934a5ce853963fef628d402706dac38f6621bf9ccdae416e8fb225e8 AS uv

FROM cgr.dev/chainguard/wolfi-base@sha256:4e576f566f8cc4dba371eeb9fc83e919c39287a4ef70262ae1ecf02067db224d AS runtime
# Keep this interpreter patch version aligned with .python-version.
RUN apk add --no-cache python-3.14=3.14.11_git20261209-r0

FROM runtime AS build
COPY --from=uv /uv /usr/local/bin/uv
ENV UV_PYTHON_DOWNLOADS=never UV_LINK_MODE=copy
WORKDIR /app
COPY pyproject.toml uv.lock .python-version ./
RUN uv sync --locked --no-dev --no-install-project --no-cache --python /usr/bin/python3.14
COPY src/ src/
RUN uv sync --locked --no-dev --no-editable --no-cache --python /usr/bin/python3.14

FROM runtime
ENV PATH="/app/.venv/bin:$PATH" PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
WORKDIR /app
COPY --from=build /app/.venv /app/.venv
USER 65532:65532
EXPOSE 8080
CMD ["sh", "-c", "exec python -m uvicorn portfolio_optimizer.api.main:app --host 0.0.0.0 --port \"${PORT:-8080}\""]
