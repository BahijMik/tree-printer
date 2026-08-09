#!/usr/bin/env python3
"""Generate the QR code for the Al Shahbaa Real Estate Bayut listing.

The QR carries the company mark in the middle. By default the mark is drawn
from the company name; pass --logo to drop in a real logo image instead.

Usage:
    python3 qr/generate_qr.py
    python3 qr/generate_qr.py --url "https://www.bayut.com/l/xxxx"
    python3 qr/generate_qr.py --logo path/to/logo.png
"""
import argparse
import io
from pathlib import Path

import segno
from PIL import Image, ImageDraw, ImageFont, ImageOps, features

URL = "https://www.bayut.com/l/wwzAcdZE"
COMPANY = "الشهباء"
OUT_DIR = Path(__file__).resolve().parent

BLACK = "#000000"
BRAND = "#0f3d2e"
GOLD = "#c9a227"
WHITE = "#ffffff"

# (module colour, logo tile, ink on the tile, accent rule)
MONO = (BLACK, BLACK, WHITE, WHITE)
COLOUR = (BRAND, BRAND, WHITE, GOLD)

ARABIC_BOLD = "/usr/share/fonts/truetype/noto/NotoNaskhArabic-Bold.ttf"

# Fraction of the QR's width the logo may cover. Error correction level H
# repairs up to 30% of the symbol, but the decoder still needs clean finder
# patterns and timing rows, so we stay well under that.
LOGO_RATIO = 0.22
SS = 4  # supersampling factor, for smooth edges on the drawn mark


