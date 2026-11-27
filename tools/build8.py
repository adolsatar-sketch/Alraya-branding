"""Builds index.html — ALRAYA identity presentation (v8).

    python3 tools/build8.py

One long scroll: opening → (current logo: only with a real file) → what the
client's references have in common → the five new directions (mark, story,
versions, sizes, seven photographic applications) → three colour palettes →
social media system → comparison and choice → closing → earlier directions →
signature.

Colours are CSS variables, so the palette switch changes every logo, lockup
and application on the page at once. Logos on photographs are the same vector
symbols used everywhere else (assets/photos, see CREDITS.md).
"""
import math, os, re, sys
sys.path.insert(0, os.path.dirname(__file__))
import identity8 as I
import identity6 as I6
from vec import d as pd, bounds
from identity import lorigin, lsize
from build3 import font_css

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOLS = os.path.dirname(__file__)

D = [
    dict(n="01", name=I.NAMES["01"], min=24, mean="قطعة صغيرة تمسك حجرين",
         say="حجران يفصل بينهما خط دقيق، ومفتاح على شكل ذيل الحمامة يُثبَّت عبر الفاصل فيمسكهما معاً. الحجران هما التصميم والتنفيذ، والمفتاح هو ما يجمعهما في شركة واحدة."),
    dict(n="02", name=I.NAMES["02"], min=16, mean="كتلة يفتحها فراغ متدرّج",
         say="كتلة واحدة يُفتح فيها فراغ متدرّج: كل مدماك يتقدّم قليلاً فوق الذي تحته، حتى يلتقي الجانبان تحت حجر واحد يُقفل الفتحة. الثبات هنا يأتي من توازن الكتلة نفسها."),
    dict(n="03", name=I.NAMES["03"], min=24, mean="مدينة رُسمت قبل أن تُبنى",
         say="سوران وأربعة أبواب ومركز: مخطط مدينة رُسم كاملاً قبل وضع أول حجر، على طريقة بغداد المدوّرة. العلامة عن التخطيط الذي يسبق التنفيذ، وهي ختم جاهز بشكلها."),
    dict(n="04", name=I.NAMES["04"], min=24, mean="اتجاهان يتشابكان قطعة واحدة",
         say="قضبان في اتجاهين، يمرّ كل واحد فوق جاره ثم تحته، فتصير قطعة واحدة مثل الأساس الحصيري الذي يحمل المبنى كله. اللونان هما عملا الشركة: الاستشارة والتنفيذ."),
    dict(n="05", name=I.NAMES["05"], min=16, mean="ثلاث كتل، كل واحدة تسند الأخرى",
         say="ثلاث كتل متساوية، كل واحدة ترتكز على التي بعدها حول مركز مفتوح؛ لا تقوم واحدة منها وحدها. هي أطراف كل مشروع: صاحب العمل والاستشاري والمقاول."),
]
LK, DIMS = {}, {}
FILL = {"p": "var(--p)", "a": "var(--a)"}
KINDS = ("symbol", "stacked", "ar", "en", "horizontal", "descriptor", "seal")

# photographs: file size, label, layout class, and where the logo sits (photo pixels)
#   logo = kind, centre x, centre y, width, rotate°, skewY°, scheme class, blend, opacity
PHOTOS = [
    dict(key="facade", size=(1240, 930), label="واجهة المبنى", cls="full", shadow=True,
         logo=("stacked", 842, 486, 268, 0, 20.8, "s-full", "normal", 1)),
    dict(key="board", size=(1400, 1050), label="بلبورد", matrix="matrix(.508 -.19 0 .55 370 320)",
         logo=("descriptor", 500, 470, 760, 0, 0, "s-full", "multiply", .93)),
    dict(key="helmet", size=(1400, 1050), label="خوذة الموقع",
         logo=("symbol", 668, 540, 232, -5, 0, "s-full", "multiply", .88)),
    dict(key="car", size=(1200, 510), view=(0, 0, 1132, 510), label="سيارة الشركة", cls="wide",
         logo=("horizontal", 676, 224, 150, 0, -3.8, "s-full", "multiply", .9)),
    dict(key="letter", size=(1400, 1050), label="الأوراق الرسمية", cls="third",
         logo=("horizontal", 905, 205, 230, 0, 0, "s-full", "multiply", .94),
         extra='<rect x="400" y="282" width="605" height="2.2" fill="var(--c2)" opacity=".8"/>'),
    dict(key="stampcard", size=(1000, 750), label="الختم", cls="third",
         logo=("seal", 501, 374, 318, -7, 0, "s-mono", "multiply", .8)),
    dict(key="folder", size=(1200, 900), label="ملف المخططات", cls="third",
         logo=("stacked", 596, 428, 214, 2, 0, "s-mono", "multiply", .9)),
]

