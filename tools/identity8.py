"""ALRAYA v8 — five new, independent directions.

The marks are not built from the company's name. Each is one structural idea
reduced to a bold flat figure that reads at 16 px and on a building sign.

  01 الرباط    two blocks locked by a double-dovetail key
  02 الاتزان   a mass opened by a corbelled void, closed by one cap stone
  03 المدوّرة  two ring walls, four gates and a centre (a planned round city)
  04 الحصيرة   two directions of bars woven into one mat
  05 التساند   three beams, each resting on the next, around an open centre

Canvas: 1000 units. Layers: (path, role) — 'p' primary, 'a' accent.
parts(n) returns [(path, role, anim)] in the order the mark is assembled;
anim = (kind, start, end, *args) is read by the site (site8.js).
"""
import math
from vec import (P, rect, rrect, circle, poly, union, diff, inter, stroke, move, scale, rotate,
                 bounds, text, caps, to_origin, size)
from identity import L, lsize, lorigin, lheight, lwidth, lmove, right_align, centre, beside, arc_map, EN, EN_SB
from identity5 import word as ar_word, en as en_name, en_width, F as FONTS, DESC_AR, DESC_EN

NAMES = {"01": "الرباط", "02": "الاتزان", "03": "المدوّرة", "04": "الحصيرة", "05": "التساند"}
SLUGS = {"01": "01-the-tie", "02": "02-balance", "03": "03-round-city", "04": "04-the-mat", "05": "05-mutual-support"}
G = 26          # the joint: one gap width used in every mark


def half_plane(nx, ny, c, big=4000):
    """{p : p·n <= c} as a large polygon (n is a unit vector)."""
    ux, uy = -ny, nx
    ox, oy = nx * c, ny * c
    return poly((ox + ux * big, oy + uy * big), (ox - ux * big, oy - uy * big),
                (ox - ux * big - nx * big, oy - uy * big - ny * big), (ox + ux * big - nx * big, oy + uy * big - ny * big))


# ================================================================== 01 الرباط
def parts01(key_w=590, key_h=250, waist=112, H=740):
    """Two blocks and the double-dovetail key that locks them: the small
    piece set across the joint that keeps two stones from parting."""
    cx, cy = 500, H / 2
    key = poly((cx - key_w / 2, cy - key_h / 2), (cx, cy - waist / 2), (cx + key_w / 2, cy - key_h / 2),
               (cx + key_w / 2, cy + key_h / 2), (cx, cy + waist / 2), (cx - key_w / 2, cy + key_h / 2))
    seat = union(key, stroke(key, 2 * G, join="miter"))
    left = diff(rect(0, 0, 500 - G / 2, H), seat)
    right = diff(rect(500 + G / 2, 0, 500 - G / 2, H), seat)
    return [(left, "p", ("slide", 0.0, 0.5, -150, 0)), (right, "p", ("slide", 0.0, 0.5, 150, 0)),
            (key, "a", ("set", 0.55, 1.0, 1.35))]


# ================================================================== 02 الاتزان
def parts02(run=70, rise=172, steps=4, cap=148):
    """A solid mass opened from below: each course steps out over the one
    under it until the two sides meet under a single cap stone."""
    S = 1000
    void, w, y = [], 2 * run * steps, S
    for i in range(steps):
        void.append(rect(500 - w / 2, y - rise, w, rise + (1 if i else 0)))
        y -= rise
        w -= 2 * run
    void = union(*void)
    body = diff(rect(0, cap + G, S, S - cap - G), void)
    left = inter(body, rect(0, 0, 500, S))
    right = inter(body, rect(500, 0, 500, S))
    capstone = rect(0, 0, S, cap)
    return [(left, "p", ("wipe", 0.0, 0.62, "up")), (right, "p", ("wipe", 0.08, 0.7, "up")),
            (capstone, "a", ("slide", 0.66, 1.0, 0, -110))]


