# syntax=docker/dockerfile:1
# Node is build-time only. Optional CA mount supports managed development proxies
# without embedding session certificates in the image or requiring them on Render.
FROM node:22-alpine AS frontend-build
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

# Pin the audited Debian 13 base; refresh this digest and security package pins
# together when the upstream image/repositories change.
FROM python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016 AS runtime
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    APP_ENV=production
WORKDIR /app/backend
COPY backend/requirements.txt ./requirements.txt
RUN --mount=type=secret,id=proxy_ca \
    if [ -f /run/secrets/proxy_ca ]; then export PIP_CERT=/run/secrets/proxy_ca; fi; \
    apt-get update \
    && apt-get install -y --no-install-recommends --only-upgrade \
        libzstd1=1.5.7+dfsg-1+deb13u1 \
        passwd=1:4.17.4-2+deb13u1 \
        login.defs=1:4.17.4-2+deb13u1 \
    && rm -rf /var/lib/apt/lists/* \
    && python -m pip install --no-cache-dir -r requirements.txt \
    && python -m pip uninstall -y pip
COPY backend/ ./
COPY --from=frontend-build /build/frontend/dist/ ./app/static/
# Normalize restrictive host umasks so the non-root runtime can read source and
# assets. Keep them root-owned rather than writable by the application user.
RUN useradd --create-home --uid 10001 appuser \
    && chmod -R a+rX /app/backend
USER appuser
EXPOSE 10000
CMD ["sh", "-c", "exec uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-10000} --workers 1 --log-level ${LOG_LEVEL:-info}"]