PREV7 = [(n, I6.NAMES[n], slug) for n, slug in (("01", "01-steel-joint"), ("02", "02-frame"), ("03", "03-upright"), ("04", "04-portal"), ("05", "05-survey-point"))]
PREV5 = [("01", "01-ta-ring", "حلقة التاء", "horizontal"), ("02", "02-nameplate", "اللوحة", "horizontal"), ("03", "03-ra", "را", "horizontal"),
         ("04", "04-six-by-six", "ستة بستة", "horizontal"), ("05", "05-assembled-ra", "التركيب", "horizontal"),
         ("06", "06-seal", "ختم الراية", "circular"), ("07", "07-ascent", "الصعود", "horizontal")]
OLDER = [("v3-03", "الفراغ الحامل"), ("v3-05", "نقطة التحول"), ("v3-01", "العقدة"), ("v3-06", "ختم الألف والتاء"),
         ("v2-01", "الشبكة الكوفية"), ("v2-03", "الطيّة"), ("v2-04", "الزاوية"), ("v2-05", "التعاشق"), ("v1-06", "نقطة الإسناد")]


def lum(h):
    r, g, b = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    f = lambda c: c / 12.92 if c <= .03928 else ((c + .055) / 1.055) ** 2.4
    return .2126 * f(r) + .7152 * f(g) + .0722 * f(b)


def contrast(a, b):
    la, lb = sorted((lum(a), lum(b)), reverse=True)
    return (la + .05) / (lb + .05)


def paths(layers, nd=0):
    return "".join(f'<path fill="{FILL[r]}" d="{pd(p, nd)}"/>' for p, r in layers)


def sprite():
    out = []
    for x in D:
        n = x["n"]
        for kind in KINDS:
            layers = lorigin(LK[n][kind])
            w, h = lsize(layers)
            out.append(f'<symbol id="L-{n}-{kind}" viewBox="0 0 {w:.0f} {h:.0f}">{paths(layers)}</symbol>')
            DIMS[f"{n}-{kind}"] = (w, h)
    return "".join(out)


def use(n, kind, sch="s-full", cls="", label="", sw=False):
    w, h = DIMS[f"{n}-{kind}"]
    lab = f' role="img" aria-label="{label}"' if label else ' aria-hidden="true"'
    swa = f' class="sw" data-kind="{kind}"' if sw else ""
    return f'<svg class="{(cls + " " + sch).strip()}" viewBox="0 0 {w:.0f} {h:.0f}"{lab}><use{swa} href="#L-{n}-{kind}" width="{w:.0f}" height="{h:.0f}"/></svg>'


