"""Builds tasanud/index.html — the development page of direction 05 «التساند».

    python3 tools/build9.py            # tasanud/index.html (+ logo files)
    python3 tools/build9.py --preview  # also preview/alraya-tasanud-preview.html (one self-contained file)

LOCAL WORK: this page is under review. Nothing here deploys or pushes.

Sections: hero → 1 idea → 2 drawing → 3 colours → 4 type → 5 usage rules →
6 patterns → 7 applications and posts → 8 final board → earlier directions.
Colours are CSS variables: the palette switch recolours everything.
Posts and stories are SVG templates built from the mark's own geometry
(its blocks as photo frames, its 30° line, its open centre as a marker).
"""
import base64, io, math, os, re, sys
sys.path.insert(0, os.path.dirname(__file__))
from fontTools import subset
from fontTools.ttLib import TTFont
import cairosvg
import identity9 as I
from vec import d as pd, bounds
from identity import lorigin, lsize

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOLS = os.path.dirname(__file__)
FONTS = os.path.join(TOOLS, "fonts")
OUT = os.path.join(ROOT, "tasanud")
PH = "../assets/photos/"
ARTIFACT = False        # True while building the private-page variant (preview/artifact/)

# the families are named after their role (the files are subsets, so they do
# not carry the typefaces' reserved names)
FACES = [
    ("RayaAr", 500, "markazi-text-arabic-500-normal.woff2", "ar"), ("RayaAr", 700, "markazi-text-arabic-700-normal.woff2", "ar"),
    ("RayaAr", 500, "markazi-text-latin-500-normal.woff2", "la"), ("RayaAr", 700, "markazi-text-latin-700-normal.woff2", "la"),
    ("RayaLa", 400, "marcellus-latin-400-normal.woff2", "la"),
    ("PlexAr", 400, "ibm-plex-sans-arabic-arabic-400-normal.woff2", "ar"), ("PlexAr", 400, "ibm-plex-sans-arabic-latin-400-normal.woff2", "la"),
    ("PlexAr", 500, "ibm-plex-sans-arabic-arabic-500-normal.woff2", "ar"), ("PlexAr", 500, "ibm-plex-sans-arabic-latin-500-normal.woff2", "la"),
    ("PlexAr", 600, "ibm-plex-sans-arabic-arabic-600-normal.woff2", "ar"), ("PlexAr", 600, "ibm-plex-sans-arabic-latin-600-normal.woff2", "la"),
]
RANGES = {"ar": "U+0600-06FF,U+200C-200F,U+FB50-FDFF,U+FE70-FEFC", "la": "U+0000-00FF,U+2010-2027,U+2030-206F,U+2212"}
AR, BODY, LA = "RayaAr,PlexAr,serif", "PlexAr,sans-serif", "RayaLa,RayaAr,serif"

LK, DIMS = {}, {}
FILL = {"p": "var(--p)", "a": "var(--a)"}
KINDS = ("symbol", "small", "stacked", "ar", "en", "horizontal", "descriptor", "seal", "seal_small", "wordmark", "word")


def font_css(chars):
    css = []
    for fam, wt, fn, rg in FACES:
        f = TTFont(os.path.join(FONTS, fn))
        cmap = f.getBestCmap()
        want = [ord(c) for c in chars if ord(c) in cmap]
        o = subset.Options(); o.layout_features = ["*"]; o.flavor = "woff2"; o.name_IDs = []; o.notdef_outline = True
        s = subset.Subsetter(o); s.populate(unicodes=want); s.subset(f)
        b = io.BytesIO(); f.flavor = "woff2"; f.save(b)
        css.append(f'@font-face{{font-family:"{fam}";src:url(data:font/woff2;base64,{base64.b64encode(b.getvalue()).decode()}) format("woff2");'
                   f'font-weight:{wt};font-style:normal;font-display:swap;unicode-range:{RANGES[rg]}}}')
    return "".join(css)


def lum(h):
    r, g, b = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    f = lambda c: c / 12.92 if c <= .03928 else ((c + .055) / 1.055) ** 2.4
    return .2126 * f(r) + .7152 * f(g) + .0722 * f(b)


def contrast(a, b):
    la, lb = sorted((lum(a), lum(b)), reverse=True)
    return (la + .05) / (lb + .05)


def paths(layers, nd=0):
    return "".join(f'<path fill="{FILL[r]}" d="{pd(p, nd)}"/>' for p, r in layers)


BLK = []          # the three blocks as path data (1000 box)
MARK_D = ""       # the whole mark (1000 box)
REF_D = ""        # the reference mark (1000 box)


def sprite():
    global MARK_D, REF_D
    out = []
    for kind in KINDS:
        layers = lorigin(LK[kind])
        w, h = lsize(layers)
        out.append(f'<symbol id="lk-{kind}" viewBox="0 0 {w:.0f} {h:.0f}">{paths(layers)}</symbol>')
        DIMS[kind] = (w, h)
    for i, b in enumerate(I.blocks()):
        BLK.append(pd(b, 1))
        out.append(f'<symbol id="b{i}" viewBox="0 0 1000 1000"><path fill="var(--p)" d="{BLK[i]}"/></symbol>')
    MARK_D = "".join(BLK)
    ref = REF_D = pd(I.mark(**I.REF), 1)
    out.append(f'<symbol id="m" viewBox="0 0 1000 1000"><path fill="var(--p)" d="{MARK_D}"/></symbol>')
    out.append(f'<symbol id="m-ref" viewBox="0 0 1000 1000"><path fill="var(--p)" d="{ref}"/></symbol>')
    out.append(f'<symbol id="m-small" viewBox="0 0 1000 1000"><path fill="var(--p)" d="{pd(I.mark(**I.SMALL), 1)}"/></symbol>')
    # honeycomb of the mark: solid and line. A pattern's content inherits from the pattern's own
    # ancestors, not from where it is used, so each colour is its own pattern.
    w, h, pos = I.tess_tile()
    cells = "".join(f'<use href="#m" x="{x - 500:.1f}" y="{y - 500:.1f}" width="1000" height="1000" style="--p:var(--c1)"/>' for x, y in pos)
    lines = "".join(f'<path d="{MARK_D}" transform="translate({x - 500:.1f} {y - 500:.1f})"/>' for x, y in pos)
    out.append(f'<pattern id="pt-fill" patternUnits="userSpaceOnUse" width="{w:.2f}" height="{h:.2f}" patternTransform="scale(.16)">{cells}</pattern>')
    for name, k, col in (("pt-line-a", .16, "var(--c2d)"), ("pt-line-al", .30, "var(--c2d)"), ("pt-line-w", .30, "#fff")):
        out.append(f'<pattern id="{name}" patternUnits="userSpaceOnUse" width="{w:.2f}" height="{h:.2f}" patternTransform="scale({k})">'
                   f'<g fill="none" stroke="{col}" stroke-width="{2.4 / k:.1f}">{lines}</g></pattern>')
    # one photographic treatment for every photo: calmer saturation, slightly firmer contrast
    out.append('<filter id="phf" color-interpolation-filters="sRGB"><feColorMatrix type="saturate" values=".62"/>'
               '<feComponentTransfer><feFuncR type="linear" slope="1.06" intercept="-.03"/><feFuncG type="linear" slope="1.06" intercept="-.03"/><feFuncB type="linear" slope="1.06" intercept="-.03"/></feComponentTransfer></filter>')
    return "".join(out)


def use(kind, sch="s-full", cls="", label=""):
    w, h = DIMS[kind]
    lab = f' role="img" aria-label="{label}"' if label else ' aria-hidden="true"'
    return f'<svg class="{(cls + " " + sch).strip()}" viewBox="0 0 {w:.0f} {h:.0f}"{lab}><use href="#lk-{kind}" width="{w:.0f}" height="{h:.0f}"/></svg>'


def mark(sch="s-full", cls="", ref="m", label=""):
    lab = f' role="img" aria-label="{label}"' if label else ' aria-hidden="true"'
    return f'<svg class="{(cls + " " + sch).strip()}" viewBox="60 0 880 1000"{lab}><use href="#{ref}" width="1000" height="1000"/></svg>'


# ------------------------------------------------------------------ SVG text
def T(x, y, s, size, fam=AR, w=700, fill="#fff", anchor="start", ls=0, op=1, rtl=True):
    """Arabic text is right-anchored at x by default (anchor='start' in RTL)."""
    d = "rtl" if rtl else "ltr"
    o = f' opacity="{op}"' if op != 1 else ""
    l = f' letter-spacing="{ls}"' if ls else ""
    return (f'<text x="{x}" y="{y}" font-family="{fam}" font-size="{size}" font-weight="{w}" fill="{fill}" direction="{d}" '
            f'text-anchor="{anchor}"{l}{o}>{s}</text>')


def E(x, y, s, size, fill="#fff", anchor="start", ls=4, op=1, fam=LA, w=400):
    return T(x, y, s, size, fam, w, fill, anchor, ls, op, rtl=False)


def tri(cx, cy, r, fill, rot=0):
    """The open centre as a marker."""
    pts = " ".join(f"{cx + r * math.cos(math.radians(a + rot)):.1f},{cy + r * math.sin(math.radians(a + rot)):.1f}" for a in (0, 120, 240))
    return f'<polygon points="{pts}" fill="{fill}"/>'


