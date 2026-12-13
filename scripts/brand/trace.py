"""Trace the Fuerte logo's shapes from the client's 1280x720 JPG (source-logo.jpg) into SVG paths (image pixel
coordinates). Needs Pillow, NumPy and potrace. Then run build.py, which writes the SVGs; copy them to public/brand/
(and fuerte-mark.svg to app/icon.svg). Replace both steps with the client's vector file once it arrives.

Outputs traced.json: {name: {"d": path, "transform": potrace group transform}} plus the fitted circle geometry.
"""
import json
import re
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).parent
SCALE = 8  # trace at 8x so curves come out smooth
src = Image.open(HERE / "source-logo.jpg").convert("RGB")
im = np.asarray(src).astype(float)
R, G, B = im[..., 0], im[..., 1], im[..., 2]

# --- outer circle: least-squares fit to the edge of the red area
red = np.abs(im - np.array([249, 245, 244])).sum(axis=2) > 60  # anything not page background (the ring's dark maroon too)
red[:, :420] = False
red[:, 860:] = False
red[540:, :] = False
red[:140, :] = False
edge = red & ~(np.roll(red, 1, 0) & np.roll(red, -1, 0) & np.roll(red, 1, 1) & np.roll(red, -1, 1))
ys, xs = np.nonzero(edge)
# keep only the outer boundary: farthest edge points per angle bin from the rough centre
cx0, cy0 = 636.5, 331.0
ang = np.arctan2(ys - cy0, xs - cx0)
dist = np.hypot(xs - cx0, ys - cy0)
bins = np.round(ang / (np.pi / 180)).astype(int)
pts = []
for b in np.unique(bins):
    m = bins == b
    i = np.argmax(dist[m])
    pts.append((xs[m][i], ys[m][i]))
pts = np.array(pts, float)
# drop the bins where the t's hook breaks the outline (bottom right)
a = np.degrees(np.arctan2(pts[:, 1] - cy0, pts[:, 0] - cx0))
pts = pts[~((a > 15) & (a < 165))]  # top and sides only: the t's hook and the wordmark sit below
A = np.c_[2 * pts[:, 0], 2 * pts[:, 1], np.ones(len(pts))]
bvec = (pts ** 2).sum(1)
cx, cy, c = np.linalg.lstsq(A, bvec, rcond=None)[0]
r = float(np.sqrt(c + cx * cx + cy * cy))
print(f"outer circle: centre ({cx:.1f}, {cy:.1f}) r {r:.1f}")


def trace(name, alpha, box, turdsize=2, alphamax=1.0, opttol=0.2):
    """alpha: float array (1 = ink) over the crop `box` (x0, y0, x1, y1)."""
    x0, y0, x1, y1 = box
    a = Image.fromarray((np.clip(alpha, 0, 1) * 255).astype(np.uint8))
    big = a.resize((a.width * SCALE, a.height * SCALE), Image.BICUBIC)
    bw = (np.asarray(big) >= 128)
    # potrace treats black as ink
    Image.fromarray(np.where(bw, 0, 255).astype(np.uint8)).convert("1").save(HERE / f"{name}.pbm")
    subprocess.run(
        ["potrace", str(HERE / f"{name}.pbm"), "-s", "-o", str(HERE / f"{name}.svg"), "-t", str(turdsize),
         "-a", str(alphamax), "-O", str(opttol), "-u", "10"],
        check=True,
    )
    svg = (HERE / f"{name}.svg").read_text()
    tr = re.search(r'<g transform="([^"]+)"', svg).group(1)
    ds = re.findall(r'<path d="([^"]+)"', svg)
    # potrace's transform maps its units to the big bitmap's pixels; then 1/SCALE and the crop offset map to image px.
    transform = f"translate({x0} {y0}) scale({1 / SCALE}) {tr}"
    return {"d": " ".join(d.replace("\n", " ") for d in ds), "transform": transform}


out = {"circle": {"cx": float(cx), "cy": float(cy), "r": r}}

# --- the white ft letters, inside the circle only (outside it they are the same white as the page)
bx = (int(cx - r) - 4, int(cy - r) - 4, int(cx + r) + 5, int(cy + r) + 5)
crop = im[bx[1]:bx[3], bx[0]:bx[2]]
white = np.minimum(crop[..., 1], crop[..., 2])
alpha = (white - 140) / (232 - 140)
yy, xx = np.mgrid[bx[1]:bx[3], bx[0]:bx[2]]
inside = np.hypot(xx - cx, yy - cy) <= r - 0.5
out["letters"] = trace("letters", np.where(inside, alpha, 0), bx, turdsize=600, opttol=0.5)  # drops specks off the rim

# --- the inner disc (the coin face): its edge is the shading step inside the ring; fit it from the radial profile
# (estimated by eye from the 2x crop, then refined: brightest-to-darkest step along rays from the lower left)
out["inner"] = {"cx": float(cx - 3.5), "cy": float(cy + 27.5), "r": float(r - 28.5)}

# --- wordmark: line 1 dark maroon, line 2 near-black
lum = 0.299 * R + 0.587 * G + 0.114 * B
for name, box in {"word1": (440, 512, 840, 547), "word2": (430, 547, 850, 580)}.items():
    x0, y0, x1, y1 = box
    c = lum[y0:y1, x0:x1]
    out[name] = trace(name, (215 - c) / (215 - 90), box)
    sel = im[y0:y1, x0:x1][c < 90]
    out[name]["color"] = "#%02x%02x%02x" % tuple(int(v) for v in np.median(sel, axis=0))

# --- Arabic trade name
box = (285, 70, 1005, 132)
c = lum[box[1]:box[3], box[0]:box[2]]
out["arabic"] = trace("arabic", (215 - c) / (215 - 70), box)

(HERE / "traced.json").write_text(json.dumps(out, indent=1))
print({k: (len(v["d"]) if isinstance(v, dict) and "d" in v else v) for k, v in out.items()})
