"""Builds the profile banner SVG (text converted to paths, dotted globe from cramm.dev land data)."""
import base64, math, re, sys
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

SRC, FONT, SPEAKING, OUT = sys.argv[1:5]

W, H = 1200, 340
ACCENT, BG, TEXT, DIM = "#4A9EE5", "#0A0E14", "#E8ECF2", "#8899AA"

_fonts = {}
def font(wght):
    if wght not in _fonts:
        f = TTFont(FONT)
        _fonts[wght] = instantiateVariableFont(f, {"wght": wght})
    return _fonts[wght]

def text_path(s, x, y, size, wght, fill, spacing=0.0, opacity=None):
    """Returns (svg, end_x). Glyph outlines as one path, baseline at y."""
    f = font(wght)
    gs, cmap, upm = f.getGlyphSet(), f.getBestCmap(), f["head"].unitsPerEm
    k = size / upm
    pen = SVGPathPen(gs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
    cx = x
    for ch in s:
        g = cmap.get(ord(ch))
        if g is None:
            raise SystemExit(f"glyph missing: {ch!r}")
        gs[g].draw(TransformPen(pen, (k, 0, 0, -k, cx, y)))
        cx += gs[g].width * k + spacing
    op = f' fill-opacity="{opacity}"' if opacity else ""
    return f'<path fill="{fill}"{op} d="{pen.getCommands()}"/>', cx - spacing

# ── globe: land bitmask from cramm.dev (rows from -58° in 1.5° steps, "<count>:<base64 bits>") ──
html = open(SPEAKING, encoding="utf-8").read()
land = re.search(r"GLOBE_LAND='([^']+)'", html).group(1)
B64 = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/"
points = []
for i, row in enumerate(land.split(",")):
    n, bits = row.split(":")
    n = int(n)
    lat = -58 + 1.5 * i
    flags = "".join(format(B64.index(c), "06b") for c in bits)
    for j in range(n):
        if flags[j] == "1":
            points.append((-180 + 360 * j / n, lat))

CITIES = {"sf": (37.77, -122.42), "orlando": (28.54, -81.38), "berlin": (52.52, 13.40),
          "munich": (48.14, 11.58), "frankfurt": (50.11, 8.68), "london": (51.51, -0.13),
          "helsinki": (60.17, 24.94), "tirana": (41.33, 19.82), "amsterdam": (52.37, 4.90),
          "paris": (48.86, 2.35)}

CX, CY, R = 965, 170, 132
LAT0, LNG0 = math.radians(38), math.radians(-42)

def project(lng, lat):
    l, p = math.radians(lng) - LNG0, math.radians(lat)
    cosc = math.sin(LAT0) * math.sin(p) + math.cos(LAT0) * math.cos(p) * math.cos(l)
    x = math.cos(p) * math.sin(l)
    y = math.cos(LAT0) * math.sin(p) - math.sin(LAT0) * math.cos(p) * math.cos(l)
    return CX + R * x, CY - R * y, cosc

dots = []
for lng, lat in points:
    x, y, c = project(lng, lat)
    if c > 0.04:
        dots.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{0.75 + 0.75 * c:.2f}" fill-opacity="{0.22 + 0.5 * c:.2f}"/>')

pins = []
for idx, (name, (lat, lng)) in enumerate(CITIES.items()):
    x, y, c = project(lng, lat)
    if c <= 0.04:
        continue
    d = f"{idx * 0.37:.2f}s"
    pins.append(
        f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3" fill="none" stroke="{ACCENT}" stroke-width="1.2">'
        f'<animate attributeName="r" values="3;11" dur="3.2s" begin="{d}" repeatCount="indefinite"/>'
        f'<animate attributeName="opacity" values="0.9;0" dur="3.2s" begin="{d}" repeatCount="indefinite"/></circle>'
        f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3" fill="{ACCENT}" stroke="{BG}" stroke-width="1"/>')

# ── text ──
X = 64
parts = [f'<rect x="{X}" y="103" width="24" height="2" fill="{ACCENT}"/>']
p, _ = text_path("ENTERPRISE ARCHITECT  ·  INDIE BUILDER", X + 36, 109, 14.5, 600, ACCENT, spacing=2.0); parts.append(p)
p, _ = text_path("Christopher Ramm", X - 3, 178, 62, 700, TEXT, spacing=-1.0); parts.append(p)
p, _ = text_path("DCX CTO Germany at Capgemini", X, 222, 21, 400, DIM); parts.append(p)
p, _ = text_path("Salesforce CTA  ·  Salesforce MVP", X, 252, 21, 400, DIM); parts.append(p)

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-labelledby="t d">
<title id="t">Christopher Ramm</title>
<desc id="d">Enterprise architect and indie builder. DCX CTO Germany at Capgemini, Salesforce CTA, Salesforce MVP. Dotted globe marking the cities where Christopher has spoken.</desc>
<defs>
<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{BG}"/><stop offset=".5" stop-color="#0D1520"/><stop offset="1" stop-color="#101828"/></linearGradient>
<radialGradient id="glow" cx="{CX}" cy="{CY}" r="330" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="{ACCENT}" stop-opacity=".20"/><stop offset=".45" stop-color="{ACCENT}" stop-opacity=".07"/><stop offset="1" stop-color="{ACCENT}" stop-opacity="0"/></radialGradient>
<radialGradient id="sphere" cx=".38" cy=".32" r=".75"><stop offset="0" stop-color="#16263A"/><stop offset="1" stop-color="#0B1119"/></radialGradient>
<clipPath id="card"><rect width="{W}" height="{H}" rx="22"/></clipPath>
</defs>
<g clip-path="url(#card)">
<rect width="{W}" height="{H}" fill="url(#bg)"/>
<rect width="{W}" height="{H}" fill="url(#glow)"/>
<circle cx="{CX}" cy="{CY}" r="{R}" fill="url(#sphere)" stroke="{ACCENT}" stroke-opacity=".22"/>
<g fill="{DIM}">{"".join(dots)}</g>
{"".join(pins)}
{"".join(parts)}
</g>
<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="21.5" fill="none" stroke="{DIM}" stroke-opacity=".22"/>
</svg>
'''
open(OUT, "w", encoding="utf-8").write(svg)
print(f"{OUT}: {len(svg) / 1024:.1f} KB, {len(dots)} land dots, {len(pins)} cities")
