FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 DATA_DIR=/data
WORKDIR /app
COPY requirements.txt .
RUN apt-get update && apt-get install -y --no-install-recommends curl && rm -rf /var/lib/apt/lists/*
RUN pip install --no-cache-dir -r requirements.txt && useradd --system --uid 10001 --create-home forma && mkdir -p /data && chown forma:forma /data
COPY server.py repdb.py plan_rules.py exercise_names.py index.html manifest.webmanifest sw.js icon.svg icon-192.png icon-512.png ./
USER forma
EXPOSE 8000
VOLUME ["/data"]
CMD ["uvicorn","server:app","--host","0.0.0.0","--port","8000","--workers","1"]
