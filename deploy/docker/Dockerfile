# ---------- Stage 1: build the React frontend ----------
FROM node:20-slim AS frontend
WORKDIR /frontend
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci
COPY frontend/ ./
# Root-relative assets and same-origin API (empty API URL).
ENV PUBLIC_URL=/ \
    REACT_APP_API_URL="" \
    CI=false \
    GENERATE_SOURCEMAP=false
RUN npm run build

# ---------- Stage 2: Django app ----------
FROM python:3.12-slim

# Render injects PORT at runtime; 10000 is its default.
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PORT=10000 \
    DEBUG=False

# Run as a non-root user. The work directory itself must be owned by that
# user, otherwise collectstatic (and the sqlite file created by migrations)
# cannot write into it at build or run time.
RUN useradd -m -u 1000 user \
    && mkdir -p /home/user/app \
    && chown user:user /home/user/app
WORKDIR /home/user/app

COPY --chown=user backend/requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

COPY --chown=user backend/ ./
COPY --from=frontend --chown=user /frontend/build ./staticfiles_public

USER user

# Replace the Git LFS pointer files with the real models (fails if too small).
RUN python scripts/fetch_models.py

RUN python manage.py collectstatic --noinput

EXPOSE 10000
CMD ["bash", "startup.sh"]
