#!/usr/bin/env python3
"""Vedic Chart Calculator - prototype (CLI + simple HTML output).

Computes sidereal (Lahiri) positions of the Lagna, Moon, Sun and planets
with Swiss Ephemeris (pyswisseph). Design rule inherited from the Jyotish
Kanteishitsu practice: when the birth time is unknown, time-dependent
elements (Lagna, Moon's exact sign) are NOT asserted.

Usage:
  python vedic_chart.py --date 1986-03-31 --time 12:00 --utc-offset 9 \
      --lat 35.6762 --lon 139.6503 --place Tokyo [--html out.html]
  python vedic_chart.py --date 1986-03-31 --utc-offset 9 \
      --lat 35.6762 --lon 139.6503 --place Tokyo   # birth time unknown
"""
import argparse
import html
import sys

import swisseph as swe

SIGNS = [
    "Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo",
    "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces",
]
SIGNS_JA = [
    "牡羊座", "牡牛座", "双子座", "蟹座", "獅子座", "乙女座",
    "天秤座", "蠍座", "射手座", "山羊座", "水瓶座", "魚座",
]
NAKSHATRAS = [
    "Ashwini", "Bharani", "Krittika", "Rohini", "Mrigashira", "Ardra",
    "Punarvasu", "Pushya", "Ashlesha", "Magha", "Purva Phalguni",
    "Uttara Phalguni", "Hasta", "Chitra", "Swati", "Vishakha",
    "Anuradha", "Jyeshtha", "Mula", "Purva Ashadha", "Uttara Ashadha",
    "Shravana", "Dhanishta", "Shatabhisha", "Purva Bhadrapada",
    "Uttara Bhadrapada", "Revati",
]
PLANETS = [
    ("Sun", swe.SUN),
    ("Moon", swe.MOON),
    ("Mars", swe.MARS),
    ("Mercury", swe.MERCURY),
    ("Jupiter", swe.JUPITER),
    ("Venus", swe.VENUS),
    ("Saturn", swe.SATURN),
    ("Rahu", swe.MEAN_NODE),
]

NAK_SPAN = 360.0 / 27.0  # 13 deg 20 min