# ------------------------------------------------------------------ assembly
def reveal(n, uid, sch="s-full", label=""):
    """The mark in the order it is assembled (identity8.parts). The markup
    rests in its final state; site8.js plays the assembly once when the mark
    comes into view."""
    ps = I.parts(n)
    x0, y0, x1, y1 = bounds(*[p for p, _, _ in ps])
    pad = 30
    bx, by, bw, bh = x0 - pad, y0 - pad, x1 - x0 + 2 * pad, y1 - y0 + 2 * pad
    box = f"{bx:.0f} {by:.0f} {bw:.0f} {bh:.0f}"
    full = f'x="{bx:.0f}" y="{by:.0f}" width="{bw:.0f}" height="{bh:.0f}"'
    defs, body = "", ""
    for i, (p, role, an) in enumerate(ps):
        g = f'<path fill="{FILL[role]}" d="{pd(p, 0)}"/>'
        kind, s, e = an[0], an[1], an[2]
        t = f'data-t="{s:.2f} {e:.2f}"'
        if kind == "slide":
            dx, dy = an[3], an[4]
            if len(an) > 5:
                a = math.radians(an[5])
                dx, dy = dx * math.cos(a) - dy * math.sin(a), dx * math.sin(a) + dy * math.cos(a)
            body += f'<g data-an="slide" {t} data-v="{dx:.0f} {dy:.0f}">{g}</g>'
        elif kind == "set":
            cx0, cy0, cx1, cy1 = bounds(p)
            body += f'<g data-an="set" {t} data-v="{an[3]}" data-c="{(cx0 + cx1) / 2:.0f} {(cy0 + cy1) / 2:.0f}">{g}</g>'
        elif kind == "wipe":
            defs += f'<clipPath id="c{uid}{i}"><rect data-an="wipe" {t} data-m="{an[3]}" data-box="{box}" {full}/></clipPath>'
            body += f'<g clip-path="url(#c{uid}{i})">{g}</g>'
        elif kind == "draw":
            _, cx, cy, r, w = an[3]
            gd = f"M{cx},{cy - r} A{r},{r} 0 1 0 {cx},{cy + r} A{r},{r} 0 1 0 {cx},{cy - r}"
            defs += (f'<mask id="m{uid}{i}" maskUnits="userSpaceOnUse" {full}>'
                     f'<path data-an="draw" {t} d="{gd}" fill="none" stroke="#fff" stroke-width="{w}" pathLength="1" stroke-dasharray="1.02 1.02" stroke-dashoffset="0"/></mask>')
            body += f'<g mask="url(#m{uid}{i})">{g}</g>'
    lab = f' role="img" aria-label="{label}"' if label else ' aria-hidden="true"'
    return f'<svg class="rv {sch}" data-rv viewBox="{box}"{lab}><defs>{defs}</defs>{body}</svg>'


# ------------------------------------------------------------------ photographs
def photo(n, ph, uid):
    """A photograph with the direction's vector logo placed on it."""
    W, H = ph["size"]
    kind, cx, cy, w, rot, skew, sch, blend, op = ph["logo"]
    lw, lh = DIMS[f"{n}-{kind}"]
    if kind == "symbol":                       # fit the mark in a w × w box
        k = w / max(lw, lh)
        w, h = lw * k, lh * k
    else:
        h = w * lh / lw
    tf = (ph.get("matrix", "") + f" translate({cx} {cy})" + (f" rotate({rot})" if rot else "") + (f" skewY({skew})" if skew else "")).strip()
    defs = flt = ""
    if ph.get("shadow"):
        defs = f'<defs><filter id="sh{uid}" x="-20%" y="-20%" width="140%" height="140%"><feDropShadow dx="5" dy="6" stdDeviation="3" flood-color="#000" flood-opacity=".32"/></filter></defs>'
        flt = f' filter="url(#sh{uid})"'
    logo = (f'<g class="{sch}" transform="{tf}" style="mix-blend-mode:{blend}" opacity="{op}"{flt}>'
            f'<use href="#L-{n}-{kind}" x="{-w / 2:.1f}" y="{-h / 2:.1f}" width="{w:.1f}" height="{h:.1f}"/></g>')
    extra = f'<g style="mix-blend-mode:multiply">{ph["extra"]}</g>' if ph.get("extra") else ""
    vx, vy, vw, vh = ph.get("view", (0, 0, W, H))
    cls = ("shot " + ph.get("cls", "")).strip()
    return (f'<figure class="{cls}"><div class="shot-w"><svg viewBox="{vx} {vy} {vw} {vh}" preserveAspectRatio="xMidYMid slice" role="img" aria-label="تصور تطبيقي: {ph["label"]}" style="isolation:isolate">'
            f'{defs}<image href="assets/photos/{ph["key"]}.jpg" width="{W}" height="{H}"/>{extra}{logo}</svg></div>'
            f'<figcaption><b>تصور تطبيقي</b> · {ph["label"]}</figcaption></figure>')


