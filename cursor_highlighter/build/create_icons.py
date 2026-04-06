#!/usr/bin/env python3
"""
Generate all Microsoft Store icon assets for Cursor Highlighter.
Requires: pip install Pillow

Output: build/assets/  (PNG icons in all required Store sizes + icon.ico)
"""

import os
import math
from PIL import Image, ImageDraw

# ──────────────────────────────────────────────────────────────────────────────
# Constants
# ──────────────────────────────────────────────────────────────────────────────
BUILD_DIR = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.join(BUILD_DIR, 'assets')

BLUE = (0, 120, 255)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
DARK_BG = (20, 20, 35)


# ──────────────────────────────────────────────────────────────────────────────
# Arrow cursor polygon (scaled from the 64px version in main.py)
# Original coords relative to cx=cy=32 in a 64px icon:
#   (-5,-7), (-5,+5), (-1,+1), (+2,+6), (+4,+5), (+1,0), (+4,0)
# ──────────────────────────────────────────────────────────────────────────────
_ARROW_OFFSETS = [
    (-5, -7), (-5,  5), (-1,  1),
    ( 2,  6), ( 4,  5), ( 1,  0), ( 4,  0),
]


def _arrow_pts(size: int):
    """Return cursor arrow polygon scaled to the given square icon size."""
    cx = cy = size / 2
    scale = size / 64.0
    return [(int(cx + dx * scale), int(cy + dy * scale)) for dx, dy in _ARROW_OFFSETS]


# ──────────────────────────────────────────────────────────────────────────────
# Core icon drawing
# ──────────────────────────────────────────────────────────────────────────────
def draw_icon(size: int, bg_rgba=(255, 255, 255, 255)) -> Image.Image:
    """Draw the square app icon at the given pixel size."""
    img = Image.new('RGBA', (size, size), bg_rgba)

    cx = cy = size / 2
    r = size * 0.3125          # matches main.py: r=20 at size=64

    # --- Soft glow ring ---
    # Build on a transparent overlay so it composites cleanly over any bg.
    glow = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    # Three outer halos, largest→smallest, lowest→highest alpha
    for extra, alpha in [(r * 0.35, 18), (r * 0.22, 32), (r * 0.10, 52)]:
        rr = r + extra
        gd.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=(*BLUE, alpha))
    # Punch a hole at circle edge so only the ring area is coloured
    gd.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(0, 0, 0, 0))
    img = Image.alpha_composite(img, glow)

    draw = ImageDraw.Draw(img)

    # --- Very subtle fill inside circle ---
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(*BLUE, 12))

    # --- Circle border ---
    border = max(2, int(size * 0.04))
    half_b = border / 2
    draw.ellipse(
        [cx - r + half_b, cy - r + half_b,
         cx + r - half_b, cy + r - half_b],
        outline=(*BLUE, 255),
        width=border,
    )

    # --- Cursor arrow ---
    pts = _arrow_pts(size)
    draw.polygon(pts, fill=(*WHITE, 255), outline=(*BLACK, 255))

    return img


def draw_wide(w: int, h: int) -> Image.Image:
    """Wide tile: icon centred in the left square portion."""
    img = Image.new('RGBA', (w, h), (255, 255, 255, 255))
    icon_size = int(h * 0.80)
    icon = draw_icon(icon_size)
    paste_x = (h - icon_size) // 2   # horizontally centred within the square section
    paste_y = (h - icon_size) // 2
    img.paste(icon, (paste_x, paste_y), icon)
    return img


def draw_splash(w: int, h: int) -> Image.Image:
    """Splash screen: icon centred on a dark background."""
    img = Image.new('RGBA', (w, h), (*DARK_BG, 255))
    icon_size = int(min(w, h) * 0.38)
    icon = draw_icon(icon_size, bg_rgba=(*DARK_BG, 255))
    paste_x = (w - icon_size) // 2
    paste_y = (h - icon_size) // 2
    img.paste(icon, (paste_x, paste_y), icon)
    return img


# ──────────────────────────────────────────────────────────────────────────────
# Helpers
# ──────────────────────────────────────────────────────────────────────────────
def save(img: Image.Image, filename: str):
    path = os.path.join(OUT_DIR, filename)
    img.convert('RGBA').save(path, 'PNG')
    w, h = img.size
    print(f'  {filename}  ({w}×{h})')


def make_ico():
    """Build a multi-size .ico file for the Windows executable."""
    sizes = (16, 24, 32, 48, 64, 128, 256)
    frames = [draw_icon(s).convert('RGBA') for s in sizes]
    ico_path = os.path.join(BUILD_DIR, 'assets', 'icon.ico')
    frames[0].save(
        ico_path,
        format='ICO',
        sizes=[(s, s) for s in sizes],
        append_images=frames[1:],
    )
    print(f'  icon.ico  ({", ".join(str(s) for s in sizes)} px)')


# ──────────────────────────────────────────────────────────────────────────────
# Main
# ──────────────────────────────────────────────────────────────────────────────
def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    print(f'Writing assets to: {OUT_DIR}\n')

    # Square44x44Logo
    save(draw_icon(44),   'Square44x44Logo.png')
    save(draw_icon(55),   'Square44x44Logo.scale-125.png')
    save(draw_icon(66),   'Square44x44Logo.scale-150.png')
    save(draw_icon(88),   'Square44x44Logo.scale-200.png')
    save(draw_icon(176),  'Square44x44Logo.scale-400.png')

    # Square150x150Logo
    save(draw_icon(150),  'Square150x150Logo.png')
    save(draw_icon(188),  'Square150x150Logo.scale-125.png')
    save(draw_icon(225),  'Square150x150Logo.scale-150.png')
    save(draw_icon(300),  'Square150x150Logo.scale-200.png')
    save(draw_icon(600),  'Square150x150Logo.scale-400.png')

    # Square310x310Logo
    save(draw_icon(310),  'Square310x310Logo.png')
    save(draw_icon(388),  'Square310x310Logo.scale-125.png')
    save(draw_icon(465),  'Square310x310Logo.scale-150.png')
    save(draw_icon(620),  'Square310x310Logo.scale-200.png')

    # StoreLogo
    save(draw_icon(50),   'StoreLogo.png')
    save(draw_icon(63),   'StoreLogo.scale-125.png')
    save(draw_icon(75),   'StoreLogo.scale-150.png')
    save(draw_icon(100),  'StoreLogo.scale-200.png')
    save(draw_icon(200),  'StoreLogo.scale-400.png')

    # Wide310x150Logo
    save(draw_wide(310,  150),  'Wide310x150Logo.png')
    save(draw_wide(388,  188),  'Wide310x150Logo.scale-125.png')
    save(draw_wide(465,  225),  'Wide310x150Logo.scale-150.png')
    save(draw_wide(620,  300),  'Wide310x150Logo.scale-200.png')
    save(draw_wide(1240, 600),  'Wide310x150Logo.scale-400.png')

    # SplashScreen
    save(draw_splash(620,  300),  'SplashScreen.png')
    save(draw_splash(775,  375),  'SplashScreen.scale-125.png')
    save(draw_splash(930,  450),  'SplashScreen.scale-150.png')
    save(draw_splash(1240, 600),  'SplashScreen.scale-200.png')

    # .ico for the executable
    make_ico()

    print('\nDone.')


if __name__ == '__main__':
    main()