# ================================================================== 03 المدوّرة
def parts03(r1=500, w1=124, gap=44, w2=72, core=222, gate=70):
    """Two ring walls, four gates and a centre: a city drawn complete on the
    ground before the first brick was laid."""
    c = 500
    ring1 = diff(circle(c, c, r1), circle(c, c, r1 - w1))
    r2 = r1 - w1 - gap
    ring2 = diff(circle(c, c, r2), circle(c, c, r2 - w2))
    gates = union(rotate(rect(c - gate / 2, -100, gate, 1200), 45, c, c), rotate(rect(c - gate / 2, -100, gate, 1200), -45, c, c))
    ring1, ring2 = diff(ring1, gates), diff(ring2, gates)
    centre_sq = rect(c - core / 2, c - core / 2, core, core)
    return [(ring1, "p", ("draw", 0.0, 0.5, ("circle", c, c, r1 - w1 / 2, w1 + 8))),
            (ring2, "p", ("draw", 0.22, 0.68, ("circle", c, c, r2 - w2 / 2, w2 + 8))),
            (centre_sq, "a", ("set", 0.66, 1.0, 1.5))]


# ================================================================== 04 الحصيرة
def parts04(n=3, w=150, pitch=242, turn=45):
    """Bars in two directions woven into one mat — the word engineers use for
    the foundation that carries a whole building as a single piece. At every
    crossing one bar passes over; the next one passes under."""
    c = 500
    half = (n - 1) * pitch / 2
    reach = pitch - w / 2 - G            # half length: up to the neighbouring bar
    out = []
    for i in range(n):
        for j in range(n):
            x, y = c - half + j * pitch, c - half + i * pitch
            order = 0.07 * (i + j)
            if (i + j) % 2 == 0:
                bar = rect(x - reach, y - w / 2, 2 * reach, w)
                out.append((rotate(bar, turn, c, c), "p", ("slide", order, order + 0.42, -150, 0, turn)))
            else:
                bar = rect(x - w / 2, y - reach, w, 2 * reach)
                out.append((rotate(bar, turn, c, c), "a", ("slide", 0.3 + order, 0.72 + order, 0, -150, turn)))
    return out


# ================================================================== 05 التساند
def parts05(rho=84, R=500, th0=-90):
    """Three masses, each bearing on the next around an open centre: none of
    them stands alone, and together they close the form."""
    c = 500
    hexagon = poly(*[(R * math.cos(math.radians(90 + 60 * k)), R * math.sin(math.radians(90 + 60 * k))) for k in range(6)])
    out = []
    for i in range(3):
        th = math.radians(th0 + 120 * i)
        ux, uy = math.cos(th), math.sin(th)
        nx, ny = uy, -ux                                    # outward normal of the side this mass sits on
        tp = math.radians(th0 + 120 * (i - 1))
        px, py = math.sin(tp), -math.cos(tp)                # it stops against the face of the previous mass
        piece = inter(inter(hexagon, half_plane(-nx, -ny, -rho)), half_plane(px, py, rho - G))
        out.append((move(piece, c, c), "p", ("slide", 0.0 + 0.2 * i, 0.5 + 0.2 * i, nx * 170, ny * 170)))
    return out


PARTS = {"01": parts01, "02": parts02, "03": parts03, "04": parts04, "05": parts05}


def parts(n):
    return PARTS[n]()


def raw(n):
    out = []
    ps = parts(n)
    for role in ("p", "a"):
        g = [p for p, r, _ in ps if r == role]
        if g:
            out.append((union(*g), role))
    return L(*out)


def symbol(n):
    return lorigin(raw(n))


# ================================================================== the name
AR_FONT = "alex"            # Alexandria 800: one wordmark for all five, so the marks are compared, not the type
PAL = {                      # three palettes tested on the marks (primary, accent, ground, accent on dark)
    "a": dict(name="أخضر غابة ونحاسي", p="#1E3B32", a="#A5673F", bg="#F2EEE5", ad="#C48D62"),
    "b": dict(name="فحمي وشامبين", p="#2B2927", a="#A48C63", bg="#F3EFE7", ad="#C9B48C"),
    "c": dict(name="بترولي ورملي", p="#143F49", a="#9C845C", bg="#F1EEE8", ad="#CDB68E"),
}