# ------------------------------------------------------------------ sections
def opening():
    return '''<header class="op" id="top" data-nav="البداية">
  <svg class="op-lines" viewBox="0 0 1600 900" preserveAspectRatio="xMidYMid slice" aria-hidden="true">
    <path class="ln l1" pathLength="1" d="M0 640 H1600"/><path class="ln l2" pathLength="1" d="M420 900 V0"/>
    <path class="ln l3" pathLength="1" d="M1180 900 V0"/><path class="ln l4" pathLength="1" d="M0 260 H1600"/>
    <rect class="pt p1" x="412" y="632" width="16" height="16"/><rect class="pt p2" x="1172" y="632" width="16" height="16"/>
    <rect class="pt p3" x="412" y="252" width="16" height="16"/><rect class="pt p4" x="1172" y="252" width="16" height="16"/>
  </svg>
  <div class="op-in">
    <p class="op-k">الراية · مقاولات عامة واستشارات هندسية</p>
    <h1>تطوير هوية الراية</h1>
    <p class="op-s">خمسة اتجاهات جديدة للشعار والهوية، للمراجعة والاختيار.</p>
  </div>
  <a class="op-cue" href="#start" aria-label="ابدأ العرض"><i></i></a>
</header>'''


def current_logo():
    """The company's current logo and the reasons for development — only
    with a real file. Returns (html, src)."""
    src = None
    for ext in ("svg", "png", "jpg", "jpeg", "webp"):
        if os.path.exists(os.path.join(ROOT, "assets", f"current-logo.{ext}")):
            src = f"assets/current-logo.{ext}"
            break
    if not src:
        return "", None
    notes_f = os.path.join(ROOT, "assets", "current-logo-notes.txt")
    notes = [l.strip() for l in open(notes_f, encoding="utf-8") if l.strip()] if os.path.exists(notes_f) else []
    sf = os.path.join(ROOT, "assets", "current-logo-source.txt")
    cap = f'<figcaption>{open(sf, encoding="utf-8").read().strip()}</figcaption>' if os.path.exists(sf) else ""
    out = f'''<section class="sec cur" id="current" data-nav="الشعار الحالي"><div class="wrap" data-r>
  <p class="eyebrow fx">الشعار الحالي</p><h2 class="fx">من أين تبدأ الهوية</h2>
  <figure class="cur-f fx"><img src="{src}" alt="الشعار الحالي لشركة الراية" decoding="async">{cap}</figure>
</div></section>'''
    if notes:
        li = "".join(f'<li class="fx" style="--dl:{i * .06:.2f}s">{t}</li>' for i, t in enumerate(notes))
        out += f'''<section class="sec why" id="why" data-nav="سبب التطوير"><div class="wrap" data-r>
  <p class="eyebrow fx">سبب التطوير</p><h2 class="fx">ما الذي يحتاجه الشعار ليصير أوضح</h2><ul class="notes">{li}</ul>
</div></section>'''
    return out, src


def start():
    cards = [("رمز مستقل", "يُعرف وحده، ولا يحتاج حرفاً من الاسم ولا رسماً مباشراً لمبنى."),
             ("كتلة واضحة", "مساحات مصمتة وحدود حادّة، تُقرأ من بعيد وعلى لوحة مبنى."),
             ("لونان فقط", "لون أساسي ولون مكمّل، والشعار يعمل بالأسود والأبيض أيضاً."),
             ("اسم متوازن", "«الراية» وALRAYA تحت الرمز بعرض واحد.")]
    li = "".join(f'<li class="fx" style="--dl:{i * .07:.2f}s"><b>{a}</b><span>{b}</span></li>' for i, (a, b) in enumerate(cards))
    return f'''<section class="sec start" id="start" data-nav="نقطة البداية"><div class="wrap" data-r>
  <p class="eyebrow fx">نقطة البداية</p>
  <h2 class="fx">ما الذي يجمع الشعارات التي أعجبتكم</h2>
  <p class="sub fx" style="--dl:.05s">درسنا الشعارات المرجعية لنفهم الذوق، لا لننسخها. وجدنا فيها أربعة أشياء مشتركة، وبنينا عليها خمسة رموز أصلية.</p>
  <ul class="pr4">{li}</ul>
</div></section>'''


def intro(src):
    marks = "".join(f'<a href="#d{x["n"]}" style="--i:{i}" aria-label="{x["name"]}">{use(x["n"], "symbol", "s-dark")}<span>{x["name"]}</span></a>' for i, x in enumerate(D))
    old = f'<img class="in-old" src="{src}" alt="" aria-hidden="true">' if src else ""
    head = "من الشعار الحالي إلى خمسة اتجاهات" if src else "خمسة اتجاهات، كل واحد من فكرة إنشائية واحدة"
    return f'''<section class="intro" id="intro" data-nav="الاتجاهات"><div class="wrap" data-r>
  {old}
  <h2 class="fx">{head}</h2>
  <p class="in-s fx" style="--dl:.08s">الرموز لا تعتمد على حروف الاسم. كل اتجاه معروض وحده: الرمز، ثم قصته، ثم نسخه وتطبيقاته.</p>
  <div class="in-g">{marks}</div>
</div></section>'''


