"""Build the Fuerte logo as clean SVG from traced.json (trace.py), in the colours of the client's original artwork.

fuerte-mark.svg       the ft mark alone, 512x512 (also the favicon: app/icon.svg)
fuerte-logo.svg       full lockup for light backgrounds (Arabic name, mark, wordmark)
fuerte-logo-dark.svg  full lockup for dark backgrounds
Plain paths and gradients (no filters), so it renders the same in browsers, design tools and print. The colours are
sampled from source-logo.jpg: a red ring, bright at the top left and dark maroon at the top right with a lighter streak,
around an orange-red coin face, with flat white letters.
"""
import json
from pathlib import Path

HERE = Path(__file__).parent
T = json.loads((HERE / "traced.json").read_text())
C = T["circle"]
S = 240 / C["r"]  # image px -> mark units (outer radius 240 in a 512 box)
IMG2MARK = f"translate(256 256) scale({S:.6f}) translate({-C['cx']:.3f} {-C['cy']:.3f})"
I = T["inner"]
ICX, ICY, IR = 256 + (I["cx"] - C["cx"]) * S, 256 + (I["cy"] - C["cy"]) * S, I["r"] * S
WHITE = "#fffdfb"


def stops(*s):
    out = []
    for o, c, *a in s:
        op = f' stop-opacity="{a[0]}"' if a else ""
        out.append(f'<stop offset="{o}" stop-color="{c}"{op}/>')
    return "".join(out)


def mark_body(p=""):
    L = T["letters"]
    defs = [
        # ring: bright red top left, dark maroon top right with a lighter streak, darker again toward the bottom
        f'<linearGradient id="{p}ring" gradientUnits="userSpaceOnUse" x1="60" y1="90" x2="470" y2="300">'
        + stops((0, "#c8070b"), (0.35, "#b40105"), (0.62, "#6a0610"), (0.78, "#3c0814"), (0.86, "#b8321a"), (0.9, "#7a0a0c"), (1, "#4a0610"))
        + "</linearGradient>",
        f'<radialGradient id="{p}ringShade" gradientUnits="userSpaceOnUse" cx="256" cy="256" r="240">'
        + stops((0.75, "#2a0008", 0), (1, "#2a0008", 0.35))
        + "</radialGradient>",
        # coin face: orange-red, brightest just above the middle
        f'<linearGradient id="{p}face" gradientUnits="userSpaceOnUse" x1="0" y1="{ICY - IR:.1f}" x2="0" y2="{ICY + IR:.1f}">'
        + stops((0, "#8f1a10"), (0.14, "#b42008"), (0.38, "#d73704"), (0.55, "#d22a02"), (0.78, "#b81306"), (1, "#990308"))
        + "</linearGradient>",
        f'<clipPath id="{p}outer"><circle cx="256" cy="256" r="240"/></clipPath>',
    ]
    body = [
        f'<circle cx="256" cy="256" r="240" fill="url(#{p}ring)"/>',
        f'<circle cx="256" cy="256" r="240" fill="url(#{p}ringShade)"/>',
        f'<circle cx="{ICX:.2f}" cy="{ICY:.2f}" r="{IR:.2f}" fill="url(#{p}face)"/>',
        # the face's edge: a fine darker line, as in the original
        f'<circle cx="{ICX:.2f}" cy="{ICY:.2f}" r="{IR - 0.8:.2f}" fill="none" stroke="#5a0610" stroke-opacity="0.45" stroke-width="1.6"/>',
        f'<g clip-path="url(#{p}outer)"><path transform="{IMG2MARK} {L["transform"]}" d="{L["d"]}" fill="{WHITE}"/></g>',
    ]
    return defs, body


def svg(view, defs, body, title):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{view}" role="img" aria-label="{title}">'
        f"<title>{title}</title><defs>{''.join(defs)}</defs>{''.join(body)}</svg>\n"
    )


NAME = "Fuerte Technologies and Contracting Services"
defs, body = mark_body()
(HERE / "fuerte-mark.svg").write_text(svg("0 0 512 512", defs, body, NAME), encoding="utf-8")

# Lockup, in the original image's coordinates: Arabic name, mark, two-line wordmark.
MARK2IMG = f"translate({C['cx']:.3f} {C['cy']:.3f}) scale({1 / S:.6f}) translate(-256 -256)"
for name, colors in {
    "fuerte-logo.svg": {"arabic": "#141416", "word1": T["word1"]["color"], "word2": "#141416"},
    "fuerte-logo-dark.svg": {"arabic": "#f4f4f5", "word1": "#ff8a70", "word2": "#f4f4f5"},
}.items():
    d, b = mark_body("L")
    parts = [f'<g transform="{MARK2IMG}">'] + b + ["</g>"]
    for k in ("arabic", "word1", "word2"):
        parts.append(f'<path transform="{T[k]["transform"]}" d="{T[k]["d"]}" fill="{colors[k]}"/>')
    (HERE / name).write_text(svg("280 62 730 528", d, parts, NAME), encoding="utf-8")

for f in ("fuerte-mark.svg", "fuerte-logo.svg", "fuerte-logo-dark.svg"):
    print(f, round((HERE / f).stat().st_size / 1024, 1), "KB")
