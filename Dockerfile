# syntax=docker/dockerfile:1

# --- Base Stage ---
FROM python:3.12-slim-bookworm AS base

ENV PYTHONDONTWRITEBYTECODE 1
ENV PYTHONUNBUFFERED 1

RUN apt-get update && \
    apt-get install -y --no-install-recommends libpq-dev gcc && \
    rm -rf /var/lib/apt/lists/*

COPY --from=ghcr.io/astral-sh/uv:latest /uv /bin/uv

WORKDIR /app

# --- Development Stage ---
FROM base AS development

# Copy dependency definition files
COPY pyproject.toml uv.lock ./


RUN uv pip compile pyproject.toml \
      --group dev \
      --output-file=requirements-dev.txt && \
    uv pip install --system -r requirements-dev.txt && \
    rm requirements-dev.txt
COPY . .

EXPOSE 8000


CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"]

# --- Production Stage ---

FROM base AS production

# Copy dependency definition files
COPY pyproject.toml uv.lock ./

# Export only production dependencies from pyproject.toml/uv.lock to requirements.txt
# Then install them into the system Python.
RUN uv pip compile pyproject.toml --no-dev --output-file=requirements.txt && \
    uv pip install --system -r requirements.txt && \
    rm requirements.txt

COPY . .
COPY entrypoint.sh /app/entrypoint.sh

# Make the entrypoint script executable
RUN chmod +x /app/entrypoint.sh

EXPOSE 8000

ENTRYPOINT ["/app/entrypoint.sh"]