def direction(i, x):
    n = x["n"]
    shots = "".join(photo(n, ph, f"{n}{ph['key']}") for ph in PHOTOS)
    base = f"logos/{I.SLUGS[n]}/svg/alraya-{n}"
    sizes = "".join(f'<span style="--s:{s}px">{use(n, "symbol")}<i dir="ltr">{s}</i></span>' for s in (16, 24, 32, 48))
    dev = ('<a class="dev" href="tasanud/" data-r><span class="fx"><b>هذا الاتجاه قيد التطوير</b>'
           'صفحة كاملة: الرسم المصقول، الألوان، الخطوط، القواعد، الأنماط، والبوستات.<i>افتح صفحة التساند</i></span></a>') if n == "05" else ""
    return f'''<section class="dir" id="d{n}" data-nav="{n} · {x["name"]}">
  <div class="stage" data-r>
    <p class="st-n fx" dir="ltr">{n}<i> / 05</i></p>
    <div class="st-art">{reveal(n, "d" + n, "s-full", x["name"])}</div>
    <h2 class="fx">{x["name"]}</h2>
    <p class="st-m fx" style="--dl:.06s">{x["mean"]}</p>
  </div>
  <div class="wrap">
    <p class="story fx" data-r>{x["say"]}</p>
    <div class="lk" data-r>
      <figure class="lk-a fx"><div class="pn">{use(n, "stacked", "s-full", "", "الراية — " + x["name"])}</div><figcaption>الرمز مع «الراية» وALRAYA</figcaption></figure>
      <figure class="fx" style="--dl:.05s"><div class="pn">{use(n, "ar")}</div><figcaption>عربي</figcaption></figure>
      <figure class="fx" style="--dl:.1s"><div class="pn">{use(n, "en")}</div><figcaption>إنكليزي</figcaption></figure>
      <figure class="fx" style="--dl:.15s"><div class="pn">{use(n, "horizontal")}</div><figcaption>أفقي</figcaption></figure>
      <figure class="fx" style="--dl:.2s"><div class="pn">{use(n, "stacked", "s-black")}</div><figcaption>لون واحد</figcaption></figure>
      <figure class="fx" style="--dl:.25s"><div class="pn pn-d">{use(n, "stacked", "s-dark")}</div><figcaption>على الداكن</figcaption></figure>
      <figure class="fx" style="--dl:.3s"><div class="pn">{use(n, "seal", "s-mono")}</div><figcaption>الختم</figcaption></figure>
    </div>
    <div class="sz fx" data-r>
      <div class="sz-a"><span class="av s-dark">{use(n, "symbol", "s-dark")}</span><span class="av av-l">{use(n, "symbol")}</span><em>صورة حساب</em></div>
      <div class="sz-r">{sizes}</div>
      <p>بالمقاس الفعلي على الشاشة. أصغر مقاس بقي واضحاً في الاختبار: <bdi dir="ltr">{x["min"]}px</bdi></p>
    </div>
    <div class="shots" data-r>{shots}</div>
    {dev}
    <p class="dl" data-r><span class="fx">ملفات SVG: <a href="{base}-symbol-pal-a.svg" download>الرمز</a> · <a href="{base}-stacked-pal-a.svg" download>مع الاسم</a> · <a href="{base}-horizontal-pal-a.svg" download>أفقي</a> · <a href="{base}-seal-black.svg" download>الختم</a> · <a href="{base}-stacked-black.svg" download>لون واحد</a></span></p>
  </div>
</section>'''