def word_ar(h=280):
    return lheight(L((ar_word(AR_FONT), "p")), h)


def fit_symbol(n, box=640):
    """Every mark at the same visual size: the wide one by width, the others by their larger side."""
    s = symbol(n)
    w, h = lsize(s)
    if n == "01":
        return lwidth(s, box * 1.1)
    return lheight(s, box) if h >= w else lwidth(s, box)


def desc(h):
    ar = to_origin(text(DESC_AR, FONTS["plexm"], 1000)[0])
    ar = scale(ar, h / size(ar)[1])
    e = caps(DESC_EN, EN_SB, h * 0.40, 0.16)
    return to_origin(ar), e


def seal(n, R=500):
    """The stamp: the mark inside a lettered ring (Arabic above, ALRAYA below)."""
    lw = R * 0.028
    outer = diff(circle(0, 0, R), circle(0, 0, R - lw))
    rin = R * 0.66
    inner = diff(circle(0, 0, rin), circle(0, 0, rin - lw * 0.55))
    mid = (R - lw + rin) / 2
    ar = text("الراية للمقاولات العامة والاستشارات الهندسية", FONTS["nkufi7"], 1000)[0]
    x0, y0, x1, y1 = bounds(ar)
    k = 0.106 * R / (y1 - y0)
    ar = scale(ar, k)
    x0, y0, x1, y1 = bounds(ar)
    ar = move(ar, -(x0 + x1) / 2, -(y0 + y1) / 2)
    e = en_name(0.074 * R, 0.62)
    x0, y0, x1, y1 = bounds(e)
    e = move(e, -(x0 + x1) / 2, -(y0 + y1) / 2)
    sep = union(rect(-mid - R * 0.02, -R * 0.02, R * 0.04, R * 0.04), rect(mid - R * 0.02, -R * 0.02, R * 0.04, R * 0.04))
    ring = union(outer, inner, arc_map(ar, mid, True), arc_map(e, mid, False))
    s = symbol(n)
    w, h = lsize(s)
    target = {"01": 1.40, "02": 1.18, "03": 1.58, "04": 1.62, "05": 1.42}[n] * rin     # width inside the inner ring
    s = lmove(lorigin(s), 0, 0, target / w)
    w, h = lsize(s)
    s = lmove(s, -w / 2, -h / 2)
    out = [(ring, "p"), (sep, "a")] + s
    return lorigin(out)


def lockups(n):
    out = {}
    out["symbol"] = lheight(symbol(n), 1000) if n != "01" else lwidth(symbol(n), 1000)
    sym = fit_symbol(n)
    wd = word_ar(280)
    ww, wh = lsize(wd)
    out["word"] = wd
    en_a = [(en_width(ww, 56), "a")]
    # stacked: the mark over the Arabic name over ALRAYA (same width)
    out["stacked"] = centre([sym, wd, en_a], 62)
    out["ar"] = centre([sym, wd], 62)
    en_big = [(en_name(150, 0.2), "p")]
    out["en"] = centre([sym, lwidth(en_big, ww * 1.12)], 76)
    # horizontal: the name block beside the mark
    blk = right_align([wd, en_a], 50)
    bh = lsize(blk)[1]
    hs = lheight(symbol(n), bh * 1.22) if n != "01" else lheight(symbol(n), bh * 1.0)
    out["horizontal"] = beside(blk, hs, bh * 0.2)
    hw, hh = lsize(out["horizontal"])
    dar, den = desc(hh * 0.105)
    dl = right_align([[(dar, "p")], [(den, "p")]], hh * 0.06)
    out["descriptor"] = right_align([out["horizontal"], [(rect(0, 0, hw, max(2, hh * 0.006)), "a")], dl], hh * 0.13)
    out["seal"] = seal(n)
    return out
