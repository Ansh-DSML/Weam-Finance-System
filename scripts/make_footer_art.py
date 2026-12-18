"""
FILE: scripts/make_footer_art.py
DOES: Draws the picture at the bottom of every page's footer: a long-exposure photograph in the making, rings of red, white and blue light trails on black with a dollar sign built of
      sparks (warm, white and cool, like the rings) standing in the middle, and a tiny figure with a long shadow on the near ring. It is a still picture: nothing in it moves, which is the point.
      No browser and no stock photo are needed: it is drawn with Pillow and numpy.
HOLDS: The camera (a pinhole looking across a flat ground at rings centred on the dollar sign, so the rings are flat ellipses that grow fatter toward the viewer), the colour ramp from the
      middle outward (dark disc, white ring, orange, a wide red band, a dark gap, blue, a bright white-blue ring, then outer blue and white sweeps), light trails drawn as long arcs that add
      up like a long exposure, the dotted floor in the near field, the dollar sign (two arcs and a bar, filled with coloured sparks on a plate of its own, so the rings' contrast curve cannot burn it out) and the figure with its shadow. The colours
      are averaged and then given a brightness from how many trails cross a pixel, so a red band stays red instead of burning to white; a contrast curve then deepens the gaps between the rings. The empty sky is exactly #0D0D0D (13, 13, 13), the same black as
      the footer's own background, so the picture has no edge. Everything is seeded: running it twice writes the same picture.
Run:  python scripts/make_footer_art.py   (needs Pillow and numpy; writes wordpress/wp-content/themes/weam/assets/img/footer-trails.webp, under 450 KB)
      python scripts/make_footer_art.py --scale 0.5 --out preview.png   (half size, for looking at a change quickly)
"""
from __future__ import annotations

import argparse
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "wordpress/wp-content/themes/weam/assets/img/footer-trails.webp"
BASE = 13                                   # #0D0D0D, the footer's own black

# the camera, in pixels of the 2400 x 1200 picture
W0, H0 = 2400, 1200
CX0, CY0 = 1200.0, 800.0                    # the dollar sign's foot, where every ring is centred
FOCAL = 2200.0                              # how fast the rings widen toward the viewer
DROP = 235.0                                # how far below the centre the near side of a small ring falls

# From the middle outward: (distance from the centre as a share of half the picture width, colour, how many trails live there).
RAMP = [
    (0.00, (30, 46, 56), 0.05), (0.06, (44, 64, 76), 0.12), (0.09, (150, 160, 182), 0.55), (0.14, (208, 204, 214), 0.9), (0.18, (238, 228, 238), 1.5),
    (0.21, (198, 184, 172), 0.8), (0.25, (226, 178, 152), 0.8), (0.29, (208, 146, 114), 0.9), (0.33, (220, 146, 100), 1.1), (0.37, (228, 112, 66), 1.4),
    (0.40, (231, 62, 32), 2.2), (0.44, (229, 42, 24), 2.8), (0.48, (215, 35, 31), 2.8), (0.52, (182, 33, 23), 2.3), (0.56, (152, 33, 31), 1.6),
    (0.60, (104, 42, 46), 0.65), (0.63, (56, 44, 66), 0.25), (0.67, (52, 78, 130), 0.9), (0.72, (58, 90, 148), 1.0), (0.76, (72, 108, 170), 1.0),
    (0.80, (150, 172, 214), 1.1), (0.83, (208, 218, 238), 1.7), (0.86, (120, 146, 196), 1.2), (0.90, (72, 104, 168), 1.0), (0.94, (46, 72, 128), 0.8),
    (1.00, (52, 88, 146), 0.8), (1.06, (130, 160, 214), 0.9), (1.12, (50, 86, 164), 1.0), (1.20, (30, 46, 100), 0.6), (1.28, (170, 196, 236), 0.7),
    (1.36, (40, 72, 146), 0.7), (1.55, (24, 40, 96), 0.35), (1.80, (16, 26, 60), 0.15),
]
SPARKS = [  # colour, share: the dollar sign is made of the same warm, white and cool lights as the rings
    ((255, 140, 56), .26), ((238, 64, 40), .14), ((236, 240, 255), .12), ((70, 196, 200), .15), ((84, 132, 255), .17), ((255, 196, 84), .10), ((180, 110, 255), .06),
]
CURVE, LIFT, SATURATION = 1.22, 1.16, 1.14  # the contrast curve on the rings: gaps darker, highlights brighter, colours deeper


