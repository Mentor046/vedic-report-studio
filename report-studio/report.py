#!/usr/bin/env python3
"""鑑定レポート工房 Phase 1 ― 鑑定書PDF生成

既存エンジン（~/workspace/micro-saas/vedic-chart/vedic_chart.py）の計算結果に、
解釈文テンプレート（interpretations.py）を組み合わせて、
計算表＋計算根拠＋解釈文を載せた鑑定書PDFを WeasyPrint で生成する。

使い方:
  python report.py --date 1986-03-31 --time 12:00 --utc-offset 9 \
      --lat 35.6762 --lon 139.6503 --place 東京 --name 山田花子 \
      --output report.pdf [--sample]

  出生時刻不明の場合: --time を付けない（ラグナは出さず、注記を入れる）
  --sample: 無料枠想定の透かし「SAMPLE」を入れる（既定は透かし無し）
  --lang en: 英語版で出力する（海外バージョン。既定は ja）

Phase 1 の範囲: 入力→PDF の単機能のみ。Web画面・認証・決済は Phase 2。
"""
import argparse
import html
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE.parent / "vedic-chart"))
sys.path.insert(0, str(BASE))

from vedic_chart import compute  # noqa: E402
from interpretations import (  # noqa: E402
    PLANET_JA,
    lagna_interpretation,
    moon_nakshatra_interpretation,
    nakshatra_note,
    planet_interpretation,
)
from interpretations_en import (  # noqa: E402
    DISCLAIMER_EN,
    lagna_interpretation_en,
    moon_nakshatra_interpretation_en,
    nakshatra_note_en,
    planet_interpretation_en,
)


def fmt_deg(row):
    d = int(row["deg_in_sign"])
    m = int((row["deg_in_sign"] - d) * 60)
    return f"{d}°{m:02d}′"


def build_html(res, meta, sample=False):
    esc = html.escape
    time_known = res["time_known"]
    time_label = meta["time"] if meta["time"] else "不明（未確定）"
    name_line = f"<p class='client'>ご依頼者: {esc(meta['name'])}</p>" if meta["name"] else ""

    # ---------------- 計算表 ----------------
    rows_html = []
    if time_known:
        lg = res["lagna"]
        rows_html.append(
            f"<tr><td>ラグナ（上昇点）</td><td>{esc(lg['sign_ja'])}</td>"
            f"<td>{fmt_deg(lg)}</td><td>{esc(lg['nakshatra'])}</td><td>{lg['pada']}</td></tr>")
    else:
        rows_html.append(
            "<tr><td>ラグナ（上昇点）</td><td colspan='4'>算出していません（出生時刻が未確定のため）</td></tr>")
    for pname, row in res["rows"]:
        note = ""
        if pname == "Moon" and not time_known:
            note = " ※正午時点の位置。出生時刻により星座が変わる場合があります"
        rows_html.append(
            f"<tr><td>{esc(PLANET_JA.get(pname, pname))}</td><td>{esc(row['sign_ja'])}</td>"
            f"<td>{fmt_deg(row)}</td><td>{esc(row['nakshatra'])}</td><td>{row['pada']}</td></tr>"
            + (f"<tr class='note'><td></td><td colspan='4'>{esc(note)}</td></tr>" if note else ""))

    # ---------------- 解釈 ----------------
    sections = []
    if time_known:
        sections.append(("ラグナ（上昇点）の読み", lagna_interpretation(res["lagna"]["sign"])))
    else:
        sections.append(("ラグナについて",
                          "出生時刻が未確定のため、時刻に依存するラグナ（上昇点）とハウスは本レポートでは算出・断定していません。"
                          "出生時刻が判明すれば、ラグナを含む完全版を作成できます。"))
    moon_row = dict(res["rows"])["Moon"]
    for pname, row in res["rows"]:
        title = f"{PLANET_JA.get(pname, pname)} ― {row['sign_ja']}の読み"
        text = planet_interpretation(pname, row["sign"])
        if pname != "Moon":
            text += nakshatra_note(row["nakshatra"])
        sections.append((title, text))
    sections.append(("月のナクシャトラ ― 心の土台",
                      moon_nakshatra_interpretation(moon_row["nakshatra"], moon_row["pada"])))

    sections_html = "\n".join(
        f"<h2>{esc(t)}</h2><p>{esc(x)}</p>" for t, x in sections)

    watermark_css = """
    .watermark { position: fixed; top: 38%; left: 0; width: 100%;
      text-align: center; font-size: 110pt; color: rgba(160,160,160,0.18);
      transform: rotate(-30deg); z-index: -1; letter-spacing: .1em; }
    """ if sample else ""
    watermark_html = "<div class='watermark'>SAMPLE</div>" if sample else ""

    return f"""<!DOCTYPE html>
<html lang="ja"><head><meta charset="utf-8">
<title>鑑定書 ― {esc(meta['date'])}</title>
<style>
@page {{ size: A4; margin: 22mm 18mm;
  @bottom-center {{ content: "鑑定レポート工房 ― 本書は解釈文を含む鑑定書です"; font-size: 8pt; color: #888; }} }}
body {{ font-family: "Noto Serif CJK JP", serif; color: #222; line-height: 1.8; font-size: 10.5pt; }}
h1 {{ font-size: 19pt; border-bottom: 2.5px solid #8a6d2f; padding-bottom: .3em; color: #4a3a12; }}
h2 {{ font-size: 12.5pt; color: #4a3a12; border-left: 4px solid #8a6d2f; padding-left: .5em; margin-top: 1.4em; }}
table {{ border-collapse: collapse; width: 100%; margin: .8em 0; font-size: 10pt; }}
th, td {{ border: 1px solid #b8a888; padding: .35em .6em; text-align: left; }}
th {{ background: #f3ecd9; }}
tr.note td {{ border: none; color: #a33; font-size: 9pt; padding-top: 0; }}
.meta p {{ margin: .15em 0; }}
.basis {{ background: #faf7ef; border: 1px solid #d8cdb2; padding: .6em 1em; font-size: 9.5pt; }}
.disclaimer {{ font-size: 8.5pt; color: #666; border-top: 1px solid #ccc; margin-top: 2em; padding-top: .6em; }}
{watermark_css}
</style></head>
<body>
{watermark_html}
<h1>ヴェーダ占星術 鑑定書</h1>
<div class="meta">
{name_line}
<p>出生日: {esc(meta['date'])}／出生時刻: {esc(time_label)}（UTC{meta['utc_offset']:+g}）</p>
<p>出生地: {esc(meta['place'])}（緯度 {meta['lat']}／経度 {meta['lon']}）</p>
</div>

<h2>計算表（サイデリアル方式）</h2>
<table>
<tr><th>天体</th><th>星座</th><th>度数</th><th>ナクシャトラ</th><th>パダ</th></tr>
{''.join(rows_html)}
</table>

<div class="basis">
<strong>計算根拠</strong><br>
恒星黄道（サイデリアル）／アヤナームシャ: Lahiri {res['ayanamsa']:.4f}°／
天体暦: Swiss Ephemeris／ユリウス日: {res['jd']:.5f}<br>
本書の数値は上記の計算条件で算出したもので、再計算による検証が可能です。
</div>

{sections_html}

<p class="disclaimer">
※ 本書は、出生情報にもとづく天体位置の計算と、伝統的な解釈の枠組みによる読みをまとめたものです。
占いの解釈は一つの見方であり、将来の出来事や結果を保証するものではありません。
出生時刻が未確定の場合、時刻に依存する要素（ラグナ・ハウス等）は断定していません。
</p>
</body></html>"""


