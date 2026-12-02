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

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PORT=7860 \
    DEBUG=False \
    ALLOW_IFRAME_EMBED=True

# Hugging Face Spaces runs containers as user id 1000.
RUN useradd -m -u 1000 user
WORKDIR /home/user/app

COPY --chown=user backend/requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

COPY --chown=user backend/ ./
COPY --from=frontend --chown=user /frontend/build ./staticfiles_public

USER user

# Replace the Git LFS pointer files with the real models (fails if too small).
RUN python scripts/fetch_models.py

RUN python manage.py collectstatic --noinput

EXPOSE 7860
CMD ["bash", "startup.sh"]
