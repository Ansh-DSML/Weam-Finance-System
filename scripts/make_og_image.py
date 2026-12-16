"""
FILE: scripts/make_og_image.py
DOES: Draws the 1200x630 picture shown when a page of the site is shared (Open Graph and Twitter card): the site's own look, a rounded yellow box on the white page, an eased gradient with grain, the wordmark on a glass pill,
      the tagline, and a frosted slip with the one-line description. No browser is needed: it is drawn with Pillow and numpy.
HOLDS: The gradient (the same smoothstep curve as scripts/ease_gradients.py), the grain, a small glass renderer (blurred backdrop, eased white body, a bright rim on the top and left and a rim in the surface's own yellow on
      the other two, a tinted drop shadow) and the layout. The lettering is not drawn from a font file (the theme's fonts are woff2, which Pillow cannot read): scripts/og_text_mask.png is an alpha mask of it, cut from the picture
      that was rendered in Schibsted Grotesk and Tinos. To change the words, render the lettering again in a browser (same two fonts, ink #362C14) and replace the mask, then update the boxes below.
      The picture states only the tagline: no number, customer, logo or certificate, so it can never contradict docs/CLAIMS_REGISTER.md.
Run:  python scripts/make_og_image.py   (needs Pillow and numpy; writes wordpress/wp-content/themes/weam/assets/img/og-default.png, under 400 KB)
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
THEME = ROOT / "wordpress/wp-content/themes/weam"
OUT = THEME / "assets/img/og-default.png"
MASK = Path(__file__).resolve().parent / "og_text_mask.png"
W, H = 1200, 630

PAPER, YELLOW, LIGHT_YELLOW, INK, AMBER = (249, 251, 252), (255, 201, 12), (254, 222, 101), (54, 44, 20), (122, 89, 0)

# where each piece of lettering sits in the mask (left, top, right, bottom)
BRAND = (81, 85, 473, 126)
HEAD = (80, 211, 910, 405)
SUB_1 = (82, 481, 664, 515)          # "Finance operations and intelligence for"
SUB_JOIN = (675, 481, 760, 515)      # "multi-", which the old layout left stranded at the end of line one: it moves down to join "location"
SUB_2 = (82, 522, 321, 551)          # "location brands."
LINE_STEP = 41                       # the distance from line one to line two of the subtitle


def ease(t):
    import numpy as np
    t = np.clip(t, 0.0, 1.0)
    return t * t * (3 - 2 * t)


def gradient(w, h, angle_deg, a, b):
    """CSS-style linear-gradient(angle, a, b) with the eased curve, as an (h, w, 3) float array."""
    import numpy as np
    ang = np.radians(angle_deg)
    dx, dy = np.sin(ang), -np.cos(ang)
    ys, xs = np.mgrid[0:h, 0:w].astype(float)
    proj = (xs - w / 2) * dx + (ys - h / 2) * dy
    half = abs(w / 2 * dx) + abs(h / 2 * dy)
    t = ease((proj + half) / (2 * half))[..., None]
    return np.array(a, float) * (1 - t) + np.array(b, float) * t


def eased_alpha(w, h, angle_deg, start, end):
    return gradient(w, h, angle_deg, (start,) * 3, (end,) * 3)[..., 0]


def rounded(size, box, radius, scale=3):
    """An anti-aliased rounded-rectangle mask (0 to 1 floats) of the given canvas size."""
    from PIL import Image, ImageDraw
    import numpy as np
    big = Image.new("L", (size[0] * scale, size[1] * scale), 0)
    ImageDraw.Draw(big).rounded_rectangle([v * scale for v in box], radius=radius * scale, fill=255)
    return np.asarray(big.resize(size, Image.LANCZOS)).astype(float) / 255


def shifted(m, dx, dy):
    import numpy as np
    out = np.zeros_like(m)
    h, w = m.shape
    ys, ye = max(dy, 0), min(h + dy, h)
    xs, xe = max(dx, 0), min(w + dx, w)
    out[ys:ye, xs:xe] = m[ys - dy:ye - dy, xs - dx:xe - dx]
    return out


def glass(img, mask, body=(0.74, 0.30), shadow=True):
    """Lay a piece of liquid glass over img (an (h, w, 3) float array) inside mask: tinted drop shadow, the blurred and slightly saturated backdrop, an eased white body, a specular spot, and the rims."""
    import numpy as np
    from PIL import Image, ImageEnhance, ImageFilter
    h, w = mask.shape
    out = img.copy()
    if shadow:
        sh = np.asarray(Image.fromarray((shifted(mask, 0, 22) * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(20))).astype(float) / 255
        out = out * (1 - 0.38 * sh[..., None]) + np.array(AMBER, float) * 0.38 * sh[..., None]
    back = Image.fromarray(np.clip(img, 0, 255).astype("uint8")).filter(ImageFilter.GaussianBlur(16))
    back = ImageEnhance.Color(back).enhance(1.7)
    back = ImageEnhance.Brightness(back).enhance(1.04)
    out = out * (1 - mask[..., None]) + np.asarray(back).astype(float) * mask[..., None]
    ys, xs = np.where(mask > 0.5)
    x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
    bw, bh = x1 - x0 + 1, y1 - y0 + 1
    alpha = np.zeros((h, w))
    alpha[y0:y1 + 1, x0:x1 + 1] = eased_alpha(bw, bh, 145, body[0], body[1])
    gy, gx = np.mgrid[0:h, 0:w].astype(float)
    spot = ease(1 - np.hypot(gx - (x0 + bw * 0.24), gy - (y0 - bh * 0.1)) / (max(bw, bh) * 0.55)) * 0.9
    veil = np.zeros((h, w))
    veil[y0:y1 + 1, x0:x1 + 1] = eased_alpha(bw, bh, 180, 0.4, 0.0)
    a = np.clip(1 - (1 - alpha) * (1 - spot * 0.55) * (1 - veil), 0, 1) * mask
    out = out * (1 - a[..., None]) + 255.0 * a[..., None]
    lit = np.clip(mask - shifted(mask, 0, 2), 0, 1) + np.clip(mask - shifted(mask, 2, 0), 0, 1) * 0.6          # the top and left rims
    cool = np.clip(mask - shifted(mask, 0, -2), 0, 1) * 0.7 + np.clip(mask - shifted(mask, -2, 0), 0, 1) * 0.45   # the bottom and right rims, in the surface's own yellow
    out = out * (1 - np.clip(lit, 0, 1)[..., None] * 0.95) + 255.0 * np.clip(lit, 0, 1)[..., None] * 0.95
    out = out * (1 - np.clip(cool, 0, 1)[..., None]) + np.array(LIGHT_YELLOW, float) * np.clip(cool, 0, 1)[..., None]
    return out


def text(img, mask_img, box, at, color=INK):
    """Paste a piece of the lettering (its alpha from the mask) with its top left corner at `at`."""
    import numpy as np
    l, t, r, b = box
    piece = np.asarray(mask_img.crop(box)).astype(float) / 255
    x, y = at
    region = img[y:y + (b - t), x:x + (r - l)]
    region[:] = region * (1 - piece[..., None]) + np.array(color, float) * piece[..., None]


def main() -> int:
    try:
        import numpy as np
        from PIL import Image
    except ImportError:
        print("Pillow and numpy are needed to draw the picture (pip install pillow numpy).")
        return 1
    mask_img = Image.open(MASK).convert("L")
    img = np.zeros((H, W, 3)) + np.array(PAPER, float)

    # the box: eased yellow, a pale sheen from the top right, grain
    box = rounded((W, H), (24, 24, W - 24, H - 24), 52)
    sun = gradient(W, H, 160, YELLOW, LIGHT_YELLOW)
    sheen = eased_alpha(W, H, 205, 0.55, 0.0)[..., None]
    sun = sun * (1 - sheen) + 255.0 * sheen
    img = img * (1 - box[..., None]) + sun * box[..., None]
    rng = np.random.default_rng(7)
    grain = np.clip(rng.normal(0.07, 0.07, (H, W)), 0, 0.22)
    grain = np.round(grain / 0.055) * 0.055                      # a few discrete levels keep the picture small once it is saved with a palette
    img = img * (1 - (grain * box)[..., None]) + np.array(INK, float) * (grain * box)[..., None]

    # the wordmark on a glass pill, like the header
    bw = BRAND[2] - BRAND[0]
    pill = rounded((W, H), (64, 68, 64 + bw + 60, 68 + 76), 38)
    img = glass(img, pill)
    text(img, mask_img, BRAND, (64 + 30, 68 + 18))

    # the tagline, free standing and large
    text(img, mask_img, HEAD, (80, 192))

    # the description on a frosted slip, with "multi-" brought down to join "location" (no stranded hyphen)
    sub_w = SUB_1[2] - SUB_1[0]
    slip = rounded((W, H), (64, 428, 64 + sub_w + 60, 428 + 126), 30)
    img = glass(img, slip, body=(0.82, 0.62))
    x0, y0 = 64 + 30, 428 + 22
    text(img, mask_img, SUB_1, (x0, y0))
    text(img, mask_img, SUB_JOIN, (x0, y0 + LINE_STEP))
    text(img, mask_img, SUB_2, (x0 + (SUB_JOIN[2] - SUB_JOIN[0]) + 1, y0 + LINE_STEP + 1))

    # three glass tiles on the right, the tools coming together (no logo, no name: nothing here is a claim)
    for (cx, cy, size, tilt, body) in ((1000, 214, 150, -9, (0.74, 0.34)), (1058, 372, 128, 7, (0.7, 0.3)), (940, 468, 108, -4, (0.78, 0.4))):
        tile = Image.fromarray((rounded((W, H), (cx - size // 2, cy - size // 2, cx + size // 2, cy + size // 2), size * 0.3) * 255).astype("uint8"))
        tile = tile.rotate(tilt, resample=Image.BICUBIC, center=(cx, cy))
        img = glass(img, np.asarray(tile).astype(float) / 255, body=body)
    # a tick on the top tile: the connection made
    from PIL import ImageDraw
    disc = Image.new("L", (W * 3, H * 3), 0)
    d = ImageDraw.Draw(disc)
    cx, cy, r = 1000, 214, 34
    d.ellipse([(cx - r) * 3, (cy - r) * 3, (cx + r) * 3, (cy + r) * 3], fill=255)
    dm = np.asarray(disc.resize((W, H), Image.LANCZOS)).astype(float) / 255
    img = img * (1 - dm[..., None]) + np.array(INK, float) * dm[..., None]
    tick = Image.new("L", (W * 3, H * 3), 0)
    ImageDraw.Draw(tick).line([((cx - 15) * 3, (cy + 1) * 3), ((cx - 4) * 3, (cy + 12) * 3), ((cx + 16) * 3, (cy - 11) * 3)], fill=255, width=18, joint="curve")
    tm = np.asarray(tick.resize((W, H), Image.LANCZOS)).astype(float) / 255
    img = img * (1 - tm[..., None]) + np.array(YELLOW, float) * tm[..., None]

    final = Image.fromarray(np.clip(np.round(img), 0, 255).astype("uint8"), "RGB")
    pal = final.quantize(colors=256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    pal.save(OUT, optimize=True)
    size = OUT.stat().st_size
    print(f"wrote {OUT.relative_to(ROOT)} ({size // 1024} KB)")
    return 0 if size < 400_000 else 1            # a share picture should stay small: platforms drop large ones


if __name__ == "__main__":
    sys.exit(main())