def build_html_en(res, meta, sample=False):
    """English version of build_html. Same computed values, English labels/text."""
    esc = html.escape
    time_known = res["time_known"]
    time_label = meta["time"] if meta["time"] else "Unknown (not confirmed)"
    name_line = f"<p class='client'>Client: {esc(meta['name'])}</p>" if meta["name"] else ""

    # ---------------- Chart table ----------------
    rows_html = []
    if time_known:
        lg = res["lagna"]
        rows_html.append(
            f"<tr><td>Lagna (Ascendant)</td><td>{esc(lg['sign'])}</td>"
            f"<td>{fmt_deg(lg)}</td><td>{esc(lg['nakshatra'])}</td><td>{lg['pada']}</td></tr>")
    else:
        rows_html.append(
            "<tr><td>Lagna (Ascendant)</td><td colspan='4'>Not calculated (birth time not confirmed)</td></tr>")
    for pname, row in res["rows"]:
        note = ""
        if pname == "Moon" and not time_known:
            note = " *Position at local noon. The sign may change depending on the actual birth time."
        rows_html.append(
            f"<tr><td>{esc(pname)}</td><td>{esc(row['sign'])}</td>"
            f"<td>{fmt_deg(row)}</td><td>{esc(row['nakshatra'])}</td><td>{row['pada']}</td></tr>"
            + (f"<tr class='note'><td></td><td colspan='4'>{esc(note)}</td></tr>" if note else ""))

    # ---------------- Readings ----------------
    sections = []
    if time_known:
        sections.append(("Reading of the Lagna (Ascendant)", lagna_interpretation_en(res["lagna"]["sign"])))
    else:
        sections.append(("About the Lagna",
                          "Because the birth time is not confirmed, the Lagna (Ascendant) and the houses, "
                          "which depend on the time of birth, are not calculated or stated definitively in "
                          "this report. If the birth time becomes known, a complete version including the "
                          "Lagna can be prepared."))
    moon_row = dict(res["rows"])["Moon"]
    for pname, row in res["rows"]:
        title = f"{pname} in {row['sign']} - Reading"
        text = planet_interpretation_en(pname, row["sign"])
        if pname != "Moon":
            text += nakshatra_note_en(row["nakshatra"])
        sections.append((title, text))
    sections.append(("The Moon's Nakshatra - Foundation of the Mind",
                      moon_nakshatra_interpretation_en(moon_row["nakshatra"], moon_row["pada"])))

    sections_html = "\n".join(
        f"<h2>{esc(t)}</h2><p>{esc(x)}</p>" for t, x in sections)

    watermark_css = """
    .watermark { position: fixed; top: 38%; left: 0; width: 100%;
      text-align: center; font-size: 110pt; color: rgba(160,160,160,0.18);
      transform: rotate(-30deg); z-index: -1; letter-spacing: .1em; }
    """ if sample else ""
    watermark_html = "<div class='watermark'>SAMPLE</div>" if sample else ""

    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<title>Vedic Astrology Report - {esc(meta['date'])}</title>
