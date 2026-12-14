# Stage 1: build the React frontend
FROM node:22-alpine AS frontend
WORKDIR /frontend
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci
COPY frontend/ ./
RUN npm run build

# Stage 2: Python runtime (CLI + FastAPI server)
FROM python:3.12-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY calculator/ ./calculator/
COPY --from=frontend /frontend/dist ./calculator/static/

# Run as a non-root user
RUN useradd --create-home appuser
USER appuser

EXPOSE 8000
# "docker run calculator add 2 3" uses the CLI; with no arguments it serves the web UI
ENTRYPOINT ["python", "-m", "calculator"]
CMD ["serve"]
