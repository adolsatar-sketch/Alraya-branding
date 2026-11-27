"""ALRAYA v9 — «التساند», the direction the client chose, refined.

The idea is unchanged: three equal masses, each bearing on the next around
an open centre. What is refined here is the drawing.

Construction (pointy-top hexagon, height H = 1000):
  · three axes through the centre, 120° apart, each parallel to a long
    diagonal of the hexagon;
  · every axis is pushed out by RHO, so the three of them enclose the open
    centre: an equilateral triangle whose side is 0.30 H;
  · the joint between two masses runs along an axis and is 0.03 H wide —
    one tenth of the side of the open centre;
  · the three masses are one shape turned by 120°, so they are equal by
    construction, not by eye.
The reference shown to the client had a joint of 0.026 H and a centre of
0.291 H; both are slightly opened here so the mark holds on a stamp, an
avatar and a helmet. A second drawing with a wider joint is kept for very
small sizes (SMALL).

Type: Markazi Text 700 for «الراية» (optically strengthened for the
wordmark), Marcellus for ALRAYA — both SIL Open Font License.

Layers: (path, role) — 'p' primary, 'a' accent.
"""
import math
from vec import (P, rect, circle, poly, union, diff, inter, stroke, move, scale, rotate, bounds, text, caps, to_origin, size)
from identity import L, lsize, lorigin, lheight, lwidth, lmove, right_align, centre, beside, arc_map
from identity8 import half_plane

H = 1000.0
R = H / 2
SIDE = 0.30 * H                       # side of the open centre
RHO = SIDE / (2 * math.sqrt(3))       # 86.6: distance of each axis from the centre
G = 0.03 * H                          # the joint
SMALL = dict(rho=98.0, g=42.0)        # drawing for very small sizes (≤ 24 px, small stamps)
REF = dict(rho=84.0, g=26.0)          # the reference approved by the client (identity8.parts05)
TH0 = -90

AR_FONT = "markazi-text-arabic-700-normal.woff2"
EN_FONT = "marcellus-latin-400-normal.woff2"
DESC_AR_FONT = "ibm-plex-sans-arabic-arabic-500-normal.woff2"
DESC_EN_FONT = "ibm-plex-sans-latin-500-normal.woff2"
RING_AR_FONT = "ibm-plex-sans-arabic-arabic-600-normal.woff2"
DESC_AR = "مقاولات عامة واستشارات هندسية"
DESC_EN = "GENERAL CONTRACTING & ENGINEERING CONSULTANCY"

PAL = {   # primary, deep (layering), accent, accent on dark, ground, stone (mid neutral), ink
    "a": dict(name="غابة ونحاس", en="Forest & Copper", p="#17362D", deep="#0E241E", a="#A5673F", ad="#C99168", bg="#F2EEE5", stone="#D9D1C1", ink="#1D2320",
              names=("أخضر غابة", "نحاسي معتّق", "عاجي", "حجري", "فحمي")),
    "b": dict(name="أخضر وذهبي مطفأ", en="Green & Matte Gold", p="#1D3A2F", deep="#12261F", a="#9C8348", ad="#C7B07A", bg="#F3F0E8", stone="#D8D2C2", ink="#23272A",
              names=("أخضر داكن", "ذهبي مطفأ", "عاجي", "حجري", "فحمي")),
    "c": dict(name="بترولي ورملي", en="Petrol & Sandstone", p="#12404A", deep="#0A2A32", a="#A08862", ad="#D0BB97", bg="#F1EEE8", stone="#D6D0C3", ink="#1B2428",
              names=("بترولي عميق", "رملي حجري", "عاجي", "حجري", "داكن محايد")),
}
RATIO = (("bg", 55), ("p", 28), ("a", 9), ("stone", 5), ("ink", 3))      # share of each colour in a layout


def hexagon(r=R, cx=0.0, cy=0.0):
    return poly(*[(cx + r * math.cos(math.radians(90 + 60 * k)), cy + r * math.sin(math.radians(90 + 60 * k))) for k in range(6)])


def axes(rho=RHO):
    """The three axes: (unit direction, outward normal) of each."""
    out = []
    for i in range(3):
        th = math.radians(TH0 + 120 * i)
        ux, uy = math.cos(th), math.sin(th)
        out.append(((ux, uy), (uy, -ux)))
    return out


def blocks(rho=RHO, g=G, r=R, c=500.0):
    """The three masses, in the order they are assembled."""
    hx = hexagon(r)
    ax = axes()
    out = []
    for i in range(3):
        (ux, uy), (nx, ny) = ax[i]
        (_, _), (px, py) = ax[i - 1]
        piece = inter(inter(hx, half_plane(-nx, -ny, -rho)), half_plane(px, py, rho - g))
        out.append(move(piece, c, c))
    return out


def mark(rho=RHO, g=G):
    return union(*blocks(rho, g))


