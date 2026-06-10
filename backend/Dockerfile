FROM node:20-alpine AS frontend-builder

WORKDIR /frontend
COPY frontend/package*.json ./
RUN npm ci
COPY frontend/ ./
ENV VITE_API_BASE_URL=/api/v1
RUN npm exec vite build

FROM python:3.10-slim

WORKDIR /app

# 豆包语音转写需要 ffmpeg 把前端 webm 转为 WAV
RUN apt-get update \
    && apt-get install -y --no-install-recommends ffmpeg \
    && rm -rf /var/lib/apt/lists/*

COPY backend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt gunicorn

COPY backend/app ./app
COPY --from=frontend-builder /frontend/dist /app/frontend/dist

ENV FRONTEND_DIST_DIR=/app/frontend/dist

RUN mkdir -p /app/data /app/uploads

EXPOSE 3100

CMD ["gunicorn", "app.main:app", "-w", "1", "-k", "uvicorn.workers.UvicornWorker", "-b", "0.0.0.0:3100"]
