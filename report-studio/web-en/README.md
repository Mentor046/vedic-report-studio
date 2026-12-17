# Vedic Report Studio — English Web Edition (Phase 1)

The English edition of 鑑定レポート工房. One function, one screen: enter a
client's birth details (date, time — optional, place) and download a Vedic
astrology report PDF with interpretation text.

- Calculation / PDF layout reuse the existing engine — nothing is rebuilt:
  - `~/workspace/micro-saas/report-studio/report.py` (`build_html_en`)
  - `~/workspace/micro-saas/vedic-chart/vedic_chart.py` (`compute`)
  - Sidereal zodiac, Lahiri ayanamsa, Swiss Ephemeris. Every report states
    its calculation basis (ayanamsa value, Julian Day) so results can be
    verified by recalculation.
- Free tier: per-browser (cookie), up to 3 reports per month. Free PDFs carry
  a "SAMPLE" watermark on every page. From the 4th report, a plan page is
  shown (HTTP 402).
  - Note: the watermark is stamped onto the PDF with PyMuPDF
    (`_stamp_sample` in `app.py`). The HTML engine's CSS watermark
    (position:fixed + z-index:-1) does not render in WeasyPrint — this was
    confirmed visually in the existing `sample-en.pdf` as well, so do not
    rely on the CSS watermark alone.
- Paid plan: **introductory price $19/month** (unlimited reports, no
  watermark). Payments are NOT connected — the subscribe button is a
  "coming soon" stub. Do not wire real payments from this codebase.
- Unknown birth time: the Lagna, houses and other time-dependent elements
  are neither calculated nor stated (engine specification; the PDF carries
  an explanatory note).
- No outcome-guarantee or definitive-prediction language anywhere; the PDF
  carries a disclaimer ("no future event or outcome is promised").

## Files

- `app.py` — Flask app (page HTML embedded), English UI only
- `requirements.txt` — dependencies (adds `pymupdf` for the watermark stamp)
- `sample-report-en.pdf` — sample output from local verification
  (1986-03-31 12:00, Tokyo; free tier, watermarked)
- `../gumroad-listing-en.md` — Gumroad listing copy (title, description, FAQ)

## Run locally

```bash
cd ~/workspace/micro-saas/report-studio/web-en
~/workspace/.venv/bin/python app.py
# -> http://localhost:8001/  (port via env var PORT; default 8001)
```

Health check: `GET /health` -> `{"status": "ok"}`

This folder does not run standalone: it needs the sibling engine folders
(`micro-saas/report-studio/` and `micro-saas/vedic-chart/`). Deploy the
whole `micro-saas/` tree and set the root directory to
`micro-saas/report-studio/web-en`. WeasyPrint needs system libraries
(Pango etc.) on the host.

## Local verification (2026-12-17)

- Top page: English UI, plan shown as "introductory price: $19/month".
- Known birth time (1986-03-31 12:00 JST, Tokyo): PDF generated (4 pages);
  Sun = Pisces 16°26′ matches the verified reference values; SAMPLE
  watermark confirmed on all 4 pages (text search + visual check).
- Unknown birth time: PDF generated; Lagna shown as "Not calculated
  (birth time not confirmed)" with the explanatory section; no definitive
  statements about time-dependent elements.
- Free tier: 3 reports generated with one cookie jar; the 4th request
  returned the "Free limit reached" page (HTTP 402).
- Disclaimer present at the end of the PDF.
