#!/usr/bin/env python3
"""Wrap a generated QR in the Al Shahbaa card, as printable HTML and a PNG.

The QR is inlined as a data URI so the HTML is a single self-contained file
that survives being emailed or copied to a print shop.

Usage:
    python3 qr/make_card.py --qr qr/bayut-listing-qr.png \
                           --url https://www.bayut.com/l/wwzAcdZE \
                           --name alshahbaa-qr-card
"""
import argparse
import base64
import shutil
import subprocess
from pathlib import Path

OUT_DIR = Path(__file__).resolve().parent

TEMPLATE = """<meta charset="utf-8">
<title>باركود الشهباء للعقارات</title>
<style>
  :root {{ --ink: #000000; --muted: #555555; --line: #cccccc; }}
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0; padding: 32px 16px; background: #f2f2f2; color: var(--ink);
    font-family: "Noto Naskh Arabic", "Segoe UI", Tahoma, Arial, sans-serif;
    display: flex; justify-content: center; align-items: flex-start;
    min-height: 100vh;
  }}
  .card {{
    width: 100%; max-width: 460px; background: #fff;
    border: 2px solid var(--ink); border-radius: 18px; overflow: hidden;
  }}
  header {{
    text-align: center; padding: 30px 20px 22px;
    border-bottom: 2px solid var(--ink);
  }}
  h1 {{
    margin: 0; font-size: 31px; font-weight: 700; letter-spacing: .5px;
    direction: rtl; color: var(--ink);
  }}
  .rule {{ width: 70px; height: 3px; margin: 13px auto 0; background: var(--ink); }}
  .tag {{
    margin: 13px 0 0; font-size: 12.5px; color: var(--muted);
    letter-spacing: 2.6px; text-transform: uppercase;
  }}
  .qr-wrap {{ padding: 28px 30px 16px; text-align: center; }}
  .frame {{
    display: inline-block; padding: 10px;
    border: 1px solid var(--line); border-radius: 14px;
  }}
  .frame img {{ width: 264px; height: 264px; display: block; }}
  .scan {{
    direction: rtl; margin: 18px 0 0; font-size: 17px;
    font-weight: 700; color: var(--ink);
  }}
  .scan span {{
    display: block; font-size: 13px; font-weight: 400;
    color: var(--muted); margin-top: 5px; direction: ltr;
  }}
  .link {{
    margin: 0; padding: 14px 20px 22px; text-align: center;
    font-family: ui-monospace, "Courier New", monospace;
    font-size: 13.5px; color: var(--muted); word-break: break-all;
  }}
  footer {{
    border-top: 1px solid var(--line); padding: 14px 20px; text-align: center;
    font-size: 12.5px; color: var(--muted); direction: rtl;
  }}
  @media print {{ body {{ background: #fff; padding: 0; }} }}
</style>

<div class="card">
  <header>
    <h1>الشهباء للعقارات</h1>
    <div class="rule"></div>
    <p class="tag">Al Shahbaa Real Estate</p>
  </header>

  <div class="qr-wrap">
    <div class="frame">
      <img src="data:image/png;base64,{qr_b64}" alt="باركود إعلان العقار">
    </div>
    <p class="scan">امسح الباركود لعرض العقار
      <span>Scan to view the listing on Bayut</span>
    </p>
  </div>

  <p class="link">{url}</p>

  <footer>الشهباء للعقارات — إعلان على موقع بيوت</footer>
</div>
"""

# Playwright ships no browser here; the image the environment provides is used
# instead. Falls back to any chrome on PATH.
CHROME_CANDIDATES = [
    "/opt/pw-browsers/chromium-1194/chrome-linux/chrome",
    shutil.which("chromium") or "",
    shutil.which("google-chrome") or "",
]


def find_chrome() -> str | None:
    return next((c for c in CHROME_CANDIDATES if c and Path(c).exists()), None)


def render_png(html_path: Path, png_path: Path) -> bool:
    """Screenshot the card. Optional — the HTML is the deliverable either way."""
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print("  (playwright not installed — PNG skipped, open the HTML instead)")
        return False
    chrome = find_chrome()
    if chrome is None:
        print("  (no chromium found — PNG skipped, open the HTML instead)")
        return False

    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=chrome, args=["--no-sandbox"])
        page = browser.new_page(viewport={"width": 492, "height": 780},
                                device_scale_factor=3)
        page.goto(html_path.resolve().as_uri())
        page.add_style_tag(content="body{background:#fff;padding:16px}")
        page.wait_for_timeout(700)
        page.locator(".card").screenshot(path=str(png_path))
        browser.close()
    return True


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--qr", type=Path, required=True, help="QR PNG to embed")
    p.add_argument("--url", required=True, help="URL printed under the code")
    p.add_argument("--name", default="alshahbaa-qr-card", help="output prefix")
    args = p.parse_args()

    html_path = OUT_DIR / f"{args.name}.html"
    html_path.write_text(TEMPLATE.format(
        qr_b64=base64.b64encode(args.qr.read_bytes()).decode(), url=args.url,
    ))
    print(f"wrote {html_path.name}")

    png_path = OUT_DIR / f"{args.name}.png"
    if render_png(html_path, png_path):
        print(f"wrote {png_path.name}")


if __name__ == "__main__":
    main()