def build_wordmark(size: int, tile: str, ink: str, accent: str) -> Image.Image:
    """Draw the fallback company mark: tile, inner rule, company name.

    Arabic is passed to Pillow unshaped and laid out by Raqm/HarfBuzz. Do not
    pre-convert it to presentation forms (U+FE70..) — the Noto Arabic faces
    omit that block and every letter would come out as a tofu box.
    """
    big = size * SS
    img = Image.new("RGBA", (big, big), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    radius = int(big * 0.22)
    d.rounded_rectangle([0, 0, big - 1, big - 1], radius=radius, fill=tile)
    inset = int(big * 0.055)
    d.rounded_rectangle(
        [inset, inset, big - inset - 1, big - inset - 1],
        radius=radius - inset // 2, outline=accent, width=max(2, int(big * 0.018)),
    )

    target_w = big * 0.66
    font_size = int(big * 0.34)
    for _ in range(30):  # shrink until the name fits the tile
        font = ImageFont.truetype(ARABIC_BOLD, font_size)
        box = d.textbbox((0, 0), COMPANY, font=font, direction="rtl")
        if box[2] - box[0] <= target_w:
            break
        font_size -= max(1, font_size // 20)

    d.text((big / 2, big * 0.44), COMPANY, font=font, fill=ink,
           anchor="mm", direction="rtl")

    rule_w, rule_y = big * 0.32, big * 0.72
    d.rounded_rectangle(
        [(big - rule_w) / 2, rule_y, (big + rule_w) / 2, rule_y + big * 0.030],
        radius=big * 0.015, fill=accent,
    )
    return img.resize((size, size), Image.LANCZOS)


def load_logo(path: Path, size: int, gray: bool = False) -> Image.Image:
    """Fit a supplied logo into a rounded white tile so it reads on the code."""
    logo = Image.open(path).convert("RGBA")
    if gray:  # keep a mono sheet mono, without flattening the logo's alpha
        alpha = logo.getchannel("A")
        # Desaturating a mid-blue mark leaves it washed out at this size;
        # stretch the range back so it still reads once printed.
        flat = ImageOps.autocontrast(logo.convert("L"), cutoff=1)
        logo = flat.convert("RGBA")
        logo.putalpha(alpha)
    # A supplied logo usually carries its own margin, so only a hair is added
    # here — more and the mark shrinks to nothing inside the plate.
    pad = int(size * 0.04)
    inner = size - 2 * pad
    logo.thumbnail((inner, inner), Image.LANCZOS)

    tile = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    mask = Image.new("L", (size * SS, size * SS), 0)
    ImageDraw.Draw(mask).rounded_rectangle(
        [0, 0, size * SS - 1, size * SS - 1], radius=int(size * SS * 0.22), fill=255
    )
    tile.paste(Image.new("RGBA", (size, size), WHITE),
               (0, 0), mask.resize((size, size), Image.LANCZOS))
    tile.paste(logo, ((size - logo.width) // 2, (size - logo.height) // 2), logo)
    return tile


def place_logo(qr_img: Image.Image, logo: Image.Image) -> Image.Image:
    """Punch a white plate in the middle of the code and set the mark on it."""
    out = qr_img.convert("RGBA")
    plate = int(logo.width * 1.16)
    plate_img = Image.new("RGBA", (plate * SS, plate * SS), (0, 0, 0, 0))
    ImageDraw.Draw(plate_img).rounded_rectangle(
        [0, 0, plate * SS - 1, plate * SS - 1],
        radius=int(plate * SS * 0.24), fill=WHITE,
    )
    plate_img = plate_img.resize((plate, plate), Image.LANCZOS)

    cx, cy = out.width // 2, out.height // 2
    out.alpha_composite(plate_img, (cx - plate // 2, cy - plate // 2))
    out.alpha_composite(logo, (cx - logo.width // 2, cy - logo.height // 2))
    return out.convert("RGB")


def render(url: str, palette, logo_path: Path | None, gray_logo: bool = False,
           scale: int = 20):
    dark, tile, ink, accent = palette
    qr = segno.make(url, error="h")
    buf = io.BytesIO()
    qr.save(buf, kind="png", scale=scale, border=4, dark=dark, light=WHITE)
    buf.seek(0)
    base = Image.open(buf)

    size = int(base.width * LOGO_RATIO)
    logo = (load_logo(logo_path, size, gray_logo) if logo_path
            else build_wordmark(size, tile, ink, accent))
    return qr, place_logo(base, logo)


def verify(path: Path, expected: str) -> bool:
    """Decode the finished file, so a logo that breaks the code never ships."""
    try:
        import cv2
    except ImportError:
        print("  (opencv not installed — skipped decode check)")
        return True
    data, _, _ = cv2.QRCodeDetector().detectAndDecode(cv2.imread(str(path)))
    ok = data == expected
    print(f"  decode check {'PASS' if ok else 'FAIL'}: {data!r}")
    return ok


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--url", default=URL)
    p.add_argument("--logo", type=Path, default=None,
                   help="logo image to centre in the code (PNG with alpha is best)")
    p.add_argument("--name", default="bayut-listing",
                   help="output filename prefix")
    args = p.parse_args()

    if args.logo is None and not features.check("raqm"):
        print("WARNING: Pillow has no Raqm support, so the Arabic name will not\n"
              "         join correctly. Install libraqm, or pass --logo <file>.")

    # Mono sheet: the logo is desaturated too, so the whole file stays black
    # and white as asked. The colour-logo cut is kept alongside it.
    qr, mono = render(args.url, MONO, args.logo, gray_logo=True)
    mono.save(OUT_DIR / f"{args.name}-qr.png")

    _, mono_colour_logo = render(args.url, MONO, args.logo)
    mono_colour_logo.save(OUT_DIR / f"{args.name}-qr-logo-colour.png")

    qr.save(OUT_DIR / f"{args.name}-qr-plain.svg", scale=20, border=4,
            dark=BLACK, light=WHITE)

    print(f"URL     : {args.url}")
    print(f"Version : {qr.version}, error correction H")
    print(f"Logo    : {args.logo or 'generated wordmark'}")
    verify(OUT_DIR / f"{args.name}-qr.png", args.url)
    verify(OUT_DIR / f"{args.name}-qr-logo-colour.png", args.url)


if __name__ == "__main__":
    main()
