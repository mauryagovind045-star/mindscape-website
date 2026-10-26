#!/usr/bin/env python3
"""Generate the site favicon set from the Mindscape logo monogram.

Google Search shows a site's favicon next to the result. It needs a square
icon, ideally a multiple of 48px, reachable at a stable URL and linked from
the page <head>. The wordmark logo is 600x200, so we crop the gold house
monogram out of it and centre it on a square brand-dark canvas.

Run after changing the logo:  python3 tools/make_favicons.py
"""
import os
from PIL import Image, ImageEnhance

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOGO = os.path.join(ROOT, "assets", "mindscape-logo-dark-600x200.png")

MARK_BOX = (32, 26, 128, 97)   # monogram bounds inside the logo
BG = (15, 15, 13)              # brand near-black, matches the logo canvas

# The monogram is fine gold linework, so it muddies at tab size. Small icons
# get less padding and a contrast lift to keep the lines readable; large ones
# stay airy. (fill = monogram width as a share of the square, contrast boost)
TUNING = [
    (16, 0.95, 1.40),
    (32, 0.88, 1.15),
    (48, 0.84, 1.05),
    (999, 0.80, 1.00),
]


def tuning(size):
    return next((f, c) for cap, f, c in TUNING if size <= cap)

PNGS = {
    "assets/favicon-48.png": 48,
    "assets/favicon-96.png": 96,
    "assets/favicon-192.png": 192,
    "assets/apple-touch-icon.png": 180,
}
ICO = "favicon.ico"
ICO_SIZES = [16, 32, 48]


def square(mark, size):
    """Centre the monogram on a square brand-dark canvas of `size` px."""
    fill, contrast = tuning(size)
    w = max(1, round(size * fill))
    h = max(1, round(w * mark.height / mark.width))
    scaled = mark.resize((w, h), Image.LANCZOS)
    if contrast != 1.0:
        scaled = ImageEnhance.Contrast(scaled).enhance(contrast)
    canvas = Image.new("RGB", (size, size), BG)
    canvas.paste(scaled, ((size - w) // 2, (size - h) // 2))
    return canvas


def main():
    mark = Image.open(LOGO).convert("RGB").crop(MARK_BOX)
    for path, size in PNGS.items():
        out = os.path.join(ROOT, path)
        square(mark, size).save(out, "PNG", optimize=True)
        print(f"  ✓ {path}  ({size}x{size})")

    out = os.path.join(ROOT, ICO)
    frames = [square(mark, s) for s in ICO_SIZES]
    frames[-1].save(out, "ICO", sizes=[(s, s) for s in ICO_SIZES],
                    append_images=frames[:-1])
    print(f"  ✓ {ICO}  ({'/'.join(str(s) for s in ICO_SIZES)})")


if __name__ == "__main__":
    print("Generating favicons from the logo monogram:")
    main()
    print("Done.")
