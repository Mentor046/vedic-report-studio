#!/usr/bin/env python3
"""Vedic Report Studio — English Web Edition (Phase 1)

One function, one screen: enter birth details -> calculate -> download a
Vedic astrology report PDF. Calculation and PDF rendering reuse the existing
engine (../report.py + ../../vedic-chart/vedic_chart.py); nothing is rebuilt.

Free tier: per-browser (cookie), up to 3 reports per month, PDFs carry a
"SAMPLE" watermark. From the 4th report on, a plan page is shown.
Paid plan: introductory price $19/month (unlimited reports, no watermark).
Payments are NOT connected yet — the subscribe button is a "coming soon" stub.
Members unlock paid access with an access code (issued via the Gumroad
membership): POST /access checks the code against the REPORT_STUDIO_ACCESS_CODE
environment variable and sets a member cookie (an HMAC token derived from the
code — the code itself is never stored in the cookie or in this file). Member
browsers skip the free-tier limit and the watermark. When the environment
variable is unset, member access is disabled and everyone stays on the free
tier.
Unknown birth time: time-dependent elements (Lagna, houses) are neither
calculated nor stated, per the engine's specification.
"""
import hashlib
import hmac
import io
import math
import os
import sys
from datetime import datetime
from pathlib import Path

import pymupdf

from flask import (Flask, Response, make_response, redirect,
                   render_template_string, request)

BASE = Path(__file__).resolve().parent
ENGINE_DIR = BASE.parent                      # report-studio/ (report.py)
CHART_DIR = BASE.parent.parent / "vedic-chart"
sys.path.insert(0, str(CHART_DIR))
sys.path.insert(0, str(ENGINE_DIR))

from vedic_chart import compute  # noqa: E402
from report import build_html_en  # noqa: E402
from weasyprint import HTML  # noqa: E402

FREE_MONTHLY_LIMIT = 3
PAID_PRICE_USD = 19
MEMBER_COOKIE = "vrs_member"
MEMBER_COOKIE_MAX_AGE = 60 * 60 * 24 * 180  # 180 days


def _access_code() -> str:
    """The member access code, from the environment only (never hardcoded)."""
    return os.environ.get("REPORT_STUDIO_ACCESS_CODE", "").strip()


def _member_token(code: str) -> str:
    return hmac.new(code.encode(), b"vrs-member-v1", hashlib.sha256).hexdigest()


def _is_member(req) -> bool:
    code = _access_code()
    if not code:
        return False
    token = req.cookies.get(MEMBER_COOKIE, "")
    return bool(token) and hmac.compare_digest(token, _member_token(code))

# name, lat, lon, utc_offset (standard time; DST is the user's responsibility,
# same convention as the Japanese edition)
CITIES = [
    ("Tokyo", 35.6762, 139.6503, 9.0),
    ("Mumbai", 19.0760, 72.8777, 5.5),
    ("Delhi", 28.6139, 77.2090, 5.5),
    ("London", 51.5074, -0.1278, 0.0),
    ("New York", 40.7128, -74.0060, -5.0),
    ("Los Angeles", 34.0522, -118.2437, -8.0),
    ("Chicago", 41.8781, -87.6298, -6.0),
    ("Toronto", 43.6532, -79.3832, -5.0),
    ("Sydney", -33.8688, 151.2093, 10.0),
    ("Singapore", 1.3521, 103.8198, 8.0),
]

app = Flask(__name__)

PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Vedic Report Studio — Vedic Astrology Report PDFs for Practitioners</title>
<style>
  :root { --green:#14532d; --gold:#b45309; --ink:#222; --muted:#666; --line:#ddd; }
  * { box-sizing: border-box; }
  body { font-family: Georgia, "Times New Roman", serif;
         color: var(--ink); background:#fafaf7; margin:0; }
  .wrap { max-width: 640px; margin: 0 auto; padding: 32px 20px 64px; }
  header { border-bottom: 3px solid var(--gold); padding-bottom: 12px; margin-bottom: 8px; }
  h1 { color: var(--green); font-size: 27px; margin: 0 0 4px; }
  .tagline { color: var(--gold); font-size: 14px; margin: 0; font-style: italic; }
  .desc { color: var(--muted); font-size: 14px; line-height: 1.7; }
  form { background:#fff; border:1px solid var(--line); border-radius: 8px; padding: 24px; margin-top: 16px;
         font-family: -apple-system, "Segoe UI", Roboto, sans-serif; }
  label { display:block; font-size: 13px; font-weight: 600; margin: 16px 0 6px; }
  label:first-of-type { margin-top: 0; }
  input, select { width: 100%; padding: 10px; font-size: 15px; border:1px solid #bbb; border-radius: 6px; }
  .row { display:flex; gap:12px; } .row > div { flex:1; }
  .check { display:flex; align-items:center; gap:8px; font-weight: 400; margin-top: 10px; }
  .check input { width:auto; }
  .hint { font-size: 12px; color: var(--muted); margin-top: 4px; }
  button { width:100%; margin-top: 24px; padding: 14px; font-size: 16px; font-weight: 700;
           color:#fff; background: var(--green); border:0; border-radius: 6px; cursor:pointer; }
  button:hover { opacity:.92; }
  .plan { background:#fdf8ec; border:1px solid #e5d9b8; border-radius: 8px; padding: 16px 20px; margin-top: 20px; font-size: 14px; line-height: 1.7; }
  .plan strong { color: var(--gold); }
  .plan .btn { display:block; text-align:center; margin-top: 10px; padding: 10px;
               border:1px dashed var(--gold); border-radius: 6px; color: var(--muted); }
  .error { background:#fdecec; border:1px solid #e5b8b8; color:#7a1f1f; border-radius:8px; padding:12px 16px; margin-top:16px; font-size:14px; }
  .note { font-size: 12px; color: var(--muted); line-height: 1.7; margin-top: 20px; }
</style>
</head>
<body>
<div class="wrap">
  <header>
    <h1>Vedic Report Studio</h1>
    <p class="tagline">Precise calculation. A quiet, deep reading.</p>
  </header>
  <p class="desc">Enter a client's birth details and generate a Vedic astrology
  report PDF (sidereal zodiac, Lahiri ayanamsa, Swiss Ephemeris). Every report
  states its calculation basis, so the numbers can be verified by recalculation.</p>

  {% if error %}<div class="error">{{ error }}</div>{% endif %}

  <form method="post" action="/generate">
    <label>Client name (optional)</label>
    <input type="text" name="name" placeholder="e.g. Jane Smith">
    <label>Date of birth</label>
    <input type="date" name="date" required>
    <label>Time of birth</label>
    <input type="time" name="time" id="time-input">
    <label class="check"><input type="checkbox" name="time_unknown" id="time-unknown" value="1"> Birth time unknown</label>
    <p class="hint">If the birth time is unknown, time-dependent elements (such as the Lagna) are not calculated or stated.</p>
    <label>Place of birth</label>
    <select name="city" id="city">
      {% for c in cities %}
      <option value="{{ loop.index0 }}" data-lat="{{ c[1] }}" data-lon="{{ c[2] }}" data-off="{{ c[3] }}">{{ c[0] }}</option>
      {% endfor %}
      <option value="custom">Enter latitude/longitude directly</option>
    </select>
    <div class="row">
      <div><label>Latitude</label><input type="number" step="any" name="lat" id="lat" value="35.6762" required></div>
      <div><label>Longitude</label><input type="number" step="any" name="lon" id="lon" value="139.6503" required></div>
      <div><label>UTC offset</label><input type="number" step="any" name="utc_offset" id="off" value="9" required></div>
    </div>
    <button type="submit">Create report</button>
    {% if member %}
    <p class="hint">Member access is active on this browser: unlimited reports, no watermark.</p>
    {% else %}
    <p class="hint">Free tier: up to 3 reports per month (PDFs carry a SAMPLE watermark).</p>
    {% endif %}
  </form>

  {% if not member %}
  <form method="post" action="/access">
    <label>Member access code</label>
    <input type="text" name="code" autocomplete="off" placeholder="Access code from your membership">
    <button type="submit">Unlock member access</button>
    <p class="hint">Paid-plan members receive an access code with their membership.
    Entering it here removes the monthly limit and the watermark on this browser.</p>
  </form>
  {% endif %}

  <div class="plan">
    <strong>Paid plan — introductory price: ${{ price }}/month</strong><br>
    Unlimited reports, no watermark. This is an introductory price for early
    subscribers.<br>
    <span class="btn">Subscribe (coming soon)</span>
  </div>

  <p class="note">* Reports generated by this tool combine computed planetary positions
  with a traditional interpretive framework. They do not guarantee future events or outcomes.</p>
</div>
<script>
  const city = document.getElementById('city');
  city.addEventListener('change', () => {
    const o = city.options[city.selectedIndex];
    if (o.dataset.lat) {
      document.getElementById('lat').value = o.dataset.lat;
      document.getElementById('lon').value = o.dataset.lon;
      document.getElementById('off').value = o.dataset.off;
    }
  });
  const unk = document.getElementById('time-unknown');
  unk.addEventListener('change', () => {
    document.getElementById('time-input').disabled = unk.checked;
  });
</script>
</body>
</html>"""

LIMIT_PAGE = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Free limit reached — Vedic Report Studio</title>
<style>
  body { font-family: Georgia, serif; background:#fafaf7; color:#222; }
  .wrap { max-width: 560px; margin: 48px auto; padding: 0 20px; }
  .card { background:#fff; border:1px solid #ddd; border-radius:8px; padding:28px; }
  h1 { color:#14532d; font-size:20px; } a { color:#14532d; }
  .btn { display:block; text-align:center; margin-top:14px; padding:10px;
         border:1px dashed #b45309; border-radius:6px; color:#666; }
</style></head><body><div class="wrap"><div class="card">
<h1>Free limit reached</h1>
<p>You have used this month's free tier (3 reports). The paid plan
(introductory price: ${{ price }}/month, unlimited reports, no watermark)
will open for subscriptions soon.</p>
<span class="btn">Subscribe (coming soon)</span>
<p>Already a member? Enter your access code:</p>
<form method="post" action="/access">
  <input type="text" name="code" autocomplete="off" placeholder="Member access code"
         style="width:100%; padding:10px; font-size:15px; border:1px solid #bbb; border-radius:6px;">
  <button type="submit" style="width:100%; margin-top:10px; padding:12px; font-size:15px;
          font-weight:700; color:#fff; background:#14532d; border:0; border-radius:6px; cursor:pointer;">Unlock member access</button>
</form>
<p><a href="/">Back to the form</a></p>
</div></div></body></html>"""


def _stamp_sample(pdf_bytes: bytes) -> bytes:
    """Overlay a large rotated 'SAMPLE' watermark on every page.

    The HTML engine's CSS watermark (position:fixed + z-index:-1) does not
    render in WeasyPrint, so the free-tier watermark is stamped onto the
    generated PDF here instead.
    """
    doc = pymupdf.open(stream=pdf_bytes, filetype="pdf")
    font = pymupdf.Font("tibo")  # Times-Bold (built-in base font)
    text, fs = "SAMPLE", 110
    width = pymupdf.get_text_length(text, fontname="tibo", fontsize=fs)
    theta = math.radians(-30)
    mat = pymupdf.Matrix(math.cos(theta), math.sin(theta),
                         -math.sin(theta), math.cos(theta), 0, 0)
    for page in doc:
        r = page.rect
        tw = pymupdf.TextWriter(r)
        tw.append(pymupdf.Point((r.width - width) / 2, r.height / 2 + fs * 0.35),
                  text, font=font, fontsize=fs)
        center = pymupdf.Point(r.width / 2, r.height / 2)
        tw.write_text(page, color=(0.62, 0.62, 0.62), opacity=0.16,
                      morph=(center, mat))
    out = io.BytesIO()
    doc.save(out)
    return out.getvalue()


def _month_key() -> str:
    return datetime.now().strftime("%Y-%m")


def _free_count(req) -> tuple[str, int]:
    raw = req.cookies.get("vrs_free", "")
    try:
        month, count = raw.rsplit(":", 1)
        if month == _month_key():
            return month, int(count)
    except (ValueError, AttributeError):
        pass
    return _month_key(), 0


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/")
def index():
    return render_template_string(PAGE, cities=CITIES, price=PAID_PRICE_USD,
                                  member=_is_member(request))


@app.post("/access")
def access():
    code = _access_code()
    entered = (request.form.get("code") or "").strip()
    if code and entered and hmac.compare_digest(entered, code):
        resp = make_response(redirect("/"))
        resp.set_cookie(MEMBER_COOKIE, _member_token(code),
                        max_age=MEMBER_COOKIE_MAX_AGE,
                        httponly=True, samesite="Lax")
        return resp
    return render_template_string(PAGE, cities=CITIES, price=PAID_PRICE_USD,
                                  member=False,
                                  error="That access code was not recognized."), 403


@app.post("/generate")
def generate():
    date = (request.form.get("date") or "").strip()
    time = None if request.form.get("time_unknown") else (request.form.get("time") or "").strip() or None
    try:
        lat = float(request.form["lat"])
        lon = float(request.form["lon"])
        utc_offset = float(request.form["utc_offset"])
        datetime.strptime(date, "%Y-%m-%d")
        if time:
            datetime.strptime(time, "%H:%M")
        if not (-90 <= lat <= 90 and -180 <= lon <= 180 and -14 <= utc_offset <= 14):
            raise ValueError("range")
    except (ValueError, KeyError):
        return render_template_string(PAGE, cities=CITIES, price=PAID_PRICE_USD,
                                      member=_is_member(request),
                                      error="Please check your input."), 400

    member = _is_member(request)
    month, count = _month_key(), 0
    if not member:
        month, count = _free_count(request)
        if count >= FREE_MONTHLY_LIMIT:
            return render_template_string(LIMIT_PAGE, price=PAID_PRICE_USD), 402

    city_idx = request.form.get("city", "custom")
    place = ""
    if city_idx != "custom":
        try:
            place = CITIES[int(city_idx)][0]
        except (ValueError, IndexError):
            place = ""
    meta = {
        "date": date, "time": time, "utc_offset": utc_offset,
        "lat": lat, "lon": lon, "place": place or f"{lat}, {lon}",
        "name": (request.form.get("name") or "").strip(),
    }
    res = compute(date, time, utc_offset, lat, lon)
    html_text = build_html_en(res, meta, sample=False)
    pdf = HTML(string=html_text).write_pdf()
    if not member:
        pdf = _stamp_sample(pdf)

    resp = make_response(Response(pdf, mimetype="application/pdf"))
    resp.headers["Content-Disposition"] = f'attachment; filename="vedic-report-{date}.pdf"'
    if not member:
        resp.set_cookie("vrs_free", f"{month}:{count + 1}", max_age=60 * 60 * 24 * 40,
                        httponly=True, samesite="Lax")
    return resp


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8001"))
    app.run(host="0.0.0.0", port=port)
