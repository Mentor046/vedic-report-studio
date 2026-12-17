# Vedic Report Studio

English web edition of the Vedic astrology report generator for
practitioners: enter a client's birth details and download a formatted
report PDF (sidereal chart, Lahiri ayanamsa, Swiss Ephemeris, calculation
basis printed in every report).

## Layout

- `report-studio/web-en/app.py` — the Flask web app (entry point)
- `report-studio/report.py`, `interpretations*.py` — PDF report engine
- `vedic-chart/vedic_chart.py` — chart calculation engine
- `Dockerfile` — production image (WeasyPrint system libraries included)

## Plans

- Free tier: 3 reports per month per browser, PDFs carry a SAMPLE watermark.
- Paid plan (Gumroad membership, introductory price $19/month): unlimited
  reports, no watermark. Members enter the access code issued with their
  membership on the top page; the code is supplied to the app through the
  `REPORT_STUDIO_ACCESS_CODE` environment variable (never committed).

## Run locally

```bash
docker build -t vedic-report-studio .
docker run -p 10000:10000 -e PORT=10000 vedic-report-studio
# -> http://localhost:10000/
```

Health check: `GET /health` -> `{"status": "ok"}`