def img(key, x, y, w, h, tint=.16, clip=""):
    c = f' clip-path="url(#{clip})"' if clip else ""
    return (f'<g{c}><image href="{PH}{key}.jpg" x="{x}" y="{y}" width="{w}" height="{h}" preserveAspectRatio="xMidYMid slice" filter="url(#phf)"/>'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="var(--c1)" opacity="{tint}" style="mix-blend-mode:multiply"/></g>')


def m_use(x, y, h, color="#fff", ref="m"):
    return f'<use href="#{ref}" x="{x - h * .06:.1f}" y="{y}" width="{h}" height="{h}" style="--p:{color}"/>'


def lk_use(kind, x, y, w, sch):
    lw, lh = DIMS[kind]
    return f'<svg class="{sch}" x="{x}" y="{y}" width="{w}" height="{w * lh / lw:.1f}" viewBox="0 0 {lw:.0f} {lh:.0f}"><use href="#lk-{kind}" width="{lw:.0f}" height="{lh:.0f}"/></svg>'


def frame(w, h, body, label, cls="tp"):
    return f'<svg class="{cls}" viewBox="0 0 {w} {h}" role="img" aria-label="{label}" style="isolation:isolate">{body}</svg>'


# ------------------------------------------------------------------ posts 1080 × 1350
W, Hh, MG = 1080, 1350, 72
RX = W - MG        # right text edge


def post_project(uid, photo="t-project", title="اسم المشروع", sub="الموقع · نوع المشروع"):
    b = img(photo, 0, 0, W, Hh, .18)
    b += f'<polygon points="0,{Hh} 0,1104 196,990 {W},990 {W},{Hh}" fill="var(--c1)"/>'
    b += m_use(MG, MG, 104)
    b += T(RX, 1122, title, 104) + T(RX, 1196, sub, 36, BODY, 500, "var(--c2d)")
    b += tri(RX - 9, 1272, 11, "var(--c2d)", 180) + E(RX - 34, 1283, "PROJECT", 26, "#fff", "end", 7, .8)
    return frame(W, Hh, b, "قالب منشور: مشروع")


def post_phase(uid, photo="t-phase", n="02", title="مرحلة الهيكل", cur=1):
    cid = f"c{uid}"
    b = f'<rect width="{W}" height="{Hh}" fill="var(--bg)"/>'
    b += f'<defs><clipPath id="{cid}"><polygon points="0,0 {W},0 {W},770 {W - 156},860 0,860"/></clipPath></defs>'
    b += img(photo, 0, 0, W, 860, .14, cid)
    b += m_use(MG, MG, 104)
    b += T(RX, 1000, title, 100, fill="var(--c1)") + T(RX, 1066, "تقدّم العمل في الموقع", 34, BODY, 400, "var(--ink)", op=.75)
    b += T(MG, 1066, n, 200, AR, 500, "var(--c1)", "start", rtl=False) + E(MG + 4, 1118, "OF 04", 24, "var(--c2)", "start", 6)
    steps = ["الأساس", "الهيكل", "التشطيب", "التسليم"]
    y = 1218
    x0, x1 = RX - 60, MG + 60
    b += f'<rect x="{x1}" y="{y - 1.5}" width="{x0 - x1}" height="3" fill="var(--st)"/>'
    b += f'<rect x="{x0 - (x0 - x1) * cur / 3}" y="{y - 1.5}" width="{(x0 - x1) * cur / 3}" height="3" fill="var(--c1)"/>'
    for i, s in enumerate(steps):
        x = x0 - (x0 - x1) * i / 3
        if i == cur:
            b += tri(x, y, 17, "var(--c2)", -90)
        else:
            b += f'<circle cx="{x}" cy="{y}" r="8" fill="{"var(--c1)" if i < cur else "var(--st)"}"/>'
        b += T(x, y + 56, s, 30, BODY, 600 if i == cur else 400, "var(--c1)" if i <= cur else "var(--ink)", "middle", op=1 if i <= cur else .55)
    return frame(W, Hh, b, "قالب منشور: مراحل التنفيذ")


def post_plan(uid, photo="t-plan"):
    cid = f"c{uid}"
    k, tx, ty = 0.98, 50, 58
    b = f'<rect width="{W}" height="{Hh}" fill="var(--c1)"/>'
    b += f'<defs><clipPath id="{cid}"><path d="{MARK_D}" transform="translate({tx} {ty}) scale({k})"/></clipPath></defs>'
    b += img(photo, tx + 60, ty, 880 * k + 20, 1000 * k, .30, cid)
    b += T(RX, 1150, "المخططات", 32, BODY, 500, "var(--c2d)")
    b += T(RX, 1250, "من المخطط إلى الموقع", 92)
    b += E(MG, 1250, "DRAWINGS", 26, "#fff", "start", 7, .75)
    return frame(W, Hh, b, "قالب منشور: المخططات")


def post_detail(uid, photo="t-detail"):
    cid = f"c{uid}"
    k = 1.26
    tx, ty = 540 - 543.3 * k, 86 - 517.3 * k          # block 2 (the wide one) as the frame
    b = f'<rect width="{W}" height="{Hh}" fill="var(--bg)"/>'
    b += f'<defs><clipPath id="{cid}"><path d="{BLK[2]}" transform="translate({tx:.1f} {ty:.1f}) scale({k})"/></clipPath></defs>'
    b += img(photo, 40, 80, 1000, 620, .12, cid)
    b += T(RX, 836, "تفصيل هندسي", 32, BODY, 500, "var(--c2)")
    b += T(RX, 946, "واجهة خرسانية", 104, fill="var(--c1)")
    for i, (a, v) in enumerate((("المادة", "خرسانة ظاهرة"), ("المشروع", "اسم المشروع"))):
        y = 1046 + i * 78
        b += f'<rect x="{MG}" y="{y - 46}" width="{W - 2 * MG}" height="2" fill="var(--st)"/>'
        b += T(RX, y, a, 30, BODY, 400, "var(--ink)", op=.6) + T(RX - 190, y, v, 30, BODY, 500, "var(--ink)")
    b += f'<rect x="{MG}" y="{1046 + 2 * 78 - 46}" width="{W - 2 * MG}" height="2" fill="var(--st)"/>'
    b += m_use(MG, 1218, 76, "var(--c1)") + E(RX, 1272, "DETAIL", 26, "var(--c1)", "end", 7, .8)
    return frame(W, Hh, b, "قالب منشور: تفصيل هندسي")


def post_announce(uid, l1="عنوان الإعلان", l2="في سطرين"):
    cid = f"c{uid}"
    k = 2.3
    b = f'<rect width="{W}" height="{Hh}" fill="var(--c1)"/>'
    b += f'<defs><clipPath id="{cid}"><path d="{BLK[0]}" transform="translate({-250} {-150}) scale({k})"/></clipPath></defs>'
    b += f'<g clip-path="url(#{cid})" opacity=".5"><rect width="{W}" height="{Hh}" fill="url(#pt-line-al)"/></g>'
    b += T(RX, 600, "إعلان", 34, BODY, 500, "var(--c2d)")
    b += T(RX, 740, l1, 132) + T(RX, 880, l2, 132)
    b += f'<rect x="{RX - 150}" y="950" width="150" height="5" fill="var(--c2d)"/>'
    b += lk_use("horizontal", MG, 1170, 330, "s-dark")
    b += E(RX, 1262, "ANNOUNCEMENT", 26, "#fff", "end", 7, .75)
    return frame(W, Hh, b, "قالب منشور: إعلان")


def post_statement(uid):
    b = f'<rect width="{W}" height="{Hh}" fill="var(--bg)"/>'
    b += f'<use href="#m" x="-470" y="330" width="1500" height="1500" style="--p:var(--st)"/>'
    b += T(RX, 250, "الاستشارة والتنفيذ", 100, fill="var(--c1)") + T(RX, 366, "وصاحب المشروع:", 100, fill="var(--c1)")
    b += T(RX, 482, "منظومة واحدة.", 100, fill="var(--c2)")
    b += lk_use("wordmark", RX - 200, 1130, 200, "s-full")
    return frame(W, Hh, b, "قالب منشور: رسالة")


def post_site(uid, photo="t-site", tag="من الموقع"):
    b = img(photo, 0, 0, W, Hh, .2)
    b += m_use(MG, MG, 104)
    b += f'<polygon points="{W},{Hh - 250} {W},{Hh - 130} {W - 470},{Hh - 130} {W - 470},{Hh - 190} {W - 366},{Hh - 250}" fill="var(--c1)"/>'
    b += tri(RX - 9, Hh - 201, 11, "var(--c2d)", 180) + T(RX - 36, Hh - 172, tag, 50)
    return frame(W, Hh, b, "قالب منشور: من الموقع")


def post_logo(uid):
    b = f'<rect width="{W}" height="{Hh}" fill="var(--c1)"/>'
    b += f'<g opacity=".07"><rect width="{W}" height="{Hh}" fill="url(#pt-line-w)"/></g>'
    b += lk_use("stacked", 340, 300, 400, "s-dark")
    return frame(W, Hh, b, "قالب منشور: الشعار")


# ------------------------------------------------------------------ stories 1080 × 1920
SH = 1920


def story_project(uid, photo="t-story-a"):
    b = img(photo, 0, 0, W, SH, .2)
    b += m_use(MG, 150, 112)
    b += f'<polygon points="0,{SH} 0,1500 196,1386 {W},1386 {W},{SH}" fill="var(--c1)"/>'
    b += T(RX, 1536, "اسم المشروع", 116) + T(RX, 1614, "الموقع · نوع المشروع", 38, BODY, 500, "var(--c2d)")
    b += tri(RX - 9, 1710, 11, "var(--c2d)", 180) + E(RX - 34, 1721, "PROJECT", 27, "#fff", "end", 7, .8)
    return frame(W, SH, b, "قالب ستوري: مشروع", "tp ts")


def story_phase(uid, photo="t-story-b"):
    cid = f"c{uid}"
    k = 2.02
    tx, ty = 72 - 67 * k, 150 - 50 * k                # block 0 (the tall one) as the frame
    b = f'<rect width="{W}" height="{SH}" fill="var(--bg)"/>'
    b += f'<defs><clipPath id="{cid}"><path d="{BLK[0]}" transform="translate({tx:.1f} {ty:.1f}) scale({k})"/></clipPath></defs>'
    b += img(photo, 60, 140, 720, 1500, .14, cid)
    b += T(RX, 326, "02", 220, AR, 500, "var(--c1)", "end", rtl=False) + E(RX, 382, "OF 04", 26, "var(--c2)", "end", 6)
    b += T(RX, 1560, "مرحلة الهيكل", 112, fill="var(--c1)") + T(RX, 1634, "تقدّم العمل في الموقع", 38, BODY, 400, "var(--ink)", op=.75)
    b += f'<rect x="{RX - 150}" y="1690" width="150" height="5" fill="var(--c2)"/>'
    b += m_use(MG, 1690, 92, "var(--c1)")
    return frame(W, SH, b, "قالب ستوري: مراحل التنفيذ", "tp ts")


def story_announce(uid):
    b = f'<rect width="{W}" height="{SH}" fill="var(--c1)"/>'
    b += f'<g opacity=".16"><rect width="{W}" height="{SH}" fill="url(#pt-line-al)"/></g>'
    b += f'<rect y="640" width="{W}" height="640" fill="var(--c1)"/>'
    b += T(540, 800, "إعلان", 36, BODY, 500, "var(--c2d)", "middle")
    b += T(540, 950, "عنوان الإعلان", 136, anchor="middle") + T(540, 1096, "في سطرين", 136, anchor="middle")
    b += tri(540, 1190, 14, "var(--c2d)", 90)
    b += lk_use("stacked", 430, 1420, 220, "s-dark")
    return frame(W, SH, b, "قالب ستوري: إعلان", "tp ts")


# ------------------------------------------------------------------ applications on photographs
#   logo = kind, centre x, centre y, width, rotate°, skewY°, scheme, blend, opacity
PHOTOS = [
    dict(key="facade", size=(1240, 930), label="واجهة المبنى", cls="full", shadow=True, logo=("stacked", 842, 498, 236, 0, 20.8, "s-full", "normal", 1)),
    dict(key="board", size=(1400, 1050), label="لوحة المشروع", matrix="matrix(.508 -.19 0 .55 370 320)", logo=("descriptor", 500, 470, 760, 0, 0, "s-full", "multiply", .93)),
    dict(key="helmet", size=(1400, 1050), label="خوذة الموقع", logo=("symbol", 668, 540, 232, -5, 0, "s-full", "multiply", .88)),
    dict(key="car", size=(1200, 510), view=(0, 0, 1132, 510), label="سيارة الشركة", cls="wide", logo=("horizontal", 676, 224, 150, 0, -3.8, "s-full", "multiply", .9)),
    dict(key="letter", size=(1400, 1050), label="الأوراق الرسمية", cls="third", logo=("horizontal", 905, 205, 230, 0, 0, "s-full", "multiply", .94),
         extra='<rect x="400" y="282" width="605" height="2.2" fill="var(--c2)" opacity=".8"/>'),
    dict(key="stampcard", size=(1000, 750), label="الختم", cls="third", logo=("seal", 501, 374, 318, -7, 0, "s-mono", "multiply", .8)),
    dict(key="folder", size=(1200, 900), label="ملف المخططات", cls="third", logo=("stacked", 596, 428, 200, 2, 0, "s-mono", "multiply", .9)),
]
BYKEY = {p["key"]: p for p in PHOTOS}


def photo(ph, uid, caption=True):
    Wp, Hp = ph["size"]
    kind, cx, cy, w, rot, skew, sch, blend, op = ph["logo"]
    lw, lh = DIMS[kind]
    if kind == "symbol":
        k = w / max(lw, lh); w, h = lw * k, lh * k
    else:
        h = w * lh / lw
    tf = (ph.get("matrix", "") + f" translate({cx} {cy})" + (f" rotate({rot})" if rot else "") + (f" skewY({skew})" if skew else "")).strip()
    defs = flt = ""
    if ph.get("shadow"):
        defs = f'<defs><filter id="sh{uid}" x="-20%" y="-20%" width="140%" height="140%"><feDropShadow dx="5" dy="6" stdDeviation="3" flood-color="#000" flood-opacity=".32"/></filter></defs>'
        flt = f' filter="url(#sh{uid})"'
    logo = (f'<g class="{sch}" transform="{tf}" style="mix-blend-mode:{blend}" opacity="{op}"{flt}>'
            f'<use href="#lk-{kind}" x="{-w / 2:.1f}" y="{-h / 2:.1f}" width="{w:.1f}" height="{h:.1f}"/></g>')
    extra = f'<g style="mix-blend-mode:multiply">{ph["extra"]}</g>' if ph.get("extra") else ""
    vx, vy, vw, vh = ph.get("view", (0, 0, Wp, Hp))
    cls = ("shot " + ph.get("cls", "")).strip()
    cap = f'<figcaption><b>تصور تطبيقي</b> · {ph["label"]}</figcaption>' if caption else ""
    return (f'<figure class="{cls}"><div class="shot-w"><svg viewBox="{vx} {vy} {vw} {vh}" preserveAspectRatio="xMidYMid slice" role="img" aria-label="تصور تطبيقي: {ph["label"]}" style="isolation:isolate">'
            f'{defs}<image href="{PH}{ph["key"]}.jpg" width="{Wp}" height="{Hp}"/>{extra}{logo}</svg></div>{cap}</figure>')


# ------------------------------------------------------------------ sections
def hero():
    ps = I.parts()
    g = ""
    for i, (p, (dx, dy)) in enumerate(ps):
        g += f'<g data-an="slide" data-t="{i * .2:.2f} {.5 + i * .2:.2f}" data-v="{dx:.0f} {dy:.0f}"><path fill="var(--p)" d="{pd(p, 1)}"/></g>'
    return f'''<header class="hero" id="top">
  <div class="hero-pt" aria-hidden="true"><svg width="100%" height="100%"><rect width="100%" height="100%" fill="url(#pt-line-w)"/></svg></div>
  <div class="hero-in">
    <p class="hero-k"><span>الاتجاه 05</span><i>قيد التطوير والمراجعة</i></p>
    <div class="hero-m"><svg class="rv s-dark" data-rv viewBox="-40 -100 1080 1200" role="img" aria-label="رمز التساند">{g}</svg></div>
    <h1>التساند</h1>
    <p class="hero-s">ثلاث كتل متساوية، كل واحدة تسند الأخرى.</p>
  </div>
  <a class="hero-cue" href="#idea" aria-label="ابدأ"><i></i></a>
</header>'''


def sec_idea():
    lab = [("الاستشارة الهندسية", 250, 300), ("التنفيذ", 742, 250), ("صاحب المشروع", 560, 770)]
    labs = "".join(f'<g class="lb" style="--i:{i}"><circle cx="{x}" cy="{y}" r="9" fill="var(--c2d)"/></g>' for i, (t, x, y) in enumerate(lab))
    items = "".join(f'<li class="fx" style="--dl:{.1 + i * .08:.2f}s"><i>{i + 1}</i><b>{t}</b></li>' for i, (t, _, _) in enumerate(lab))
    dia = f'''<svg class="idea-d" viewBox="0 0 1000 1000" role="img" aria-label="الكتل الثلاث">
      <use href="#b0" width="1000" height="1000" style="--p:var(--c1)"/><use href="#b1" width="1000" height="1000" style="--p:var(--c1)"/><use href="#b2" width="1000" height="1000" style="--p:var(--c1)"/>
      {"".join(f'<text x="{x}" y="{y + 14}" text-anchor="middle" font-family="{LA}" font-size="64" fill="#fff">{i + 1}</text>' for i, (_, x, y) in enumerate(lab))}
    </svg>'''
    return f'''<section class="sec idea" id="idea" data-nav="الفكرة"><div class="wrap two" data-r>
  <div>
    <p class="num fx">01</p><h2 class="fx">الفكرة</h2>
    <p class="lead fx" style="--dl:.05s">ثلاث كتل متساوية تلتقي حول مركز مفتوح. لا تقوم واحدة منها وحدها؛ كل كتلة ترتكز على التي بعدها، فيكتمل الشكل بها مجتمعة.</p>
    <p class="fx" style="--dl:.1s">هي أطراف كل مشروع، ضمن منظومة واحدة متوازنة:</p>
    <ol class="three">{items}</ol>
    <p class="fx note" style="--dl:.3s">الكتل متساوية عن قصد: لا طرف أكبر من الآخر، والمركز المفتوح هو ما يجتمعون حوله.</p>
  </div>
  <div class="fx" style="--dl:.1s">{dia}</div>
</div></section>'''


def construction():
    c, R, rho, g = 500, I.R, I.RHO, I.G
    hx = " ".join(f"{c + R * math.cos(math.radians(90 + 60 * k)):.1f},{c + R * math.sin(math.radians(90 + 60 * k)):.1f}" for k in range(6))
    ax = ""
    for i in range(3):
        th = math.radians(I.TH0 + 120 * i)
        ux, uy = math.cos(th), math.sin(th); nx, ny = uy, -ux
        ox, oy = c + nx * rho, c + ny * rho
        ax += f'<line class="cl" pathLength="1" x1="{ox - ux * 560:.1f}" y1="{oy - uy * 560:.1f}" x2="{ox + ux * 560:.1f}" y2="{oy + uy * 560:.1f}"/>'
    tri_ = f'<polygon class="ct" points="413.4,350 413.4,650 673.2,500"/>'
    dims = (f'<g class="dm"><line x1="388" y1="350" x2="388" y2="650"/><line x1="378" y1="350" x2="398" y2="350"/><line x1="378" y1="650" x2="398" y2="650"/>'
            f'<text x="370" y="508" text-anchor="end" direction="ltr" font-family="{LA}" font-size="30">0.30 H</text>'
            f'<line x1="413.4" y1="150" x2="443.4" y2="150" stroke-width="6"/><text x="462" y="160" direction="ltr" text-anchor="start" font-family="{LA}" font-size="30">0.03 H</text>'
            f'<line x1="975" y1="0" x2="975" y2="1000"/><line x1="965" y1="0" x2="985" y2="0"/><line x1="965" y1="1000" x2="985" y2="1000"/>'
            f'<text x="992" y="510" direction="ltr" text-anchor="start" font-family="{LA}" font-size="30">H</text>'
            f'<path d="M500,500 m70,0 a70,70 0 0 0 -105,-60.6" fill="none"/><text x="560" y="455" direction="ltr" text-anchor="start" font-family="{LA}" font-size="26">120°</text></g>')
    return f'''<svg class="cons" data-draw viewBox="-20 -30 1110 1060" role="img" aria-label="بناء الرمز هندسياً">
      <polygon class="ch" pathLength="1" points="{hx}"/>
      <use href="#m" width="1000" height="1000" class="cm"/>{ax}{tri_}{dims}</svg>'''


def sec_drawing():
    sizes = "".join(f'<span style="--s:{s}px">{mark("s-full", "", "m-small" if s <= 24 else "m")}<i dir="ltr">{s}</i></span>' for s in (64, 48, 32, 24, 16))
    return f'''<section class="sec draw" id="drawing" data-nav="الرسم"><div class="wrap">
  <div data-r><p class="num fx">02</p><h2 class="fx">رسم الرمز</h2>
  <p class="lead fx" style="--dl:.05s">الفكرة كما هي. الذي تغيّر هو دقة الرسم.</p></div>
  <div class="ba" data-r>
    <figure class="fx"><div class="pn">{mark("s-mute", "", "m-ref")}</div><figcaption>المرجع الموافق عليه</figcaption></figure>
    <figure class="fx" style="--dl:.08s"><div class="pn">{mark("s-full", "", "m", "الرمز بعد الصقل")}</div><figcaption>بعد الصقل</figcaption></figure>
    <figure class="fx ov" style="--dl:.16s"><div class="pn"><svg viewBox="60 0 880 1000" aria-hidden="true"><use href="#m" width="1000" height="1000" style="--p:var(--c1)"/><path d="{REF_D}" fill="none" stroke="var(--c2d)" stroke-width="7" stroke-dasharray="18 12"/></svg></div><figcaption>المرجع بخط متقطّع فوق الرسم الجديد: الفرق في الفواصل والمركز فقط</figcaption></figure>
  </div>
  <div class="two cons-w" data-r>
    <div class="fx">{construction()}</div>
    <ul class="chg">
      <li class="fx"><b>الكتل الثلاث شكل واحد</b><span>الكتلة نفسها مُدارة 120° مرتين، فتساويها مضمون بالبناء لا بالعين.</span></li>
      <li class="fx" style="--dl:.06s"><b>المركز المفتوح 30% من الارتفاع</b><span>مثلث متساوي الأضلاع في مركز السداسي تماماً. كان 29% في المرجع.</span></li>
      <li class="fx" style="--dl:.12s"><b>الفاصل 3% من الارتفاع</b><span>عُشر ضلع المركز بالضبط، وبعرض واحد في الفواصل الثلاثة. كان 2.6%، ففُتح قليلاً حتى لا ينغلق في الأحجام الصغيرة.</span></li>
      <li class="fx" style="--dl:.18s"><b>زاويتان فقط</b><span>كل الحواف عمودية أو مائلة 30°، فلا يوجد خط خارج النظام.</span></li>
    </ul>
  </div>
  <h3 class="h3" data-r><span class="fx">اختبار الرمز</span></h3>
  <div class="tests" data-r>
    <figure class="fx"><div class="pn">{mark("s-full")}</div><figcaption>الرمز وحده</figcaption></figure>
    <figure class="fx" style="--dl:.05s"><div class="pn">{use("ar")}</div><figcaption>مع «الراية»</figcaption></figure>
    <figure class="fx" style="--dl:.1s"><div class="pn">{use("en")}</div><figcaption>مع ALRAYA</figcaption></figure>
    <figure class="fx" style="--dl:.15s"><div class="pn pn-w">{use("stacked", "s-black")}</div><figcaption>أسود</figcaption></figure>
    <figure class="fx" style="--dl:.2s"><div class="pn pn-k">{use("stacked", "s-white")}</div><figcaption>أبيض</figcaption></figure>
  </div>
  <div class="small" data-r>
    <div class="sm-a fx"><span class="av s-dark">{mark("s-dark", "", "m-small")}</span><span class="av av-l">{mark("s-full", "", "m-small")}</span><em>صورة حساب</em></div>
    <div class="sm-b fx" style="--dl:.06s"><span class="st1">{use("seal_small", "s-mono")}</span><span class="st2">{use("seal_small", "s-mono")}</span><em>ختم صغير</em></div>
    <div class="sm-c fx" style="--dl:.12s"><div class="sz-r">{sizes}</div><em>بالمقاس الفعلي على الشاشة</em></div>
    <p class="fx" style="--dl:.18s"><b>نسخة للأحجام الصغيرة.</b> تحت 24 بكسل وفي الأختام الصغيرة يُستخدم رسم ثانٍ بفاصل أعرض (4.2%) ومركز أوسع، حتى تبقى الكتل الثلاث مقروءة.</p>
  </div>
</div></section>'''


def sec_colors():
    cards = ""
    keys = ("p", "a", "bg", "stone", "ink")
    for i, (k, p) in enumerate(I.PAL.items()):
        st = f'--c1:{p["p"]};--c1d:{p["deep"]};--c2:{p["a"]};--c2d:{p["ad"]};--bg:{p["bg"]};--st:{p["stone"]};--ink:{p["ink"]}'
        sw = "".join(f'<li style="background:{p[kk]}" class="{"lt" if kk in ("bg", "stone") else ""}"><b>{p["names"][j]}</b><i dir="ltr">{p[kk].upper()}</i></li>' for j, kk in enumerate(keys))
        sw += f'<li style="background:{p["ad"]}" class="lt"><b>المكمّل على الداكن</b><i dir="ltr">{p["ad"].upper()}</i></li><li style="background:{p["deep"]}"><b>الأساسي العميق</b><i dir="ltr">{p["deep"].upper()}</i></li>'
        bar = "".join(f'<span style="flex:{v};background:{p[kk]}" title="{v}%"></span>' for kk, v in I.RATIO)
        leg = " · ".join(f'{p["names"][keys.index(kk)]} <bdi dir="ltr">{v}%</bdi>' for kk, v in I.RATIO)
        cards += f'''<article class="pc fx" style="--dl:{i * .07:.2f}s;{st}" data-pal="{k}">
      <header><h3>{p["name"]}</h3><em dir="ltr">{p["en"]}</em></header>
      <ul class="sw5">{sw}</ul>
      <div class="pc-s"><div class="pc-l">{use("stacked")}</div><div class="pc-d">{use("stacked", "s-dark")}</div></div>
      <div class="rb" aria-hidden="true">{bar}</div><p class="rb-l">نسب الاستخدام: {leg}</p>
      <p class="pc-c">تباين المكمّل: على الفاتح <bdi dir="ltr">{contrast(p["a"], p["bg"]):.1f}:1</bdi> · على الداكن <bdi dir="ltr">{contrast(p["ad"], p["p"]):.1f}:1</bdi></p>
      <button type="button" class="pc-b" aria-pressed="false">طبّق على الصفحة كلها</button>
    </article>'''
    return f'''<section class="sec pal" id="colors" data-nav="الألوان"><div class="wrap" data-r>
  <p class="num fx">03</p><h2 class="fx">الألوان</h2>
  <p class="lead fx" style="--dl:.05s">ثلاث لوحات، في كل واحدة لون أساسي ولون مكمّل وأرضية ومحايدان، مع درجة أعمق من الأساسي ودرجة أفتح من المكمّل للخلفيات الداكنة. اضغط «طبّق» فتتلوّن بها الصفحة كلها.</p>
  <div class="pc-g">{cards}</div>
  <ul class="rules3">
    <li class="fx"><b>الرمز بلون واحد دائماً</b><span>الأساسي على الفاتح، والأبيض على الداكن. اللون المكمّل لـALRAYA والخطوط والعلامات الصغيرة.</span></li>
    <li class="fx" style="--dl:.06s"><b>ألوان مسطّحة</b><span>بلا تدرّج ولا لمعة معدنية، فتُطبع كما هي وتعمل بنسخة أحادية.</span></li>
    <li class="fx" style="--dl:.12s"><b>قيم الطباعة لاحقاً</b><span>الأكواد هنا للشاشة (HEX). قيم CMYK وPantone تُضبط مع المطبعة بعد اختيار اللوحة.</span></li>
  </ul>
  <p class="pal-n fx">نرشّح الأولى: النحاسي هو الأوضح بين الألوان المكمّلة الثلاثة على الأرضية الفاتحة. المكمّل في اللوحات الثلاث لا يُستخدم لنص صغير على الفاتح.</p>
</div></section>'''


def sec_type():
    return f'''<section class="sec type" id="type" data-nav="الخطوط"><div class="wrap">
  <div data-r><p class="num fx">04</p><h2 class="fx">الخطوط</h2>
  <p class="lead fx" style="--dl:.05s">خطّ نسخي حديث للعربية، وحروف رومانية كلاسيكية للإنكليزية. اللغتان بوزن بصري واحد، ولا تتنافسان.</p></div>
  <div class="ty-g" data-r>
    <article class="ty fx">
      <p class="ty-k">العربي · العناوين والشعار</p>
      <p class="ty-big ar">الراية</p>
      <p class="ty-n" dir="ltr">Markazi Text</p>
      <p class="ty-s ar">أبجد هوّز حطّي كلمن سعفص قرشت</p>
      <p class="ty-w"><span class="ar w5">متوسط 500</span><span class="ar w7">عريض 700</span></p>
      <p class="ty-d">خط نسخي معاصر بتباين هادئ بين السميك والرفيع، قريب من أناقة خطوط العناوين التحريرية وتوازنها. رخصة SIL Open Font 1.1: يُستخدم تجارياً بلا مقابل.</p>
    </article>
    <article class="ty fx" style="--dl:.08s">
      <p class="ty-k">الإنكليزي · ALRAYA والعناوين</p>
      <p class="ty-big la" dir="ltr">ALRAYA</p>
      <p class="ty-n" dir="ltr">Marcellus</p>
      <p class="ty-s la" dir="ltr">ABCDEFGHIJKLM NOPQRSTUVWXYZ</p>
      <p class="ty-w la" dir="ltr"><span>0123456789</span></p>
      <p class="ty-d">حروف كبيرة بنسب رومانية وأطراف ناعمة، تجاور الخط العربي دون أن تطغى عليه. تُكتب ALRAYA بتباعد واسع وبعرض الكلمة العربية. رخصة SIL Open Font 1.1.</p>
    </article>
    <article class="ty ty-b fx" style="--dl:.16s">
      <p class="ty-k">النصوص · عربي وإنكليزي</p>
      <p class="ty-n" dir="ltr">IBM Plex Sans Arabic · IBM Plex Sans</p>
      <p class="ty-p">للفقرات والتعليقات والبيانات. واضح بالأحجام الصغيرة وعلى الشاشة والورق، وحروفه العربية واللاتينية مرسومة كعائلة واحدة.</p>
      <p class="ty-p" dir="ltr" lang="en">For paragraphs, captions and data. Clear at small sizes, on screen and in print.</p>
    </article>
  </div>
  <div class="hier fx" data-r>
    <div class="hr-ar">
      <p class="h-cap">تعليق · Plex 500</p>
      <p class="h-1 ar">عنوان رئيسي بخط العناوين</p>
      <p class="h-2 ar">عنوان فرعي يشرح الفكرة في سطر</p>
      <p class="h-p">نص الفقرة بخط النصوص. جمل قصيرة وواضحة، بسطر مريح للقراءة ومسافة كافية بين السطور.</p>
    </div>
    <div class="hr-en" dir="ltr" lang="en">
      <p class="h-cap">CAPTION · PLEX 500</p>
      <p class="h-1 la">MAIN HEADLINE</p>
      <p class="h-2 la">A SUBHEAD IN ONE LINE</p>
      <p class="h-p">Body text in the text face. Short, clear sentences with a comfortable line length.</p>
    </div>
  </div>
  <p class="ty-note fx" data-r>كلمة «الراية» في الشعار مأخوذة من الخط نفسه، مع تقوية بصرية خفيفة حتى توازن كتلة الرمز. الحروف واتصالاتها ونقاطها لم تُغيَّر. لم نستخدم خط «ثمانية» ولم نقلّد شكله؛ اخترنا الأقرب إلى إحساسه بين الخطوط المفتوحة الرخصة.</p>
</div></section>'''


def dont(body, label):
    return (f'<figure class="dn fx"><div class="pn"><svg viewBox="0 0 1000 1000" aria-hidden="true">{body}'
            f'<g class="x"><line x1="800" y1="60" x2="940" y2="200"/><line x1="940" y1="60" x2="800" y2="200"/></g></svg></div><figcaption>{label}</figcaption></figure>')


def sec_rules():
    sw, sh = DIMS["stacked"]
    cs = I.SIDE * 640 / 1000          # clear space = side of the open centre at the lockup's scale
    clear = (f'<svg class="clr" viewBox="{-cs - 20:.0f} {-cs - 20:.0f} {sw + 2 * cs + 40:.0f} {sh + 2 * cs + 40:.0f}" role="img" aria-label="المسافة الآمنة">'
             f'<rect class="cz" x="{-cs:.0f}" y="{-cs:.0f}" width="{sw + 2 * cs:.0f}" height="{sh + 2 * cs:.0f}"/><rect class="cb" x="0" y="0" width="{sw:.0f}" height="{sh:.0f}"/>'
             f'<use href="#lk-stacked" width="{sw:.0f}" height="{sh:.0f}" class="s-full"/>'
             f'<g class="cx"><line x1="{sw / 2:.0f}" y1="{-cs:.0f}" x2="{sw / 2:.0f}" y2="0"/><text x="{sw / 2 + 18:.0f}" y="{-cs / 2 + 12:.0f}" direction="ltr" text-anchor="start" font-family="{LA}" font-size="44">x</text>'
             f'<line x1="{sw:.0f}" y1="{sh / 2:.0f}" x2="{sw + cs:.0f}" y2="{sh / 2:.0f}"/><text x="{sw + cs / 2:.0f}" y="{sh / 2 - 16:.0f}" text-anchor="middle" font-family="{LA}" font-size="44">x</text></g></svg>')
    m = '<use href="#m" width="1000" height="1000" style="--p:var(--c1)"/>'
    donts = (dont('<g transform="translate(500 500) scale(1.25 .72) translate(-500 -500)">' + m + '</g>', "لا يُمدّ ولا يُضغط")
             + dont('<g transform="rotate(24 500 500) scale(.86) translate(80 80)">' + m + '</g>', "لا يُدار")
             + dont('<use href="#b0" width="1000" height="1000" style="--p:var(--c1)"/><use href="#b1" width="1000" height="1000" style="--p:var(--c2)"/><use href="#b2" width="1000" height="1000" style="--p:var(--st)"/>', "لا تُلوَّن الكتل بألوان مختلفة")
             + dont(m + '<polygon points="413.4,350 413.4,650 673.2,500" fill="var(--c2)"/>', "لا يُملأ المركز ولا يوضع فيه شيء")
             + dont(f'<path d="{MARK_D}" fill="none" stroke="var(--c1)" stroke-width="14"/>', "لا يُرسم بخط خارجي")
             + dont('<defs><linearGradient id="dg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#E8C77A"/><stop offset=".5" stop-color="#8A6A2A"/><stop offset="1" stop-color="#F3DFA2"/></linearGradient></defs>'
                    f'<path d="{MARK_D}" fill="url(#dg)"/>', "بلا تدرّج ولا لمعة ولا ظل"))
    vers = [("stacked", "الرئيسي", "للواجهات واللوحات وأول ظهور"), ("horizontal", "الأفقي", "للأوراق والسيارات والمساحات العريضة"),
            ("ar", "عربي", "حين يكفي الاسم العربي"), ("en", "إنكليزي", "للمراسلات والجهات الأجنبية"),
            ("symbol", "الرمز", "صورة الحساب والخوذة والأيقونات"), ("descriptor", "مع الوصف", "حين يُذكر النشاط"), ("seal", "الختم", "للوثائق والمخططات"),
            ("wordmark", "الاسم", "حين يكون الرمز حاضراً بجواره"), ("small", "الأحجام الصغيرة", "تحت 24 بكسل وفي الأختام الصغيرة")]

    def buttons(k, name):
        if ARTIFACT:
            return ""
        p, v = "logos/png/", f"logos/alraya-tasanud-{k}"
        return (f'<div class="dlb" role="group" aria-label="تحميل {name}">'
                f'<a class="b1" href="{p}{png_name(k, "pal-a")}" download aria-label="تحميل {name} PNG ملوّن بخلفية شفافة">PNG ملوّن</a>'
                f'<a href="{p}{png_name(k, "black")}" download aria-label="تحميل {name} PNG أسود">أسود</a>'
                f'<a href="{p}{png_name(k, "white")}" download aria-label="تحميل {name} PNG أبيض">أبيض</a>'
                f'<a href="{p}{png_name(k, "pal-a-on-dark")}" download aria-label="تحميل {name} PNG للخلفية الداكنة">للداكن</a>'
                f'<a class="b2" href="{v}-pal-a.svg" download aria-label="تحميل {name} SVG" dir="ltr">SVG</a></div>')
    vg = "".join(f'<figure class="fx" style="--dl:{i * .04:.2f}s"><div class="pn">{use(k, "s-mono" if k == "seal" else "s-full")}</div><figcaption><b>{a}</b>{b}</figcaption>{buttons(k, a)}</figure>'
                 for i, (k, a, b) in enumerate(vers))
    dl = '<p class="dl fx" data-r>أزرار PNG تحمّل الشعار بخلفية شفافة، بعرض أو ارتفاع 3000 بكسل، ومع هامش فارغ حوله. «أبيض» و«للداكن» للخلفيات الداكنة. ملف SVG للتعديل والطباعة.</p>'
    if ARTIFACT:
        dl = '<p class="dl fx" data-r>ملفات PNG وSVG لكل النسخ والألوان موجودة في مجلد المشروع <bdi dir="ltr">tasanud/logos</bdi>.</p>'
    return f'''<section class="sec rules" id="rules" data-nav="قواعد الاستخدام"><div class="wrap">
  <div data-r><p class="num fx">05</p><h2 class="fx">قواعد استخدام الشعار</h2>
  <p class="lead fx" style="--dl:.05s">نسخ الشعار من رسم واحد. لكل واحدة موضعها، وتحتها أزرار تحميلها.</p></div>
  <div class="vers" id="download" data-r>{vg}</div>
  {dl}
  <div class="two rl" data-r>
    <div class="fx">{clear}</div>
    <ul class="chg">
      <li class="fx"><b>المسافة الآمنة</b><span>مساحة فارغة حول الشعار من كل جهة تساوي ضلع المركز المفتوح (x). لا يدخلها نص ولا حافة.</span></li>
      <li class="fx" style="--dl:.06s"><b>أصغر مقاس على الشاشة</b><span>الرمز 24 بكسل؛ وتحته حتى 16 بكسل بنسخة الأحجام الصغيرة. الشعار مع الاسم 96 بكسل عرضاً.</span></li>
      <li class="fx" style="--dl:.12s"><b>أصغر مقاس في الطباعة</b><span>اقتراح أولي: الرمز 8 مم، والشعار مع الاسم 25 مم عرضاً. يُثبَّت بعد أول تجربة طباعة فعلية.</span></li>
      <li class="fx" style="--dl:.18s"><b>الخلفيات</b><span>على الفاتح بالأساسي، وعلى الداكن بالأبيض. على الصور يوضع فوق منطقة هادئة داكنة أو فاتحة، لا فوق تفاصيل مزدحمة.</span></li>
    </ul>
  </div>
  <h3 class="h3" data-r><span class="fx">ما لا يُفعل</span></h3>
  <div class="dns" data-r>{donts}</div>
</div></section>'''


def sec_patterns():
    cid = "cpat"
    k = 1.5
    mask = (f'<svg viewBox="0 0 1000 750" aria-hidden="true" style="isolation:isolate"><rect width="1000" height="750" fill="var(--bg)"/>'
            f'<defs><clipPath id="{cid}"><path d="{BLK[2]}" transform="translate({500 - 543.3 * k:.1f} {375 - 758.6 * k:.1f}) scale({k})"/></clipPath></defs>'
            + img("t-style-material", -100, 0, 1200, 750, .14, cid) + '</svg>')
    slant = ('<svg viewBox="0 0 1000 750" aria-hidden="true"><rect width="1000" height="750" fill="var(--st)"/>'
             '<polygon points="0,750 0,470 242,330 1000,330 1000,750" fill="var(--c1)"/>'
             '<path d="M242,330 L0,470" stroke="var(--c2d)" stroke-width="5"/><path d="M160,330 a82,82 0 0 0 11,41" fill="none" stroke="var(--c2d)" stroke-width="3"/>'
             f'<text x="96" y="318" direction="ltr" text-anchor="start" font-family="{LA}" font-size="40" fill="var(--c1)">30°</text></svg>')
    marker = ('<svg viewBox="0 0 1000 750" aria-hidden="true"><rect width="1000" height="750" fill="var(--bg)"/>'
              + "".join(tri(880, 250 + i * 125, 16, "var(--c2)", 180) + f'<rect x="150" y="{238 + i * 125}" width="{(620, 480, 560)[i]}" height="22" fill="var(--st)" transform="translate({(0, 140, 60)[i]} 0)"/>' for i in range(3))
              + '</svg>')
    tiles = [
        ('<svg width="100%" height="100%" aria-hidden="true"><rect width="100%" height="100%" fill="var(--bg)"/><rect width="100%" height="100%" fill="url(#pt-fill)"/></svg>', "خلية النحل", "الرمز مكرَّراً كما تتراصّ السداسيات. للأغلفة والخلفيات الكبيرة.", "pt"),
        ('<svg width="100%" height="100%" aria-hidden="true"><rect width="100%" height="100%" fill="var(--c1)"/><g opacity=".7"><rect width="100%" height="100%" fill="url(#pt-line-a)"/></g></svg>', "الخطوط", "النمط نفسه بخط رفيع. للخلفيات الهادئة خلف النصوص.", "pt"),
        ('<svg viewBox="0 0 1000 750" preserveAspectRatio="xMidYMid slice" aria-hidden="true"><rect width="1000" height="750" fill="var(--c1)"/><use href="#m" x="-420" y="-520" width="1700" height="1700" style="--p:var(--c1d)"/></svg>', "القطع الكبير", "جزء من الرمز مكبَّراً ومقصوصاً بحافة التصميم، بدرجة قريبة من الخلفية.", ""),
        (mask, "الكتلة إطاراً", "إحدى الكتل الثلاث تصير إطاراً للصورة. صورة واحدة في كتلة واحدة.", ""),
        (slant, "ميل 30°", "زاوية الرمز نفسها تشطف طرف اللوحات والشرائط. لا تُستخدم زاوية أخرى.", ""),
        (marker, "المثلث", "المركز المفتوح صغيراً: علامة قبل العناوين والقوائم وفي فواصل الختم.", ""),
    ]
    cells = "".join(f'<figure class="pt-c fx" style="--dl:{(i % 3) * .06:.2f}s"><div class="pt-w {c}">{svg}</div><figcaption><b>{a}</b>{b}</figcaption></figure>' for i, (svg, a, b, c) in enumerate(tiles))
    return f'''<section class="sec pats" id="patterns" data-nav="الأنماط"><div class="wrap">
  <div data-r><p class="num fx">06</p><h2 class="fx">الأنماط والعناصر البصرية</h2>
  <p class="lead fx" style="--dl:.05s">ستة عناصر، كلها مأخوذة من الرمز: كتله الثلاث، وفواصله، وزاويته، ومركزه. عنصر واحد في كل تصميم.</p></div>
  <div class="pt-g" data-r>{cells}</div>
</div></section>'''


def sec_apps():
    style = [("t-style-site", "الموقع", "من الأعلى أو بخطوط عمودية مستقيمة، في ضوء النهار."),
             ("t-style-material", "المادة", "خرسانة، حديد، زجاج. قريبة وبلا ازدحام."),
             ("t-style-detail", "التفصيل", "مخطط أو وصلة أو يد تعمل. موضوع واحد في الصورة.")]
    sg = "".join(f'<figure class="fx" style="--dl:{i * .06:.2f}s"><div class="st-w"><svg viewBox="0 0 800 800" aria-label="{a}" role="img" style="isolation:isolate">{img(k, 0, 0, 800, 800)}</svg></div><figcaption><b>{a}</b>{b}</figcaption></figure>' for i, (k, a, b) in enumerate(style))
    posts = [(post_project("p1"), "مشروع"), (post_phase("p2"), "مراحل التنفيذ"), (post_plan("p3"), "المخططات"), (post_detail("p4"), "تفصيل هندسي"), (post_announce("p5"), "إعلان"), (post_statement("p6"), "رسالة")]
    pg = "".join(f'<figure class="fx" style="--dl:{i * .06:.2f}s">{svg}<figcaption>{a}</figcaption></figure>' for i, (svg, a) in enumerate(posts))
    stories = [(story_project("s1"), "مشروع"), (story_phase("s2"), "مراحل التنفيذ"), (story_announce("s3"), "إعلان")]
    stg = "".join(f'<figure class="fx" style="--dl:{i * .06:.2f}s">{svg}<figcaption>{a}</figcaption></figure>' for i, (svg, a) in enumerate(stories))
    feed = [post_project("f1"), post_statement("f2"), post_phase("f3"), post_detail("f4"), post_plan("f5"), post_site("f6"),
            post_announce("f7"), post_project("f8", "t-glass", "اسم المشروع", "تسليم المشروع"), post_logo("f9")]
    fg = "".join(feed)
    shots = "".join(photo(ph, "a" + ph["key"]) for ph in PHOTOS)
    return f'''<section class="sec apps" id="apps" data-nav="التطبيقات والبوستات"><div class="wrap">
  <div data-r><p class="num fx">07</p><h2 class="fx">التطبيقات والبوستات</h2>
  <p class="lead fx" style="--dl:.05s">الصور فوتوغرافية حقيقية والشعار مركّب عليها. العناوين وأسماء المشاريع أمثلة توضيحية، وليست مشاريع الشركة.</p></div>

  <h3 class="h3" data-r><span class="fx">أسلوب التصوير</span></h3>
  <div class="sty" data-r>{sg}</div>
  <p class="sty-n fx" data-r>كل الصور تمرّ بمعالجة واحدة: تشبّع أهدأ، وتباين أوضح قليلاً، ومسحة خفيفة من اللون الأساسي. بهذا تتوحّد صور التُقطت في مواقع وأوقات مختلفة.</p>

  <h3 class="h3" data-r><span class="fx">قوالب البوستات</span></h3>
  <p class="h3-s fx" data-r>ستة قوالب بمقاس 4:5، لكل نوع من المحتوى قالبه. الثابت بينها: الرمز في الزاوية نفسها، والخطّان، والألوان، وعنصر واحد من الرمز.</p>
  <div class="posts" data-r>{pg}</div>

  <h3 class="h3" data-r><span class="fx">قوالب الستوري</span></h3>
  <div class="stories" data-r>{stg}</div>

  <h3 class="h3" data-r><span class="fx">شكل الحساب</span></h3>
  <div class="feed-w" data-r>
    <div class="feed fx"><div class="fd-h"><span class="fd-av s-dark">{mark("s-dark", "", "m-small")}</span><div><b>الراية</b><em>مقاولات عامة واستشارات هندسية</em></div></div><div class="fd-g">{fg}</div></div>
    <ul class="chg">
      <li class="fx"><b>صورة ثم لون</b><span>تتناوب المنشورات المصوّرة مع لوحات اللون، فلا يتجاور قالبان متشابهان.</span></li>
      <li class="fx" style="--dl:.06s"><b>عنوان قصير</b><span>سطر أو سطران بخط العناوين، محاذيان لليمين دائماً.</span></li>
      <li class="fx" style="--dl:.12s"><b>الرمز صغيراً</b><span>في الزاوية العليا على الصور. الشعار الكامل للمنشورات التعريفية فقط.</span></li>
      <li class="fx" style="--dl:.18s"><b>بلا زخرفة</b><span>لا إطارات ولا أيقونات مضافة. الصورة والعنوان وعنصر واحد من الرمز.</span></li>
    </ul>
  </div>

  <h3 class="h3" data-r><span class="fx">على أرض الواقع</span></h3>
  <div class="shots" data-r>{shots}</div>
</div></section>'''


def sec_final():
    p = I.PAL["a"]
    sw = "".join(f'<span style="flex:{v};background:var(--{c})"></span>' for c, v in (("c1", 4), ("c1d", 2), ("c2", 2), ("c2d", 1), ("st", 1), ("bg", 2)))
    return f'''<section class="final" id="final" data-nav="العرض الختامي"><div class="wrap">
  <div data-r><p class="num fx">08</p><h2 class="fx">العلامة بعد التطوير</h2>
  <p class="lead fx" style="--dl:.05s">الرمز والاسم واللون والخط والنمط والصورة، في لوحة واحدة.</p></div>
  <div class="board-w"><div class="board" data-r>
    <div class="bd bd-logo fx"><div class="bd-pt" aria-hidden="true"><svg width="100%" height="100%"><rect width="100%" height="100%" fill="url(#pt-line-w)"/></svg></div>{use("stacked", "s-dark", "", "شعار الراية: التساند")}</div>
    <div class="bd bd-ph fx" style="--dl:.05s">{photo(BYKEY["facade"], "bfac", False)}</div>
    <div class="bd bd-wm fx" style="--dl:.1s">{use("wordmark")}</div>
    <div class="bd bd-pat fx" style="--dl:.15s"><svg width="100%" height="100%" aria-hidden="true"><rect width="100%" height="100%" fill="url(#pt-fill)"/></svg></div>
    <div class="bd bd-post fx" style="--dl:.2s">{post_project("b1")}</div>
    <div class="bd bd-story fx" style="--dl:.25s">{story_phase("b2")}</div>
    <div class="bd bd-ph fx" style="--dl:.3s">{photo(BYKEY["helmet"], "bhel", False)}</div>
    <div class="bd bd-seal fx" style="--dl:.35s">{use("seal", "s-mono")}</div>
    <div class="bd bd-sw fx" style="--dl:.4s">{sw}</div>
    <div class="bd bd-ph bd-car fx" style="--dl:.45s">{photo(BYKEY["car"], "bcar", False)}</div>
  </div></div>
</div></section>'''


def closing():
    four = (("01", "01-the-tie", "الرباط"), ("02", "02-balance", "الاتزان"), ("03", "03-round-city", "المدوّرة"), ("04", "04-the-mat", "الحصيرة"))
    if ARTIFACT:
        others = "".join(f'<span class="o"><img src="others/{n}.svg" alt="{name}" loading="lazy"><span>{name}</span></span>' for n, slug, name in four)
        back = '<p class="fx back" style="--dl:.15s">كلها باقية في العرض الكامل للهوية، كما عُرضت.</p>'
    else:
        others = "".join(f'<a href="../index.html#d{n}"><img src="../logos/{slug}/svg/alraya-{n}-symbol-pal-a.svg" alt="{name}" loading="lazy"><span>{name}</span></a>' for n, slug, name in four)
        back = '<p class="fx back" style="--dl:.15s"><a href="../index.html">العرض الكامل</a> · <a href="../index.html#previous">كل الاتجاهات السابقة</a></p>'
    return f'''<section class="close" id="close"><div class="wrap" data-r>
  <p class="fx">هذا اتجاه قيد التطوير والمراجعة، وليس هوية نهائية معتمدة.</p>
  <p class="fx sm" style="--dl:.1s">بعد المراجعة تُثبَّت لوحة الألوان، وتُجرَّب الطباعة، ويُكتب دليل الاستخدام الكامل.</p>
</div></section>
<section class="sec prev" id="previous" data-nav="اتجاهات سابقة"><div class="wrap" data-r>
  <p class="eyebrow fx">للمراجعة فقط</p><h2 class="fx h2s">الاتجاهات السابقة</h2>
  <p class="sub fx" style="--dl:.05s">الاتجاهات الأربعة الأخرى من الجولة نفسها، وكل ما عُرض قبلها، محفوظة كما هي في العرض الكامل.</p>
  <div class="oth fx" style="--dl:.1s">{others}</div>
  {back}
</div></section>'''


def footer():
    return '''<footer class="end"><div class="wrap">
  <p class="sig">تطوير الهوية البصرية — <b>عَدول</b> <span aria-hidden="true">|</span> <bdi dir="ltr">Adol</bdi></p>
  <p class="cred">الصور فوتوغرافية من Unsplash، والشعار مركّب عليها للتوضيح. ليست صوراً لمشاريع الشركة.</p>
</div></footer>'''


def nav():
    items = [("idea", "الفكرة"), ("drawing", "الرسم"), ("colors", "الألوان"), ("type", "الخطوط"), ("rules", "القواعد"), ("patterns", "الأنماط"), ("apps", "التطبيقات"), ("final", "الختام")]
    links = "".join(f'<a href="#{i}">{t}</a>' for i, t in items)
    return (f'<div class="tb"><a class="tb-b" href="#top"><svg viewBox="60 0 880 1000" aria-hidden="true"><use href="#m-small" width="1000" height="1000"/></svg>التساند</a>'
            f'<nav class="tb-l" id="tb-l" aria-label="أقسام الصفحة">{links}</nav>'
            f'<span class="tb-s">قيد المراجعة</span><button type="button" class="tb-m" aria-expanded="false" aria-controls="tb-l">الأقسام</button></div>')


def pal_css():
    out = ""
    for k, p in I.PAL.items():
        sel = ":root" if k == "a" else f':root[data-pal="{k}"]'
        out += f'{sel}{{--c1:{p["p"]};--c1d:{p["deep"]};--c2:{p["a"]};--c2d:{p["ad"]};--bg:{p["bg"]};--st:{p["stone"]};--ink:{p["ink"]}}}'
    return out


# ------------------------------------------------------------------ logo files
PNG_COLOR = {"pal-a": "color", "black": "black", "white": "white", "pal-a-on-dark": "for-dark"}
PNG_KINDS = ("stacked", "horizontal", "ar", "en", "symbol", "descriptor", "seal", "wordmark", "small")


def png_name(kind, scheme):
    return f"alraya-tasanud-{kind}-{PNG_COLOR[scheme]}.png"


def export():
    """SVG for every version and colour; PDF and PNG for the main ones; and, in logos/png/, a transparent
    PNG of every version (3000 px, with a clear margin of 8%) for download. PDF and PNG files are only
    rewritten when the drawing itself changed, so a rebuild leaves the repository clean."""
    out = os.path.join(OUT, "logos")
    png = os.path.join(out, "png")
    os.makedirs(png, exist_ok=True)
    sch = {"black": {"p": "#000000", "a": "#000000"}, "white": {"p": "#FFFFFF", "a": "#FFFFFF"}}
    for k, p in I.PAL.items():
        sch[f"pal-{k}"] = {"p": p["p"], "a": p["a"]}
        sch[f"pal-{k}-on-dark"] = {"p": "#FFFFFF", "a": p["ad"]}
    n = 0
    for kind in KINDS:
        layers = lorigin(LK[kind])
        w, h = lsize(layers)
        for s, cols in sch.items():
            groups = {}
            for path, role in layers:
                groups.setdefault(role, []).append(path)
            body = "".join(f'<g id="{"primary" if r == "p" else "accent"}">' + "".join(f'<path fill="{cols[r]}" d="{pd(q, 1)}"/>' for q in groups[r]) + "</g>" for r in ("p", "a") if r in groups)
            doc = (f'<?xml version="1.0" encoding="UTF-8"?>\n<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:.1f} {h:.1f}" width="{w:.0f}" height="{h:.0f}">'
                   f'<title>ALRAYA — Tasanud — {kind} — {s}</title>{body}</svg>\n')
            fn = os.path.join(out, f"alraya-tasanud-{kind.replace('_', '-')}-{s}")
            same = os.path.exists(fn + ".svg") and open(fn + ".svg").read() == doc
            if not same:
                open(fn + ".svg", "w").write(doc)
            if s in PNG_COLOR and kind in ("symbol", "small", "stacked", "horizontal", "seal") and not (same and os.path.exists(fn + ".pdf") and os.path.exists(fn + ".png")):
                cairosvg.svg2pdf(bytestring=doc.encode(), write_to=fn + ".pdf")
                cairosvg.svg2png(bytestring=doc.encode(), write_to=fn + ".png", output_width=2000 if w >= h else None, output_height=None if w >= h else 2000)
            if s in PNG_COLOR and kind in PNG_KINDS:
                dst = os.path.join(png, png_name(kind, s))
                if not (same and os.path.exists(dst)):
                    pad = 0.08 * max(w, h)
                    W, H2 = w + 2 * pad, h + 2 * pad
                    padded = doc.replace(f'viewBox="0 0 {w:.1f} {h:.1f}" width="{w:.0f}" height="{h:.0f}"', f'viewBox="{-pad:.1f} {-pad:.1f} {W:.1f} {H2:.1f}"')
                    cairosvg.svg2png(bytestring=padded.encode(), write_to=dst, output_width=3000 if W >= H2 else round(3000 * W / H2), output_height=3000 if H2 > W else round(3000 * H2 / W))
            n += 1
    return n


def build(preview=False):
    LK.update(I.lockups())
    spr = sprite()
    body = "".join([nav(), "<main>", hero(), sec_idea(), sec_drawing(), sec_colors(), sec_type(), sec_rules(), sec_patterns(), sec_apps(), sec_final(), closing(), "</main>", footer()])
    body = body.replace('href="logos/alraya-tasanud-small-black.svg"', 'href="logos/alraya-tasanud-small-black.svg"')
    sprite_svg = f'<svg width="0" height="0" style="position:absolute" aria-hidden="true" focusable="false"><defs>{spr}</defs></svg>'
    css = pal_css() + open(os.path.join(TOOLS, "site9.css"), encoding="utf-8").read()
    js = open(os.path.join(TOOLS, "site9.js"), encoding="utf-8").read()
    visible = re.sub(r"<[^>]+>", " ", body) + "ALRAYA·—–«»،؛؟0123456789px/×±%:.()@°SVG|✓تم النسخ مطبّقة طبّق على الصفحة كلها"
    head = ('<!DOCTYPE html><html lang="ar" dir="rtl"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><meta name="theme-color" content="#17362D">'
            '<meta name="robots" content="noindex">'
            '<title>الراية — التساند: تطوير الاتجاه</title>'
            '<meta name="description" content="تطوير الاتجاه 05 «التساند» من هوية الراية. قيد التطوير والمراجعة. تطوير الهوية البصرية: عَدول.">'
            f'<style>{font_css(set(visible))}{css}</style></head>')
    html = f'{head}<body>{sprite_svg}{body}<script>{js}</script></body></html>'
    os.makedirs(OUT, exist_ok=True)
    open(os.path.join(OUT, "index.html"), "w", encoding="utf-8").write(html)
    print(f"tasanud/index.html {len(html) / 1024:.0f} KB · {export()} logo files")
    if preview:
        def emb(m):
            f = os.path.join(ROOT, "assets", "photos", m.group(1))
            return 'href="data:image/jpeg;base64,' + base64.b64encode(open(f, "rb").read()).decode() + '"'
        one = re.sub(r'href="\.\./assets/photos/([^"]+)"', emb, html)
        def emb_svg(m):
            f = os.path.normpath(os.path.join(OUT, m.group(1)))
            return 'src="data:image/svg+xml;base64,' + base64.b64encode(open(f, "rb").read()).decode() + '"'
        one = re.sub(r'src="(\.\./logos/[^"]+\.svg)"', emb_svg, one)
        pv = os.path.join(ROOT, "preview")
        os.makedirs(pv, exist_ok=True)
        open(os.path.join(pv, "alraya-tasanud-preview.html"), "w", encoding="utf-8").write(one)
        print(f"preview/alraya-tasanud-preview.html {len(one) / 1024 / 1024:.1f} MB (self-contained)")


ART_CSS = """
/* private-page variant: complete at rest, content-sized opener, safe areas */
html{direction:rtl}
.wrap,.hero-in{padding-left:max(var(--g),env(safe-area-inset-left,0px));padding-right:max(var(--g),env(safe-area-inset-right,0px))}
.hero{min-height:0;padding-block:64px 60px}
.hero-cue{display:none}
.js .hero .hero-k,.js .hero h1,.js .hero .hero-s{opacity:1;transform:none;transition:none}
.js [data-r] .fx,.js [data-r].fx{opacity:1;transform:none;transition:none}
.js [data-r].in .fx,.js [data-r].in.fx{animation:rise .9s cubic-bezier(.2,.7,.2,1) both;animation-delay:var(--dl,0s)}
@keyframes rise{from{opacity:0;transform:translateY(18px)}to{opacity:1;transform:none}}
.js [data-r] .cons .ch{stroke-dashoffset:0}
.js [data-r] .cons .cl,.js [data-r] .cons .ct,.js [data-r] .cons .dm{opacity:1}
.js [data-r] .cons .cm{opacity:.14}
.tb{height:calc(52px + env(safe-area-inset-top,0px));padding-top:env(safe-area-inset-top,0px);padding-left:max(var(--g),env(safe-area-inset-left,0px));padding-right:max(var(--g),env(safe-area-inset-right,0px))}
.oth .o{background:#fff;border:1px solid var(--line);border-radius:6px;padding:18px 14px 12px;display:flex;flex-direction:column;align-items:center;gap:10px;font-size:14px;color:var(--ink)}
"""


def build_artifact():
    """The same page in the shape a private claude.ai page needs: content only (the host adds the
    document skeleton), photographs published beside it, no download or cross-page links."""
    global PH, ARTIFACT
    PH, ARTIFACT = "photos/", True
    LK.update(I.lockups())
    BLK.clear()
    spr = sprite()
    body = "".join([nav(), "<main>", hero(), sec_idea(), sec_drawing(), sec_colors(), sec_type(), sec_rules(), sec_patterns(), sec_apps(), sec_final(), closing(), "</main>", footer()])
    sprite_svg = f'<svg width="0" height="0" style="position:absolute" aria-hidden="true" focusable="false"><defs>{spr}</defs></svg>'
    css = pal_css() + open(os.path.join(TOOLS, "site9.css"), encoding="utf-8").read() + ART_CSS
    js = "document.documentElement.lang='ar';document.documentElement.dir='rtl';" + open(os.path.join(TOOLS, "site9.js"), encoding="utf-8").read()
    visible = re.sub(r"<[^>]+>", " ", body) + "ALRAYA·—–«»،؛؟0123456789px/×±%:.()@°SVG|✓تم النسخ مطبّقة طبّق على الصفحة كلها"
    page = ('<title>اتجاه التساند</title><meta name="claude:viewport-fit-sides" content="cover">'
            f'<style>{font_css(set(visible))}{css}</style>{sprite_svg}{body}<script>{js}</script>')
    out = os.path.join(ROOT, "preview", "artifact")
    os.makedirs(out, exist_ok=True)
    open(os.path.join(out, "tasanud.html"), "w", encoding="utf-8").write(page)
    photos = sorted(set(re.findall(r'href="photos/([^"]+)"', page)))
    PH, ARTIFACT = "../assets/photos/", False
    print(f"preview/artifact/tasanud.html {len(page) / 1024:.0f} KB · {len(photos)} photos beside it")
    return photos


if __name__ == "__main__":
    if "--artifact" in sys.argv:
        print(" ".join(build_artifact()))
    else:
        build("--preview" in sys.argv)