<style>
@page {{ size: A4; margin: 22mm 18mm;
  @bottom-center {{ content: "Vedic Report Studio - A reading report including interpretive text"; font-size: 8pt; color: #888; }} }}
body {{ font-family: "Noto Serif", "Noto Serif CJK JP", serif; color: #222; line-height: 1.8; font-size: 10.5pt; }}
h1 {{ font-size: 19pt; border-bottom: 2.5px solid #8a6d2f; padding-bottom: .3em; color: #4a3a12; }}
h2 {{ font-size: 12.5pt; color: #4a3a12; border-left: 4px solid #8a6d2f; padding-left: .5em; margin-top: 1.4em; }}
table {{ border-collapse: collapse; width: 100%; margin: .8em 0; font-size: 10pt; }}
th, td {{ border: 1px solid #b8a888; padding: .35em .6em; text-align: left; }}
th {{ background: #f3ecd9; }}
tr.note td {{ border: none; color: #a33; font-size: 9pt; padding-top: 0; }}
.meta p {{ margin: .15em 0; }}
.basis {{ background: #faf7ef; border: 1px solid #d8cdb2; padding: .6em 1em; font-size: 9.5pt; }}
.disclaimer {{ font-size: 8.5pt; color: #666; border-top: 1px solid #ccc; margin-top: 2em; padding-top: .6em; }}
{watermark_css}
</style></head>
<body>
{watermark_html}
<h1>Vedic Astrology Report</h1>
<div class="meta">
{name_line}
<p>Date of birth: {esc(meta['date'])} / Time of birth: {esc(time_label)} (UTC{meta['utc_offset']:+g})</p>
<p>Place of birth: {esc(meta['place'])} (Latitude {meta['lat']} / Longitude {meta['lon']})</p>
</div>

<h2>Chart (Sidereal)</h2>
<table>
<tr><th>Body</th><th>Sign</th><th>Degrees</th><th>Nakshatra</th><th>Pada</th></tr>
{''.join(rows_html)}
</table>

<div class="basis">
<strong>Calculation basis</strong><br>
Sidereal zodiac / Ayanamsa: Lahiri {res['ayanamsa']:.4f} deg /
Ephemeris: Swiss Ephemeris / Julian Day: {res['jd']:.5f}<br>
The values in this report were computed under the conditions above and can be verified by recalculation.
</div>

{sections_html}

<p class="disclaimer">
* {esc(DISCLAIMER_EN)}
</p>
</body></html>"""


def main(argv=None):
    p = argparse.ArgumentParser(description="鑑定レポート工房 Phase 1 - 鑑定書PDF生成")
    p.add_argument("--date", required=True, help="YYYY-MM-DD（現地日付）")
    p.add_argument("--time", default=None, help="HH:MM（現地時刻）。不明なら付けない")
    p.add_argument("--utc-offset", type=float, required=True, help="出生地のUTCオフセット（東京=9）")
    p.add_argument("--lat", type=float, required=True)
    p.add_argument("--lon", type=float, required=True)
    p.add_argument("--place", default="")
    p.add_argument("--name", default="", help="ご依頼者名（任意）")
    p.add_argument("--output", required=True, help="出力PDFパス")
    p.add_argument("--sample", action="store_true", help="透かし「SAMPLE」を入れる（無料枠想定）")
    p.add_argument("--lang", choices=["ja", "en"], default="ja", help="出力言語（既定: ja）")
    args = p.parse_args(argv)

    meta = {
        "date": args.date, "time": args.time, "utc_offset": args.utc_offset,
        "lat": args.lat, "lon": args.lon, "place": args.place, "name": args.name,
    }
    res = compute(args.date, args.time, args.utc_offset, args.lat, args.lon)
    if args.lang == "en":
        html_text = build_html_en(res, meta, sample=args.sample)
    else:
        html_text = build_html(res, meta, sample=args.sample)

    from weasyprint import HTML
    HTML(string=html_text).write_pdf(args.output)
    print(f"PDF written: {args.output} (sample={args.sample}, time_known={res['time_known']}, lang={args.lang})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