def nakshatra(lon):
    idx = int(lon // NAK_SPAN) % 27
    pada = int((lon % NAK_SPAN) // (NAK_SPAN / 4.0)) + 1
    return NAKSHATRAS[idx], pada


def describe(lon):
    sign = int(lon // 30.0) % 12
    deg_in_sign = lon % 30.0
    nak, pada = nakshatra(lon)
    return {
        "longitude": lon,
        "sign": SIGNS[sign],
        "sign_ja": SIGNS_JA[sign],
        "deg_in_sign": deg_in_sign,
        "nakshatra": nak,
        "pada": pada,
    }


def fmt(row):
    d = int(row["deg_in_sign"])
    m = int((row["deg_in_sign"] - d) * 60)
    return (f"{row['sign']:11s} ({row['sign_ja']}) {d:2d}°{m:02d}'  "
            f"{row['nakshatra']} pada {row['pada']}")


def compute(date_str, time_str, utc_offset, lat, lon):
    year, month, day = (int(x) for x in date_str.split("-"))
    time_known = time_str is not None
    if time_known:
        hh, mm = (int(x) for x in time_str.split(":"))
    else:
        hh, mm = 12, 0  # noon placeholder for planet positions only

    ut_hour = hh + mm / 60.0 - utc_offset
    jd = swe.julday(year, month, day, ut_hour)

    swe.set_sid_mode(swe.SIDM_LAHIRI)
    ayanamsa = swe.get_ayanamsa_ut(jd)
    flags = swe.FLG_SWIEPH | swe.FLG_SIDEREAL

    rows = []
    for name, pid in PLANETS:
        pos, _ = swe.calc_ut(jd, pid, flags)
        rows.append((name, describe(pos[0])))
    # Ketu = Rahu + 180
    rahu_lon = rows[-1][1]["longitude"]
    rows.append(("Ketu", describe((rahu_lon + 180.0) % 360.0)))

    lagna = None
    if time_known:
        cusps, ascmc = swe.houses_ex(jd, lat, lon, b"P", swe.FLG_SIDEREAL)
        lagna = describe(ascmc[0] % 360.0)

    return {
        "jd": jd,
        "ayanamsa": ayanamsa,
        "time_known": time_known,
        "lagna": lagna,
        "rows": rows,
    }


def render_text(res, meta):
    lines = []
    lines.append("=" * 68)
    lines.append("Vedic Chart Calculator (prototype) - Sidereal / Lahiri")
    lines.append("=" * 68)
    lines.append(f"Birth date : {meta['date']}")
    lines.append(f"Birth time : {meta['time'] if meta['time'] else 'UNKNOWN'}"
                 f" (UTC offset {meta['utc_offset']:+g})")
    lines.append(f"Place      : {meta['place']}  lat {meta['lat']}, lon {meta['lon']}")
    lines.append(f"Ayanamsa   : {res['ayanamsa']:.4f} deg (Lahiri)")
    lines.append("-" * 68)
    if res["time_known"]:
        lines.append(f"{'Lagna':8s} : {fmt(res['lagna'])}")
    else:
        lines.append("Lagna    : NOT CALCULATED - birth time unknown.")
        lines.append("           Time-dependent elements (Lagna, houses, dasha")
        lines.append("           starting point) are not asserted without a")
        lines.append("           confirmed birth time.")
    lines.append("-" * 68)
    for name, row in res["rows"]:
        note = ""
        if name == "Moon" and not res["time_known"]:
            note = "  <- noon position; exact sign may differ by birth time"
        lines.append(f"{name:8s} : {fmt(row)}{note}")
    lines.append("-" * 68)
    lines.append("Note: calculations shown for transparency. Astrology readings")
    lines.append("are interpretations; outcomes are never guaranteed.")
    return "\n".join(lines)


def render_html(res, meta):
    def tr(name, row, note=""):
        return (f"<tr><td>{html.escape(name)}</td>"
                f"<td>{html.escape(row['sign'])} ({html.escape(row['sign_ja'])})</td>"
                f"<td>{row['deg_in_sign']:.2f}&deg;</td>"
                f"<td>{html.escape(row['nakshatra'])} pada {row['pada']}</td>"
                f"<td>{html.escape(note)}</td></tr>")

    body = []
    if res["time_known"]:
        body.append(tr("Lagna", res["lagna"]))
    else:
        body.append('<tr><td>Lagna</td><td colspan="4">Not calculated - '
                    "birth time unknown (not asserted)</td></tr>")
    for name, row in res["rows"]:
        note = ("Noon position; exact sign may differ"
                if name == "Moon" and not res["time_known"] else "")
        body.append(tr(name, row, note))

    time_label = meta["time"] if meta["time"] else "UNKNOWN"
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<title>Vedic Chart - {html.escape(meta['date'])}</title>
<style>body{{font-family:sans-serif;margin:2em}}table{{border-collapse:collapse}}
td,th{{border:1px solid #999;padding:.3em .8em}}</style></head>
<body><h1>Vedic Chart Calculator (prototype)</h1>
<p>Birth: {html.escape(meta['date'])} {html.escape(time_label)}
(UTC offset {meta['utc_offset']:+g}) - {html.escape(meta['place'])}
(lat {meta['lat']}, lon {meta['lon']})<br>
Ayanamsa (Lahiri): {res['ayanamsa']:.4f}&deg; - Sidereal / Swiss Ephemeris</p>
<table><tr><th>Point</th><th>Sign</th><th>Degree in sign</th>
<th>Nakshatra</th><th>Note</th></tr>
{''.join(body)}
</table>
<p><small>Calculations are shown for transparency. Readings are
interpretations; outcomes are never guaranteed.</small></p>
</body></html>"""


def main(argv=None):
    p = argparse.ArgumentParser(description="Vedic Chart Calculator prototype")
    p.add_argument("--date", required=True, help="YYYY-MM-DD (local date)")
    p.add_argument("--time", default=None, help="HH:MM local time; omit if unknown")
    p.add_argument("--utc-offset", type=float, required=True,
                   help="UTC offset of birthplace in hours (Tokyo = 9)")
    p.add_argument("--lat", type=float, required=True)
    p.add_argument("--lon", type=float, required=True)
    p.add_argument("--place", default="")
    p.add_argument("--html", default=None, help="also write an HTML file here")
    args = p.parse_args(argv)

    meta = {
        "date": args.date, "time": args.time, "utc_offset": args.utc_offset,
        "lat": args.lat, "lon": args.lon, "place": args.place,
    }
    res = compute(args.date, args.time, args.utc_offset, args.lat, args.lon)
    print(render_text(res, meta))
    if args.html:
        with open(args.html, "w", encoding="utf-8") as f:
            f.write(render_html(res, meta))
        print(f"\nHTML written: {args.html}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