def palettes():
    cards = ""
    for i, (k, p) in enumerate(I.PAL.items()):
        cr = contrast(p["a"], p["bg"])
        st = f'--c1:{p["p"]};--c2:{p["a"]};--c2d:{p["ad"]};--bg:{p["bg"]}'
        row = "".join(use(x["n"], "symbol") for x in D)
        rowd = "".join(use(x["n"], "symbol", "s-dark") for x in D)
        cards += f'''<article class="pc fx" style="--dl:{i * .07:.2f}s;{st}" data-pal="{k}">
      <h3>{p["name"]}</h3>
      <div class="sw3"><span style="background:{p["p"]}"><i dir="ltr">{p["p"]}</i></span><span style="background:{p["a"]}"><i dir="ltr">{p["a"]}</i></span><span class="lt" style="background:{p["bg"]}"><i dir="ltr">{p["bg"]}</i></span></div>
      <div class="pc-l">{row}</div>
      <div class="pc-d">{rowd}</div>
      <div class="pc-k">{use("02", "stacked")}</div>
      <p class="pc-c">تباين اللون المكمّل مع الأرضية الفاتحة: <bdi dir="ltr">{cr:.1f} : 1</bdi></p>
      <button type="button" class="pc-b" aria-pressed="false">طبّق على العرض كله</button>
    </article>'''
    return f'''<section class="sec pal" id="colors" data-nav="الألوان"><div class="wrap" data-r>
  <p class="eyebrow fx">الألوان</p>
  <h2 class="fx">ثلاث لوحات ألوان، مجرّبة على الرموز نفسها</h2>
  <p class="sub fx" style="--dl:.05s">ألوان مسطّحة بلا تدرّج ولا لمعة معدنية، فتُطبع كما هي على الورق واللوحات. اضغط «طبّق» فيتغيّر لون كل الشعارات والتطبيقات في العرض.</p>
  <div class="pc-g">{cards}</div>
  <p class="pal-n fx">نرشّح البدء بالأولى: النحاسي هو الأوضح على الأرضية الفاتحة بين الألوان المكمّلة الثلاثة، ويبقى واضحاً على الداكن. الاختيار لكم.</p>
</div></section>'''


def social():
    chips = "".join(f'<button type="button" class="chip{" on" if x["n"] == "01" else ""}" data-k="{x["n"]}" aria-pressed="{"true" if x["n"] == "01" else "false"}"><i dir="ltr">{x["n"]}</i>{x["name"]}</button>' for x in D)
    n = "01"

    def ph(key, tag, title):
        return (f'<div class="po po-ph" style="background-image:url(assets/photos/soc-{key}.jpg)"><span class="po-m">{use(n, "symbol", "s-white", "", "", True)}</span>'
                f'<div class="po-b"><em>{tag}</em><b>{title}</b></div></div>')
    tiles = [
        ph("frame", "مشروع", "اسم المشروع"),
        f'<div class="po po-dk">{use(n, "symbol", "s-dark", "po-big", "", True)}</div>',
        ph("team", "من الموقع", "متابعة التنفيذ"),
        f'<div class="po po-lt"><em>خدماتنا</em><b>مقاولات عامة</b><b>استشارات هندسية</b>{use(n, "symbol", "s-full", "po-c", "", True)}</div>',
        ph("rebar", "تقدّم العمل", "تسليح الأساس"),
        f'<div class="po po-ac"><em>إعلان</em><b>عنوان قصير<br>في سطرين</b>{use(n, "symbol", "s-white", "po-c", "", True)}</div>',
        ph("crane", "تقدّم العمل", "مرحلة الهيكل"),
        f'<div class="po po-lt po-lg">{use(n, "stacked", "s-full", "po-st", "", True)}</div>',
        ph("glass", "مشروع", "تسليم المشروع"),
    ]
    rules = [("ثلاثة أنواع فقط", "صورة مشروع بشريط عنوان، لقطة من الموقع، ولوحة لون مسطّح للإعلان أو الخدمة."),
             ("إيقاع ثابت", "صورة ثم لون ثم صورة، فيبدو الحساب مرتّباً من أول نظرة."),
             ("عنوان قصير", "سطر أو سطران بالخط نفسه والمكان نفسه، والرمز صغير في الزاوية."),
             ("صور واضحة", "صورة واحدة قوية لكل منشور، بلا تجميع صور ولا مؤثرات.")]
    li = "".join(f'<li class="fx" style="--dl:{i * .06:.2f}s"><b>{a}</b><span>{b}</span></li>' for i, (a, b) in enumerate(rules))
    return f'''<section class="sec soc" id="social" data-nav="السوشيال ميديا"><div class="wrap">
  <div data-r><p class="eyebrow fx">السوشيال ميديا</p>
  <h2 class="fx">حساب متناسق من أول نظرة</h2>
  <p class="sub fx" style="--dl:.05s">نموذج لشكل الحساب بالاتجاه واللون المختارين. الصور والعناوين أمثلة توضيحية، وليست مشاريع الشركة.</p></div>
  <div class="switch" role="group" aria-label="اختيار الاتجاه">{chips}</div>
  <div class="soc-g" data-r>
    <div class="feed fx" id="feed">
      <div class="fd-h"><span class="fd-av s-dark">{use(n, "symbol", "s-dark", "", "", True)}</span><div><b>الراية</b><em>مقاولات عامة واستشارات هندسية</em></div></div>
      <div class="fd-g">{"".join(tiles)}</div>
    </div>
    <ul class="soc-r">{li}</ul>
  </div>
</div></section>'''


