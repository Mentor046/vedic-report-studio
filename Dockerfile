# Vedic Report Studio (English edition) — production image.
# WeasyPrint needs Pango/Cairo system libraries, so the app ships as a
# Docker service rather than a native Python service on Render.
FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

RUN apt-get update \
 && apt-get install -y --no-install-recommends \
      libpango-1.0-0 \
      libpangoft2-1.0-0 \
      libcairo2 \
      libgdk-pixbuf-2.0-0 \
      libffi8 \
      shared-mime-info \
      fonts-dejavu-core \
      fonts-liberation \
 && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY report-studio/web-en/requirements.txt /app/requirements.txt
RUN pip install -r /app/requirements.txt

COPY report-studio /app/report-studio
COPY vedic-chart /app/vedic-chart

WORKDIR /app/report-studio/web-en
CMD ["sh", "-c", "gunicorn app:app --bind 0.0.0.0:${PORT:-10000} --workers 2 --timeout 180"]
