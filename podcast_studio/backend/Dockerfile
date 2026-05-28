FROM python:3.11-slim

# ffmpeg for pydub, build tools for torch/chatterbox compile deps
RUN apt-get update && apt-get install -y --no-install-recommends \
      ffmpeg git build-essential \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

COPY . .

# Persisted data
RUN mkdir -p voices music output
VOLUME ["/app/voices", "/app/music", "/app/output"]

EXPOSE 8000
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