class Picture:
    def __init__(self, scale: float, seed: int = 2026) -> None:
        self.s = scale
        self.w, self.h = int(round(W0 * scale)), int(round(H0 * scale))
        self.cx, self.cy = CX0 * scale, CY0 * scale
        self.f, self.a = FOCAL * scale, DROP * scale
        self.half = 1200.0 * scale
        self.rng = np.random.default_rng(seed)
        shape = (self.h, self.w)
        self.acc = np.zeros((4,) + shape, np.float32)           # r*w, g*w, b*w, w: the colours are averaged, then given a brightness
        self.sign_acc = np.zeros((4,) + shape, np.float32)      # the dollar sign's own plate, developed like the rings but without their contrast curve, then laid over them

    # ---- the camera -------------------------------------------------------------------------------------------------------
    def project(self, q, theta):
        rho = q * self.half / self.f                              # the ring's radius as a share of the camera's distance
        depth = 1.0 - rho * np.sin(theta)                         # sin(theta) = 1 is the side nearest the viewer
        return self.cx + self.f * rho * np.cos(theta) / depth, self.cy + self.a * (1.0 / depth - 1.0)

    # ---- one pass of light onto the plate ------------------------------------------------------------------------------------
    def splat(self, x, y, wt, col, plate=None) -> None:
        plate = self.acc if plate is None else plate
        ok = (x > 1) & (x < self.w - 2) & (y > 1) & (y < self.h - 2)
        x, y, wt, col = x[ok], y[ok], wt[ok], col[ok]
        x0, y0 = np.floor(x).astype(np.int64), np.floor(y).astype(np.int64)
        fx, fy = (x - x0).astype(np.float32), (y - y0).astype(np.float32)
        n = self.w * self.h
        for dx, dy, k in ((0, 0, (1 - fx) * (1 - fy)), (1, 0, fx * (1 - fy)), (0, 1, (1 - fx) * fy), (1, 1, fx * fy)):
            idx = (y0 + dy) * self.w + (x0 + dx)
            ww = wt * k
            plate[3] += np.bincount(idx, ww, n).reshape(self.h, self.w).astype(np.float32)
            for c in range(3):
                plate[c] += np.bincount(idx, ww * col[:, c], n).reshape(self.h, self.w).astype(np.float32)

    # ---- the rings ---------------------------------------------------------------------------------------------------------------
    def ramp(self, q):
        qs = np.array([r[0] for r in RAMP])
        cols = np.array([r[1] for r in RAMP], np.float32)
        dens = np.array([r[2] for r in RAMP], np.float32)
        return np.stack([np.interp(q, qs, cols[:, c]) for c in range(3)], axis=1), np.interp(q, qs, dens)

    def trails(self, count: int) -> None:
        rng = self.rng
        grid = np.linspace(0.04, 1.8, 4000)
        _, dens = self.ramp(grid)
        clump = np.convolve(rng.random(grid.size), np.hanning(21) / np.hanning(21).sum(), "same")        # bands of crowded and empty trails, like real star trails
        clump = (clump - clump.min()) / (clump.max() - clump.min())
        pdf = dens * (0.12 + 1.8 * clump ** 1.3)
        cdf = np.cumsum(pdf) / pdf.sum()
        qs = np.interp(rng.random(count), cdf, grid)
        for lo in range(0, count, 140):
            self.arc_batch(qs[lo:lo + 140])

    def arc_batch(self, qs) -> None:
        rng = self.rng
        y_floor = float(self.project(0.9, np.array([math.pi / 2]))[1][0])

        def zone(y):                                                                                   # below the white ring the trails give way to the dotted floor
            return np.clip(1.0 - (y - y_floor) / (0.07 * self.h), 0.08, 1.0) if q > 0.92 else 1.0

        xs, ys, ws, cs = [], [], [], []
        for q in qs:
            rho = q * self.half / self.f
            if rho >= 0.92:
                continue
            col, _ = self.ramp(np.array([q + rng.normal(0, 0.004)]))
            col = col[0] * (1 + rng.normal(0, 0.07, 3).clip(-.15, .15))
            roll = rng.random()
            gain = float(np.exp(rng.normal(0, 0.55)))
            if roll < 0.05:
                col, gain = col * .35 + 255 * .65, gain * 1.5                                        # a bright white streak
            elif roll < 0.12:
                gain *= 0.4
            span = rng.uniform(1.1 * math.pi, 2 * math.pi)
            start = rng.uniform(0, 2 * math.pi)
            speed = max(self.f * rho / max(1 - rho, 0.08), 1.0)                                       # the fastest the line moves across the picture (its near side)
            d_theta = 0.8 * self.s / speed
            theta = start + np.arange(0, span, d_theta, dtype=np.float64)
            harmonics = rng.choice([1, 2, 3, 4, 5], 3, replace=False)
            phases = rng.uniform(0, 2 * math.pi, 3)
            mod = sum(np.sin(h * theta + p) * a for h, p, a in zip(harmonics, phases, (1.0, .7, .45), strict=True))
            mod = 0.45 + 0.55 * (mod / 2.15 * .5 + .5)                                               # 0.45 to 1.0, slowly changing along the ring
            near = 0.05 + 0.95 * (0.5 + 0.5 * np.sin(theta)) ** 1.7                                  # the side nearest the viewer is brightest, the far side is faint
            fade = np.clip(np.minimum(theta - theta[0], theta[-1] - theta) / (0.12 * span), 0, 1) if theta.size > 8 else np.ones_like(theta)
            fade = fade * fade * (3 - 2 * fade)
            for dq, share in ((-0.0007, .5), (0.0, 1.0), (0.0007, .5)):
                x, y = self.project(q + dq, theta)
                ds = np.hypot(np.gradient(x), np.gradient(y))
                w = (gain * share * 0.17 * ds * mod * near * fade * zone(y)).astype(np.float32)
                xs.append(x.astype(np.float32))
                ys.append(y.astype(np.float32))
                ws.append(w)
                cs.append(np.broadcast_to(col.astype(np.float32), (x.size, 3)))
        if xs:
            self.splat(np.concatenate(xs), np.concatenate(ys), np.concatenate(ws), np.concatenate(cs))

    def floor(self) -> None:
        """The near field: rows of small dots, one row per far ring, brightest just under the white ring and gone at the bottom of the picture."""
        rng = self.rng
        xs, ys, ws, cs = [], [], [], []
        q = 0.93
        while q < 1.62:
            rho = q * self.half / self.f
            speed = self.f * rho / max(1 - rho, 0.1)
            d_theta = (7.0 * self.s * rng.uniform(0.85, 1.2)) / speed
            theta = np.arange(math.pi / 2 - 1.35, math.pi / 2 + 1.35, d_theta) + rng.uniform(0, d_theta)
            x, y = self.project(q, theta)
            fade = np.clip((self.h - y) / (0.34 * self.h), 0, 1) ** 1.3 * np.clip((y - self.cy) / (0.08 * self.h), 0, 1)
            w = (rng.uniform(0.3, 1.0, theta.size) * fade * 1.7).astype(np.float32)
            blend = rng.uniform(0.2, 0.9, theta.size)[:, None]
            col = (np.array([86, 118, 190], np.float32) * (1 - blend) + np.array([206, 214, 236], np.float32) * blend)
            xs.append(x.astype(np.float32))
            ys.append(y.astype(np.float32))
            ws.append(w)
            cs.append(col)
            q += rng.uniform(0.0028, 0.0048)
        self.splat(np.concatenate(xs), np.concatenate(ys), np.concatenate(ws), np.concatenate(cs))

    # ---- the dollar sign ---------------------------------------------------------------------------------------------------------
    @staticmethod
    def dollar_mask() -> Image.Image:
        """A dollar sign from two arcs and a bar: stroke 105, bowl radius 200, on a 700 x 1200 sheet."""
        r, t = 200.0, 105.0
        canvas = Image.new("L", (700, 1200), 0)
        d = ImageDraw.Draw(canvas)
        cx, cy = 350.0, 600.0
        pts = []
        for deg in np.linspace(-40, -270, 120):                     # the top bowl, from its upper right end over the top and down to the middle
            a = math.radians(deg)
            pts.append((cx + r * math.cos(a), cy - r + r * math.sin(a)))
        for deg in np.linspace(-90, 140, 120):                      # the bottom bowl, from the middle round the right and under to its lower left end
            a = math.radians(deg)
            pts.append((cx + r * math.cos(a), cy + r + r * math.sin(a)))
        d.line(pts, fill=255, width=int(t), joint="curve")
        for p in (pts[0], pts[-1]):
            d.ellipse((p[0] - t / 2, p[1] - t / 2, p[0] + t / 2, p[1] + t / 2), fill=255)
        bar = t * 0.5
        d.rounded_rectangle((cx - bar / 2, cy - (2 * r + 0.95 * t), cx + bar / 2, cy + (2 * r + 0.95 * t)), radius=bar / 2, fill=255)
        return canvas

    def sparks(self, height_px: float = 600.0) -> None:
        rng = self.rng
        mask = self.dollar_mask()
        box = mask.getbbox()
        mask = mask.crop(box)
        scale = height_px * self.s / mask.height
        edge = np.array(mask.filter(ImageFilter.MaxFilter(3))) - np.array(mask.filter(ImageFilter.MinFilter(25)))
        fill = np.array(mask) > 128
        top, left = self.cy + 6 * self.s - mask.height * scale, self.cx - mask.width * scale / 2

        def draw(sel, n, bright, spread):
            ys_, xs_ = np.nonzero(sel)
            pick = rng.integers(0, ys_.size, n)
            x = left + (xs_[pick] + rng.random(n)) * scale + rng.normal(0, spread * self.s, n)
            y = top + (ys_[pick] + rng.random(n)) * scale + rng.normal(0, spread * self.s, n)
            hf = np.clip((y - top) / (mask.height * scale), 0, 1)                                  # lit from below: the low sparks are brighter and warmer
            w = (np.exp(rng.normal(-0.2, 0.7, n)) * bright * (0.28 + 0.9 * hf ** 1.6)).astype(np.float32)
            cols = np.array([c for c, _ in SPARKS], np.float32)
            pk = rng.choice(len(SPARKS), n, p=np.array([p for _, p in SPARKS]) / sum(p for _, p in SPARKS))
            col = cols[pk]
            warm = np.clip(hf - 0.55, 0, 1)[:, None] * 1.6
            col = col * (1 - warm * .5) + np.array([255, 136, 64], np.float32) * warm * .5
            self.splat(x.astype(np.float32), y.astype(np.float32), w, col, self.sign_acc)

        draw(fill, int(52000 * self.s * self.s * 4), 0.20, 4.0)                                       # the body of the sign
        draw(edge > 100, int(30000 * self.s * self.s * 4), 0.38, 3.0)                                 # a brighter, denser rim so the shape reads
        draw(fill, int(2200 * self.s * self.s * 4), 2.4, 1.5)                                         # a few bright sparks
        n = int(16000 * self.s * self.s * 4)                                                          # dust drifting off it, thinner with distance, like the tree's crown
        x = self.cx + rng.normal(0, 170 * self.s, n)
        y = self.cy - 300 * self.s + rng.normal(0, 150 * self.s, n)
        keep = (y < self.cy - 30 * self.s)
        x, y = x[keep], y[keep]
        w = (np.exp(rng.normal(-1.5, 0.8, x.size)) * 0.4).astype(np.float32)
        cols = np.array([c for c, _ in SPARKS], np.float32)
        col = cols[rng.choice(len(SPARKS), x.size, p=np.array([p for _, p in SPARKS]) / sum(p for _, p in SPARKS))]
        self.splat(x.astype(np.float32), y.astype(np.float32), w, col, self.sign_acc)

    # ---- the figure ----------------------------------------------------------------------------------------------------------------
    def figure(self, rgb: np.ndarray) -> np.ndarray:
        s = self.s
        fx, fy = 0.285 * self.w, 0.83 * self.h
        shadow = Image.new("L", (self.w, self.h), 0)
        d = ImageDraw.Draw(shadow)
        end = (0.0, fy + 0.26 * fx)
        d.polygon([(fx - 3 * s, fy - 1 * s), (fx + 3 * s, fy + 2 * s), (end[0] + 2, end[1] + 3 * s), (end[0] + 2, end[1] - 1.5 * s)], fill=200)
        shadow = shadow.filter(ImageFilter.GaussianBlur(max(1.6 * s, 0.8)))
        rgb = rgb * (1 - np.asarray(shadow, np.float32)[..., None] / 255.0)
        body = Image.new("L", (self.w, self.h), 0)
        d = ImageDraw.Draw(body)
        hgt = 50 * s
        d.ellipse((fx - 4.5 * s, fy - hgt, fx + 4.5 * s, fy - hgt + 9 * s), fill=255)                  # head
        d.rounded_rectangle((fx - 7 * s, fy - hgt + 10 * s, fx + 7 * s, fy - 15 * s), radius=4 * s, fill=255)  # body
        d.rectangle((fx - 6 * s, fy - 16 * s, fx - 1 * s, fy), fill=255)                               # legs
        d.rectangle((fx + 1 * s, fy - 16 * s, fx + 6 * s, fy), fill=255)
        mask = np.asarray(body.filter(ImageFilter.GaussianBlur(0.6 * s)), np.float32)[..., None] / 255.0
        return rgb * (1 - mask) + np.array([6, 6, 8], np.float32) * mask

    # ---- the plate becomes a picture ------------------------------------------------------------------------------------------------
    def expose(self, plate: np.ndarray) -> np.ndarray:
        """One plate to light: the colours averaged, a brightness from how many trails crossed each pixel, and a soft glow round anything bright."""
        r, g, b, w = plate
        w_safe = np.maximum(w, 1e-6)
        colour = np.stack([r / w_safe, g / w_safe, b / w_safe], axis=-1)
        light = 1.0 - np.exp(-1.5 * w)                                                              # how many trails crossed this pixel, as a brightness
        rgb = colour * light[..., None]
        img = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8))
        glow = np.asarray(img.filter(ImageFilter.GaussianBlur(5 * self.s)), np.float32) * 0.16 + np.asarray(img.filter(ImageFilter.GaussianBlur(26 * self.s)), np.float32) * 0.2
        return np.clip(rgb + glow, 0, 255)

    def develop(self) -> Image.Image:
        rgb = self.expose(self.acc)
        rgb = 255.0 * np.clip((rgb / 255.0) ** CURVE * LIFT, 0, 1)                                  # contrast: darker gaps between the rings, hotter lights
        grey = rgb.mean(axis=-1, keepdims=True)
        rgb = np.clip(grey + (rgb - grey) * SATURATION, 0, 255)                                      # and the reds and blues a little deeper
        sign = self.expose(self.sign_acc)                                                           # the dollar sign keeps its own exposure: no curve, so it stays as it was drawn
        rgb = 255.0 * (1.0 - (1.0 - rgb / 255.0) * (1.0 - sign / 255.0))                            # laid over the rings like two exposures on one plate
        yy = np.linspace(0, 1, self.h, dtype=np.float32)[:, None, None]
        xx = np.linspace(-1, 1, self.w, dtype=np.float32)[None, :, None]
        rgb = rgb * np.clip(1.0 - np.clip(yy - 0.9, 0, 1) * 5.0, 0.5, 1.0) * (1.0 - 0.12 * xx ** 4)  # a touch darker at the bottom and the far corners
        rgb = self.figure(rgb)
        noise = self.rng.uniform(-0.5, 0.5, rgb.shape).astype(np.float32) * np.clip(rgb.max(axis=-1, keepdims=True) / 24.0, 0, 1)
        out = BASE + np.clip(rgb + noise, 0, 255) * (255 - BASE) / 255.0
        return Image.fromarray(np.clip(np.rint(out), 0, 255).astype(np.uint8))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--scale", type=float, default=1.0)
    ap.add_argument("--out", type=Path, default=OUT)
    ap.add_argument("--quality", type=int, default=80)
    args = ap.parse_args()
    pic = Picture(args.scale)
    pic.trails(int(4200 * args.scale))
    pic.floor()
    pic.sparks()
    img = pic.develop()
    args.out.parent.mkdir(parents=True, exist_ok=True)
    if args.out.suffix.lower() == ".webp":
        img.save(args.out, "WEBP", quality=args.quality, method=6)
    else:
        img.save(args.out)
    print(f"{args.out}  {img.width}x{img.height}  {args.out.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
