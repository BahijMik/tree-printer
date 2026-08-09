#!/usr/bin/env python3
"""Generate the QR code for the Al Shahbaa Real Estate Bayut listing.

Usage:
    python3 qr/generate_qr.py [url]

Outputs PNG (print) and SVG (scalable) next to this script.
"""
import sys
from pathlib import Path

import segno

URL = "https://www.bayut.com/l/wwzAcdZE"
OUT_DIR = Path(__file__).resolve().parent
BRAND_DARK = "#0f3d2e"


def main() -> None:
    url = sys.argv[1] if len(sys.argv) > 1 else URL

    # error="h" keeps the code readable even if a logo covers part of it
    # or the print gets scuffed.
    qr = segno.make(url, error="h")

    qr.save(OUT_DIR / "bayut-listing-qr.png", scale=20, border=4,
            dark=BRAND_DARK, light="#ffffff")
    qr.save(OUT_DIR / "bayut-listing-qr.svg", scale=20, border=4,
            dark=BRAND_DARK, light="#ffffff")
    qr.save(OUT_DIR / "bayut-listing-qr-bw.png", scale=20, border=4)

    print(f"URL      : {url}")
    print(f"Version  : {qr.version} ({qr.symbol_size(scale=1)[0]} modules)")
    print(f"Written  : {OUT_DIR}")


if __name__ == "__main__":
    main()
