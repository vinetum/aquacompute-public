# syntax=docker/dockerfile:1
# Node is build-time only. Optional CA mount supports managed development proxies
# without embedding session certificates in the image or requiring them on Render.
FROM node:22-alpine@sha256:83d923b3c7447fd998cbada9d918d67f64efc7375a104f4ce681f0e8cd496400 AS frontend-build
WORKDIR /build/frontend
COPY frontend/ ./
# The frontend validates wire payloads against the generated API contract.
# The saved API example is imported only by tests checked during TypeScript build.
COPY docs/openapi.json /build/docs/openapi.json
COPY docs/examples/compare-response.json /build/docs/examples/compare-response.json
# Install after the source copies to avoid duplicating a large node_modules
# tree across COPY layers on storage-constrained VFS builders.
RUN --mount=type=secret,id=proxy_ca \
    if [ -f /run/secrets/proxy_ca ]; then export NODE_EXTRA_CA_CERTS=/run/secrets/proxy_ca; fi; \
    npm ci --include=dev && npm run build

# The maintained glibc runtime avoids unused Debian administrative packages and
# carries patched ncurses/SQLite/OpenSSL/util-linux libraries. Pin both tools and
# runtime; refresh only with a full image scan and scientific replay check.
FROM ghcr.io/astral-sh/uv:0.13.16@sha256:492bbd8e3e2c99944a4c1d7b27710e89394d969552b744997797029223094c09 AS uv
FROM cgr.dev/chainguard/python@sha256:e236d0b4397bb55a0daa127df8734bba2a13c38305a71d1ffce4a3d0ba31b5fe AS python-deps
USER 0
COPY --from=uv /uv /usr/local/bin/uv
COPY backend/requirements.txt /build/requirements.txt
COPY scripts/install_container_deps.py /build/install_container_deps.py
# Binary wheels only; no compiler or resolved additions to the complete lock.
# Optional development CA stays in the BuildKit secret, never an image layer.
RUN --mount=type=secret,id=proxy_ca \
    ["/usr/bin/python", "/build/install_container_deps.py", "/build/requirements.txt", "/opt/python"]

# Explicit opt-in verification target: the same interpreter and libraries as
# production, with locked test tools. This stage is absent from the final image.
FROM python-deps AS backend-tests
COPY backend/requirements-dev.txt /build/requirements-dev.txt
RUN --mount=type=secret,id=proxy_ca \
    ["/usr/bin/python", "/build/install_container_deps.py", "/build/requirements-dev.txt", "/opt/test"]
COPY . /source
WORKDIR /source
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=/opt/test:/source/backend
RUN ["/usr/bin/python", "-m", "pytest", "backend/tests", "-q"]

FROM cgr.dev/chainguard/python@sha256:e236d0b4397bb55a0daa127df8734bba2a13c38305a71d1ffce4a3d0ba31b5fe AS runtime
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/opt/python \
    APP_ENV=production
WORKDIR /app/backend
COPY --from=python-deps --chmod=755 /opt/python /opt/python
COPY --chmod=755 backend/app/ ./app/
COPY --from=frontend-build --chmod=755 /build/frontend/dist/ ./app/static/
# Numeric non-root identity needs no account-management tools or writable home.
USER 10001:10001
EXPOSE 10000
# Keep lifecycle/error logs without logging user-supplied URLs and query strings.
# Shell-free exec retains PID 1 signal delivery and the documented env controls.
ENTRYPOINT ["/usr/bin/python"]
CMD ["-c", "import os,sys; os.execv(sys.executable,[sys.executable,'-m','uvicorn','app.main:app','--host','0.0.0.0','--port',os.getenv('PORT','10000'),'--workers','1','--no-access-log','--log-level',os.getenv('LOG_LEVEL','info')])"]