def compare():
    cards = ""
    for i, x in enumerate(D):
        n = x["n"]
        cards += f'''<article class="cc fx" style="--dl:{i * .05:.2f}s" data-pick="{n}" data-name="{x["name"]}">
      <a class="cc-a" href="#d{n}" aria-label="عرض {x["name"]}"><span class="cc-n" dir="ltr">{n}</span>{use(n, "symbol", "s-full", "cc-s")}</a>
      <h3>{x["name"]}</h3>
      <p>{x["mean"]}</p>
      <p class="cc-u">أصغر مقاس واضح: <bdi dir="ltr">{x["min"]}px</bdi></p>
      <button type="button" class="cc-b" aria-pressed="false">أفضّل هذا الاتجاه</button>
    </article>'''
    return f'''<section class="sec cmp" id="compare" data-nav="المقارنة والاختيار"><div class="wrap" data-r>
  <p class="eyebrow fx">المقارنة والاختيار</p>
  <h2 class="fx">الاتجاهات الخمسة جنباً إلى جنب</h2>
  <p class="sub fx" style="--dl:.05s">بالحجم نفسه والترتيب نفسه. اختر الاتجاه الأقرب لك، وهو ما سيُستكمل تطويره.</p>
  <div class="cc-g">{cards}</div>
  <div class="pick" aria-live="polite" hidden><p>اختيارك: <b class="pick-n"></b></p>
    <button type="button" class="pick-c">نسخ الاختيار</button><button type="button" class="pick-x">إلغاء</button></div>
</div></section>'''


def closing():
    return '''<section class="close" id="close" data-nav="الخاتمة"><div class="wrap" data-r>
  <p class="fx">هذه اتجاهات مقترحة للنقاش والاختيار، وليست هوية معتمدة.</p>
  <p class="fx" style="--dl:.1s">بعد اختيار اتجاه واحد ولوحة ألوان واحدة، تُستكمل نسخه وتطبيقاته ودليل استخدامه.</p>
</div></section>'''


def previous():
    def cell(src, name, i):
        return (f'<figure class="pv fx" style="--dl:{(i % 4) * .04:.2f}s"><div class="pv-w"><img src="{src}" alt="{name}" loading="lazy" decoding="async"></div>'
                f'<figcaption><b>{name}</b><a href="{src}" download>SVG</a></figcaption></figure>')
    a = "".join(cell(f"v7/logos/{slug}/svg/alraya-{n}-horizontal-full.svg", name, i) for i, (n, name, slug) in enumerate(PREV7))
    b = "".join(cell(f"v5/logos/{slug}/svg/alraya-{n}-{kind}-full.svg", name, i) for i, (n, slug, name, kind) in enumerate(PREV5))
    c = "".join(cell(f"extras/alraya-option-{eid}.svg", name, i) for i, (eid, name) in enumerate(OLDER))
    arch = " · ".join(f'<a href="v{k}/">العرض {lab}</a>' for k, lab in ((7, "السابع"), (6, "السادس"), (5, "الخامس"), (4, "الرابع"), (3, "الثالث"), (2, "الثاني"), (1, "الأول")))
    return f'''<section class="sec prev" id="previous" data-nav="اتجاهات سابقة"><div class="wrap">
  <div data-r><p class="eyebrow fx">للمراجعة فقط</p>
  <h2 class="fx">اتجاهات سابقة</h2>
  <p class="sub fx" style="--dl:.05s">خيارات عُرضت في الجولات السابقة من هذا العمل، كما كانت وبألوانها وقتها. ليست ضمن الاتجاهات الخمسة الجديدة.</p></div>
  <h3 class="pv-h">الجولة السابقة</h3>
  <div class="pv-g" data-r>{a}</div>
  <h3 class="pv-h">الجولة التي قبلها</h3>
  <div class="pv-g" data-r>{b}</div>
  <h3 class="pv-h">من جولات أقدم</h3>
  <div class="pv-g" data-r>{c}</div>
  <p class="pv-arch">العروض السابقة كاملة: {arch}</p>
</div></section>'''


