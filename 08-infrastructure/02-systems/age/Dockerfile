# AGE Engine — Production Dockerfile
# Multi-stage build: keeps the final image lean by separating build deps
# from the runtime layer.

# ── Build stage ────────────────────────────────────────────────────────────
FROM python:3.11-slim AS builder

WORKDIR /build

# Install build dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
        build-essential \
        git \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt* ./
RUN pip install --upgrade pip \
 && pip install --prefix=/install --no-cache-dir -r requirements.txt || true

# ── Runtime stage ──────────────────────────────────────────────────────────
FROM python:3.11-slim AS runtime

LABEL org.opencontainers.image.title="AGE Engine"
LABEL org.opencontainers.image.description="Autonomous Governance Engine for SharedBrain"
LABEL org.opencontainers.image.version="1.0.0"

# Create non-root user
RUN groupadd -r age && useradd -r -g age -d /app -s /sbin/nologin age

WORKDIR /app

# Copy installed packages from builder
COPY --from=builder /install /usr/local

# Copy source code
COPY . .

# Create log and data directories
RUN mkdir -p \
        07-memory/06-feedback/age-logs \
        07-memory/05-state \
    && chown -R age:age /app

USER age

EXPOSE 8080

HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD python -c "import sys; sys.exit(0)"

CMD ["python", "-m", "age.age_engine", "--config", "08-infrastructure/02-systems/age/config.prod.json"]
