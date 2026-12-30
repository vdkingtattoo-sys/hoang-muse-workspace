FROM python:3.12-slim

RUN apt-get update && apt-get install -y --no-install-recommends ffmpeg && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY pyproject.toml .
COPY product_video_pipeline ./product_video_pipeline
RUN pip install --no-cache-dir .

COPY data ./data
RUN mkdir -p /app/output

EXPOSE 8000
CMD ["python", "-m", "product_video_pipeline.api"]