def footer():
    return '''<footer class="end" id="end"><div class="wrap">
  <p class="sig">تطوير الهوية البصرية — <b>عَدول</b> <span aria-hidden="true">|</span> <bdi dir="ltr">Adol</bdi></p>
  <p class="cred">صور التطبيقات والمنشورات فوتوغرافية من Unsplash، والشعار مركّب عليها للتوضيح. ليست صوراً لمشاريع الشركة.</p>
</div></footer>'''


def nav(has_current):
    items = [("top", "البداية")]
    if has_current:
        items += [("current", "الشعار الحالي")]
    items += [("start", "نقطة البداية"), ("intro", "الاتجاهات")] + [(f"d{x['n']}", f"{x['n']} · {x['name']}") for x in D] + \
             [("colors", "الألوان"), ("social", "السوشيال ميديا"), ("compare", "المقارنة والاختيار"), ("previous", "اتجاهات سابقة")]
    dots = "".join(f'<a href="#{i}"><i></i><span>{t}</span></a>' for i, t in items)
    links = "".join(f'<a href="#{i}">{t}</a>' for i, t in items)
    return (f'<nav class="dots" aria-label="أقسام العرض">{dots}</nav>'
            f'<div class="tb"><a class="tb-b" href="#top">الراية</a><span class="tb-c">البداية</span>'
            f'<button type="button" class="tb-m" aria-expanded="false" aria-controls="tb-l">الأقسام</button>'
            f'<nav class="tb-l" id="tb-l" aria-label="أقسام العرض">{links}</nav></div>')


def pal_css():
    out = ""
    for k, p in I.PAL.items():
        sel = ":root" if k == "a" else f':root[data-pal="{k}"]'
        out += f'{sel}{{--c1:{p["p"]};--c2:{p["a"]};--c2d:{p["ad"]};--bg:{p["bg"]}}}'
    return out


def build():
    for x in D:
        LK[x["n"]] = I.lockups(x["n"])
    spr = sprite()
    cur, src = current_logo()
    body = "".join([nav(bool(cur)), "<main>", opening(), cur, start(), intro(src),
                    "".join(direction(i, x) for i, x in enumerate(D)), palettes(), social(), compare(), closing(), previous(), "</main>", footer()])
    sprite_svg = f'<svg width="0" height="0" style="position:absolute" aria-hidden="true" focusable="false"><defs>{spr}</defs></svg>'
    css = pal_css() + open(os.path.join(TOOLS, "site8.css"), encoding="utf-8").read()
    js = open(os.path.join(TOOLS, "site8.js"), encoding="utf-8").read()
    visible = re.sub(r"<[^>]+>", " ", body) + "ALRAYA·—–«»،؛؟0123456789px/×±%:.()@°SVG|✓تم النسخ اختياري مطبّقة"
    html = ('<!DOCTYPE html><html lang="ar" dir="rtl"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><meta name="theme-color" content="#1E3B32">'
            '<title>تطوير هوية الراية — خمسة اتجاهات جديدة</title>'
            '<meta name="description" content="خمسة اتجاهات جديدة مقترحة لشعار وهوية الراية للمقاولات العامة والاستشارات الهندسية. تطوير الهوية البصرية: عَدول.">'
            f'<style>{font_css(set(visible))}{css}</style></head><body>{sprite_svg}{body}<script>{js}</script></body></html>')
    open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8").write(html)
    print(f"index.html {len(html) / 1024:.0f} KB")


if __name__ == "__main__":
    build()