def parts():
    """[(path, slide vector)] — each mass arrives along the face it will bear on."""
    ax = axes()
    out = []
    for i, b in enumerate(blocks()):
        (ux, uy), (nx, ny) = ax[i]
        out.append((b, (-ux * 210 + nx * 60, -uy * 210 + ny * 60)))
    return out


def symbol(small=False):
    m = mark(**SMALL) if small else mark()
    return lorigin(L((m, "p")))


# ------------------------------------------------------------------ the name
def bold(p, w, join="round"):
    return union(p, stroke(p, w, join=join)) if w else p


def word_ar(h=300, weight=10):
    """«الراية» in Markazi Text 700, strengthened by `weight` (em/1000) so it
    stands next to a solid mark. Letterforms and joins are the typeface's."""
    p = to_origin(text("الراية", AR_FONT, 1000)[0])
    return lheight(L((bold(p, weight), "p")), h)


def word_en(width=None, cap_h=74, track=0.5, weight=5, role="a"):
    """ALRAYA in Marcellus capitals; with `width` it is tracked to that width."""
    def at(t):
        return caps("ALRAYA", EN_FONT, cap_h, t)
    if width:
        lo, hi = -0.05, 3.0
        for _ in range(30):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if size(at(mid))[0] < width else (lo, mid)
        track = (lo + hi) / 2
    p = at(track)
    return L((bold(p, weight * cap_h / 74, "miter"), role))


def desc(h):
    ar = to_origin(text(DESC_AR, DESC_AR_FONT, 1000)[0])
    ar = scale(ar, h / size(ar)[1])
    e = caps(DESC_EN, DESC_EN_FONT, h * 0.36, 0.14)
    return to_origin(ar), e


def seal(Rr=500, small=False):
    """The stamp: the mark inside a lettered ring."""
    lw = Rr * 0.026
    outer = diff(circle(0, 0, Rr), circle(0, 0, Rr - lw))
    rin = Rr * 0.66
    inner = diff(circle(0, 0, rin), circle(0, 0, rin - lw * 0.55))
    mid = (Rr - lw + rin) / 2
    ar = text("الراية للمقاولات العامة والاستشارات الهندسية", RING_AR_FONT, 1000)[0]
    x0, y0, x1, y1 = bounds(ar)
    ar = scale(ar, 0.104 * Rr / (y1 - y0))
    x0, y0, x1, y1 = bounds(ar)
    ar = move(ar, -(x0 + x1) / 2, -(y0 + y1) / 2)
    e = bold(caps("ALRAYA", EN_FONT, 0.082 * Rr, 0.6), 4, "miter")
    x0, y0, x1, y1 = bounds(e)
    e = move(e, -(x0 + x1) / 2, -(y0 + y1) / 2)
    t = Rr * 0.05           # separators: the open centre, as a small triangle
    tri = poly((0, -t), (t * 0.866, t * 0.5), (-t * 0.866, t * 0.5))
    sep = union(move(rotate(tri, -90), -mid, 0), move(rotate(tri, 90), mid, 0))
    ring = union(outer, inner, arc_map(ar, mid, True), arc_map(e, mid, False))
    m = mark(**SMALL) if small else mark()
    k = (rin * 1.36) / H
    m = move(scale(m, k), -500 * k, -500 * k)
    return lorigin([(union(ring, m), "p"), (sep, "a")])


def lockups():
    out = {}
    sym = symbol()
    out["symbol"] = sym
    out["small"] = symbol(True)
    wd = word_ar(300)
    ww, wh = lsize(wd)
    out["word"] = wd
    en = word_en(ww * 0.985, 74)
    out["wordmark"] = centre([wd, en], 58)
    s = lheight(sym, 640)
    out["stacked"] = centre([s, wd, en], 64)
    out["ar"] = centre([s, wd], 64)
    out["en"] = centre([s, lwidth(word_en(None, 120, 0.2, role="p"), ww * 1.2)], 84)
    blk = right_align([wd, en], 56)
    bh = lsize(blk)[1]
    out["horizontal"] = beside(blk, lheight(sym, bh * 1.2), bh * 0.24)
    hw, hh = lsize(out["horizontal"])
    dar, den = desc(hh * 0.098)
    dl = right_align([[(dar, "p")], [(den, "p")]], hh * 0.06)
    out["descriptor"] = right_align([out["horizontal"], [(rect(0, 0, hw, max(2, hh * 0.006)), "a")], dl], hh * 0.13)
    out["seal"] = seal()
    out["seal_small"] = seal(small=True)
    return out


# ------------------------------------------------------------------ patterns
def tess_tile(g=G):
    """One repeat of the mark tiled as a honeycomb: (width, height, [(dx, dy)])."""
    w = math.sqrt(3) * R + g
    h = math.sqrt(3) * w
    pos = [(0, 0), (w, 0), (w / 2, h / 2), (0, h), (w, h)]
    return w, h, pos
