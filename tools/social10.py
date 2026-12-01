"""Instagram kit for ALRAYA — direction «التساند», palette "green & matte gold".

    python3 tools/social10.py        # writes preview/instagram/ (PNG files, overview, zip)

Contents
  · profile picture                1080 × 1080
  · highlight covers (3)           1080 × 1920   منو إحنه · خدماتنا · تواصل معنا
  · highlight stories (6)          1080 × 1920
  · carousel 1 «هوية جديدة» (6)    1080 × 1350
  · carousel 2 «خدماتنا» (5)       1080 × 1350
  · carousel 3 «قبل أن تبني» (6)   1080 × 1350

Facts used: the company's name and activity, that it is Iraqi, and its Instagram
handle. Nothing else is assumed. Phone, WhatsApp and address are added to the
contact story only when they are filled in CONTACT below. The phone number and
the address are given by the client and appear on every frame.

Photographs: material and drawing close-ups from Unsplash (free licence), used as
texture. None of them shows a person or a building presented as the company's work.

Rendered with Chromium (Playwright) so Arabic is shaped by the browser from the
brand typefaces: Markazi Text (headings), IBM Plex Sans Arabic (text), Marcellus (Latin).
"""
import math, os, re, subprocess, sys, zipfile
sys.path.insert(0, os.path.dirname(__file__))
import identity9 as I
from build9 import font_css
from vec import d as pd, bounds, move
from identity import lorigin, lsize

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "preview", "instagram")
SRC = os.path.join(OUT, "_src")

P = I.PAL["b"]
OLIVE = P["p"]         # white-mark variant on the brand green (#1D3A2F); white on it: 12.4:1
HANDLE = "alrayarealestate.iq"
CONTACT = {      # given by the client; an empty line is left out
    "phone": "07836637174",
    "whatsapp": "",
    "address": "بغداد – الحارثية",
}


def phone_fmt(n):
    """07836637174 → 0783 663 7174 (same digits, grouped to be read at a glance)."""
    return f"{n[:4]} {n[4:7]} {n[7:]}" if len(n) == 11 else n


PHONE = phone_fmt(CONTACT["phone"])

LK = I.lockups()
BLK = [pd(b, 1) for b in I.blocks()]
MARK = "".join(BLK)
BB = [bounds(b) for b in I.blocks()]


# ------------------------------------------------------------------ vector pieces
def lockup(kind, p, a, cls="", style=""):
    lay = lorigin(LK[kind])
    w, h = lsize(lay)
    body = "".join(f'<path fill="{p if r == "p" else a}" d="{pd(q, 1)}"/>' for q, r in lay)
    return f'<svg class="{cls}" style="{style}" viewBox="0 0 {w:.1f} {h:.1f}" aria-hidden="true">{body}</svg>'


def mark(color, cls="", style=""):
    return f'<svg class="{cls}" style="{style}" viewBox="67 0 866 1000" aria-hidden="true"><path fill="{color}" d="{MARK}"/></svg>'


def blocks_exploded(colors, k=46, nums=None, num_color="#fff"):
    """The three masses drawn apart along their own direction, optionally numbered."""
    g = ""
    for i, b in enumerate(BLK):
        x0, y0, x1, y1 = BB[i]
        cx, cy = (x0 + x1) / 2 - 500, (y0 + y1) / 2 - 500
        L = math.hypot(cx, cy)
        dx, dy = cx / L * k, cy / L * k
        g += f'<g transform="translate({dx:.1f} {dy:.1f})"><path fill="{colors[i]}" d="{b}"/></g>'
        if nums:
            lx, ly = ((250, 330), (742, 250), (560, 790))[i]
            g += (f'<text x="{lx + dx:.0f}" y="{ly + dy + 28:.0f}" text-anchor="middle" font-family="RayaAr" font-weight="500" font-size="96" fill="{num_color}">{i + 1}</text>')
    return g


def block_icon(i, color, size):
    x0, y0, x1, y1 = BB[i]
    return (f'<svg class="bi" style="width:{size}px;height:{size}px" viewBox="40 -20 920 1040" aria-hidden="true">'
            f'<path fill="color-mix(in srgb,{color} 22%,transparent)" d="{MARK}"/><path fill="{color}" d="{BLK[i]}"/></svg>')


def pattern(uid, color, scale=.2, width=3.0, opacity=.12):
    w, h, pos = I.tess_tile()
    lines = "".join(f'<path d="{MARK}" transform="translate({x - 500:.1f} {y - 500:.1f})"/>' for x, y in pos)
    return (f'<svg class="pt" style="opacity:{opacity}" aria-hidden="true"><defs><pattern id="pt{uid}" patternUnits="userSpaceOnUse" width="{w:.1f}" height="{h:.1f}" '
            f'patternTransform="scale({scale})"><g fill="none" stroke="{color}" stroke-width="{width / scale:.1f}">{lines}</g></pattern></defs>'
            f'<rect width="100%" height="100%" fill="url(#pt{uid})"/></svg>')


def block_photo(i, img, uid, pos="xMidYMid", cls="bp"):
    """A photograph framed by one of the three masses."""
    x0, y0, x1, y1 = BB[i]
    return (f'<svg class="{cls}" viewBox="{x0:.1f} {y0:.1f} {x1 - x0:.1f} {y1 - y0:.1f}" aria-hidden="true">'
            f'<defs><clipPath id="cp{uid}"><path d="{BLK[i]}"/></clipPath></defs><g clip-path="url(#cp{uid})">'
            f'<image href="{img}.jpg" x="{x0:.1f}" y="{y0:.1f}" width="{x1 - x0:.1f}" height="{y1 - y0:.1f}" preserveAspectRatio="{pos} slice" class="phf"/>'
            f'<rect x="{x0:.1f}" y="{y0:.1f}" width="{x1 - x0:.1f}" height="{y1 - y0:.1f}" fill="{P["p"]}" opacity=".16" style="mix-blend-mode:multiply"/></g></svg>')


def tri(color, size=22, cls="tri"):
    return f'<i class="{cls}" style="border-right-color:{color};border-width:{size / 2:.0f}px {size * .866:.0f}px {size / 2:.0f}px 0"></i>'


# ------------------------------------------------------------------ frame parts
def head(label, n=None, total=None):
    num = f'<span class="n" dir="ltr">{n:02d} / {total:02d}</span>' if n else ""
    if n == 1:      # the first slide of a carousel also says there is more to see
        num = f'<span class="nw"><span class="sw">اسحب للمزيد<i></i></span>{num}</span>'
    return f'<div class="hd"><span class="lb">{tri("currentColor", 20)}{label}</span>{num}</div>'


def contact_line(dark):
    sep = tri(P["ad"] if dark else P["a"], 14)
    return f'<span class="ctl"><span>{CONTACT["address"]}</span>{sep}<span class="tel" dir="ltr">{PHONE}</span></span>'


def contact_card():
    """For the closing slides: address and phone, large, with the account under them."""
    return (f'<div class="ccd"><p><em>العنوان</em><b>{CONTACT["address"]}</b></p>'
            f'<p><em>للتواصل</em><b dir="ltr">{PHONE}</b></p><p class="hdl-s" dir="ltr">@{HANDLE}</p></div>')


def foot(dark, swipe=False):
    c = P["ad"] if dark else P["p"]
    return f'<div class="ft"><span class="mm">{mark(c)}<b>الراية</b></span>{contact_line(dark)}</div>'


def frame(fid, out, body, kind="p", dark=False, extra=""):
    cls = {"p": "f", "s": "f st", "q": "f sq"}[kind] + (" dk" if dark else "") + (" " + extra if extra else "")
    return f'<section class="{cls}" id="{fid}" data-out="{out}">{body}</section>'


def items(rows, dark=False):
    c = P["ad"] if dark else P["a"]
    return '<ul class="li">' + "".join(f'<li>{tri(c, 20)}<span>{r}</span></li>' for r in rows) + "</ul>"


CONSULT = ["الدراسات والتصاميم الهندسية", "الإشراف الهندسي على التنفيذ", "جداول الكميات وتقدير الكلفة", "الاستشارة الفنية قبل البدء"]
CONTRACT = ["تنفيذ الأبنية السكنية والتجارية", "الأعمال الإنشائية والهيكل", "أعمال التشطيب", "إدارة التنفيذ حتى التسليم"]
STEPS = [("الدراسة", "نفهم الموقع والمتطلبات والميزانية."), ("التصميم", "مخططات كاملة قبل أي حفر."),
         ("التنفيذ", "عمل في الموقع بإشراف هندسي."), ("التسليم", "مشروع مطابق لمخططاته.")]
THREE = ["الاستشارة الهندسية", "التنفيذ", "صاحب المشروع"]


# ------------------------------------------------------------------ profile + highlight covers
def profile(fg=P["ad"], out="01-profile-picture.png", fid="pp", extra=""):
    return frame(fid, out, f'<div class="pp">{mark(fg)}</div>', "q", True, extra)


def covers(fg=P["ad"], folder="02-highlight-covers", uid="hc", extra=""):
    who = mark(fg)
    svc = f'<svg viewBox="-20 -40 1040 1080" aria-hidden="true">{blocks_exploded([fg] * 3, 52)}</svg>'
    con = (f'<svg viewBox="40 -30 920 1060" aria-hidden="true"><path fill="none" stroke="{fg}" stroke-width="30" stroke-linejoin="miter" d="{MARK}"/>'
           f'<polygon points="413.4,350 413.4,650 673.2,500" fill="{fg}"/></svg>')
    out = ""
    for k, (name, icon) in enumerate((("who-we-are", who), ("services", svc), ("contact", con))):
        out += frame(f"{uid}{k + 1}", f"{folder}/{name}.png", f'<div class="hc">{icon}</div>', "s", True, extra)
    return out


def olive_set():
    """White mark on the brand green: profile picture and the three highlight covers."""
    return (profile("#fff", "07-white-on-green/profile-picture.png", "op", "ol")
            + covers("#fff", "07-white-on-green/highlight-covers", "oc", "ol"))


# ------------------------------------------------------------------ stories
def stories():
    S = []
    # 1 who we are
    S.append(frame("s1", "03-highlight-stories/01-who-we-are.png", f'''
      {pattern("s1", P["ad"], .22, 2.4, .10)}
      {head("منو إحنه")}
      <div class="s-c">
        {mark(P["ad"], "s1m")}
        <h1 class="h1 big">الراية</h1>
        <p class="sub">للمقاولات العامة والاستشارات الهندسية</p>
        <span class="rule"></span>
        <p class="lead">شركة عراقية تصمّم المشروع وتنفّذه، وترافق صاحبه من الفكرة إلى التسليم.</p>
      </div>
      {foot(True)}''', "s", True))
    # 2 three parties
    rows = "".join(f'<li>{block_icon(i, P["p"], 92)}<b>{t}</b></li>' for i, t in enumerate(THREE))
    S.append(frame("s2", "03-highlight-stories/02-one-system.png", f'''
      {head("منو إحنه")}
      <div class="s-c s2">
        <svg class="exp" viewBox="-20 -40 1040 1080" aria-hidden="true">{blocks_exploded([P["p"]] * 3, 40, True, P["ad"])}</svg>
        <h2 class="h1">ثلاثة أطراف،<br>مشروع واحد</h2>
        <ul class="three">{rows}</ul>
        <p class="lead">كل طرف يسند الآخر، ولا يكتمل المشروع إلا بهم معاً. هذا معنى شعارنا.</p>
      </div>
      {foot(False)}''', "s"))
    # 3 consultancy
    S.append(frame("s3", "03-highlight-stories/03-engineering-consultancy.png", f'''
      <div class="ph-top"><img class="phf" src="drawing.jpg" alt="" style="object-position:60% 40%"><i class="tint"></i><span class="slant"></span></div>
      {head("خدماتنا")}
      <div class="s-c s3">
        <p class="eb">01</p>
        <h2 class="h1">الاستشارات<br>الهندسية</h2>
        {items(CONSULT)}
      </div>
      {foot(False)}''', "s", extra="light-head"))
    # 4 contracting
    S.append(frame("s4", "03-highlight-stories/04-general-contracting.png", f'''
      <div class="ph-top"><img class="phf" src="concrete.jpg" alt="" style="object-position:50% 35%"><i class="tint"></i><span class="slant"></span></div>
      {head("خدماتنا")}
      <div class="s-c s3">
        <p class="eb">02</p>
        <h2 class="h1">المقاولات<br>العامة</h2>
        {items(CONTRACT, True)}
      </div>
      {foot(True)}''', "s", True, "light-head"))
    # 5 how we work
    st = "".join(f'<li><span class="sn" dir="ltr">{i + 1:02d}</span><div><b>{a}</b><span>{b}</span></div></li>' for i, (a, b) in enumerate(STEPS))
    S.append(frame("s5", "03-highlight-stories/05-how-we-work.png", f'''
      {head("خدماتنا")}
      <div class="s-c s5">
        <h2 class="h1">كيف نشتغل</h2>
        <p class="lead">أربع مراحل، بترتيب واحد في كل مشروع.</p>
        <ol class="steps">{st}</ol>
      </div>
      {foot(False)}''', "s"))
    # 6 contact
    rows = [("انستغرام", f'<span dir="ltr">@{HANDLE}</span>'), ("الرسائل", "راسلنا على الخاص")]
    if CONTACT["phone"]:
        rows.insert(0, ("للتواصل", f'<span dir="ltr">{PHONE}</span>'))
    if CONTACT["whatsapp"]:
        rows.append(("واتساب", f'<span dir="ltr">{phone_fmt(CONTACT["whatsapp"])}</span>'))
    rows.append(("العنوان", CONTACT["address"] or "العراق"))
    rr = "".join(f'<li><em>{a}</em><b>{b}</b></li>' for a, b in rows)
    S.append(frame("s6", "03-highlight-stories/06-contact.png", f'''
      {pattern("s6", P["ad"], .22, 2.4, .10)}
      {head("تواصل معنا")}
      <div class="s-c s6">
        <h2 class="h1 big">تواصل<br>معنا</h2>
        <p class="lead">عندك مشروع أو سؤال هندسي؟ نسعد بسماعك.</p>
        <ul class="ct">{rr}</ul>
        {lockup("horizontal", "#fff", P["ad"], "s6l")}
      </div>''', "s", True))
    return "".join(S)


# ------------------------------------------------------------------ carousel 1: a new identity
def carousel1():
    T, C = 6, []
    C.append(frame("a1", "04-carousel-1-new-identity/01.png", f'''
      {pattern("a1", P["ad"], .2, 2.4, .09)}
      {head("هوية جديدة", 1, T)}
      <div class="c-c a1">
        {mark(P["ad"], "a1m")}
        <h1 class="h1">الراية<br>بهوية جديدة</h1>
        <p class="sub">مقاولات عامة واستشارات هندسية</p>
      </div>
      {foot(True, True)}''', "p", True))
    C.append(frame("a2", "04-carousel-1-new-identity/02.png", f'''
      <svg class="cut" viewBox="67 0 866 1000" aria-hidden="true"><path fill="{P["stone"]}" d="{MARK}"/></svg>
      {head("هوية جديدة", 2, T)}
      <div class="c-c a2">
        <h2 class="h1">الشركة نفسها،<br>والالتزام نفسه،<br><span class="gold">بشكل أوضح.</span></h2>
        <p class="lead">طوّرنا هويتنا البصرية لتعبّر عن عملنا كما هو: تصميم دقيق، وتنفيذ متين، وشراكة مع صاحب المشروع.</p>
      </div>
      {foot(False)}'''))
    C.append(frame("a3", "04-carousel-1-new-identity/03.png", f'''
      {head("الشعار", 3, T)}
      <div class="c-c a3">
        <svg class="exp" viewBox="-20 -40 1040 1080" aria-hidden="true">{blocks_exploded([P["p"]] * 3, 54, True, P["ad"])}</svg>
        <h2 class="h1">ثلاث كتل متساوية</h2>
        <p class="lead">تلتقي حول مركز مفتوح، وكل كتلة ترتكز على التي بعدها. لا تقوم واحدة منها وحدها.</p>
      </div>
      {foot(False)}'''))
    rows = "".join(f'<li>{block_icon(i, P["ad"], 96)}<b>{t}</b></li>' for i, t in enumerate(THREE))
    C.append(frame("a4", "04-carousel-1-new-identity/04.png", f'''
      {head("المعنى", 4, T)}
      <div class="c-c a4">
        <h2 class="h1">ثلاثة أطراف،<br>مشروع واحد</h2>
        <ul class="three">{rows}</ul>
        <p class="lead">كل طرف يسند الآخر، والمشروع يكتمل بهم معاً.</p>
      </div>
      {foot(True)}''', "p", True))
    sw = "".join(f'<div class="cs" style="background:{c};color:{t}"><b>{n}</b><span dir="ltr">{c}</span></div>'
                 for c, n, t in ((P["p"], "أخضر داكن", "#fff"), (P["a"], "ذهبي مطفأ", "#fff"), (P["bg"], "عاجي", P["ink"])))
    C.append(frame("a5", "04-carousel-1-new-identity/05.png", f'''
      {head("الألوان", 5, T)}
      <div class="c-c a5">
        <div class="cols">{sw}</div>
        <h2 class="h1">ألوان هادئة وثابتة</h2>
        <p class="lead">أخضر داكن وذهبي مطفأ وعاجي، بلا لمعة ولا تدرّج. تُطبع كما هي على الورق واللوحات.</p>
      </div>
      {foot(False)}'''))
    C.append(frame("a6", "04-carousel-1-new-identity/06.png", f'''
      {pattern("a6", P["ad"], .2, 2.4, .09)}
      {head("تابعونا", 6, T)}
      <div class="c-c a6">
        {lockup("stacked", "#fff", P["ad"], "a6l")}
        <p class="lead">تابعونا لمشاريعنا وأخبارنا.</p>
        {contact_card()}
      </div>''', "p", True))
    return "".join(C)


# ------------------------------------------------------------------ carousel 2: services
def carousel2():
    T, C = 5, []
    C.append(frame("b1", "05-carousel-2-services/01.png", f'''
      <div class="ph-full"><img class="phf" src="desk.jpg" alt="" style="object-position:40% 50%"><i class="tint"></i></div>
      <div class="panel"></div>
      {head("خدماتنا", 1, T)}
      <div class="c-c b1">
        <h1 class="h1">من الفكرة<br>إلى التسليم</h1>
        <p class="sub">استشارات هندسية ومقاولات عامة</p>
      </div>
      {foot(True, True)}''', "p", True, "light-head"))
    C.append(frame("b2", "05-carousel-2-services/02.png", f'''
      {head("خدماتنا", 2, T)}
      <div class="c-c bx">
        {block_photo(0, "drawing", "b2", "xMidYMid", "bp bp0")}
        <div class="bt"><p class="eb">01</p><h2 class="h1">الاستشارات<br>الهندسية</h2>{items(CONSULT)}</div>
      </div>
      {foot(False)}'''))
    C.append(frame("b3", "05-carousel-2-services/03.png", f'''
      {head("خدماتنا", 3, T)}
      <div class="c-c bx">
        {block_photo(0, "concrete", "b3", "xMidYMid", "bp bp0")}
        <div class="bt"><p class="eb">02</p><h2 class="h1">المقاولات<br>العامة</h2>{items(CONTRACT, True)}</div>
      </div>
      {foot(True)}''', "p", True))
    st = "".join(f'<li><span class="sn" dir="ltr">{i + 1:02d}</span><div><b>{a}</b><span>{b}</span></div></li>' for i, (a, b) in enumerate(STEPS))
    C.append(frame("b4", "05-carousel-2-services/04.png", f'''
      {head("كيف نشتغل", 4, T)}
      <div class="c-c b4">
        <h2 class="h1">أربع مراحل</h2>
        <ol class="steps sm">{st}</ol>
      </div>
      {foot(False)}'''))
    C.append(frame("b5", "05-carousel-2-services/05.png", f'''
      {pattern("b5", P["ad"], .2, 2.4, .09)}
      {head("تواصل معنا", 5, T)}
      <div class="c-c b5">
        {mark(P["ad"], "b5m")}
        <h2 class="h1">عندك مشروع؟</h2>
        <p class="lead">اتصل بنا أو راسلنا على الخاص لنتحدث عنه.</p>
        {contact_card()}
      </div>''', "p", True))
    return "".join(C)


# ------------------------------------------------------------------ carousel 3: before you build
TIPS = [("فحص التربة", "تقرير فحص التربة يحدد نوع الأساس وعمقه. تجاوزه قد يكلّف أكثر بكثير لاحقاً."),
        ("المخططات وإجازة البناء", "المخططات المعمارية والإنشائية والكهربائية والصحية جاهزة، وإجازة البناء صادرة، قبل أي حفر."),
        ("جدول كميات وميزانية", "جدول كميات واضح يحدد الكلفة الحقيقية، ويقلّل المفاجآت أثناء التنفيذ."),
        ("إشراف هندسي", "مهندس مشرف يطابق التنفيذ مع المخططات في كل مرحلة، من الأساس إلى التسليم.")]


def carousel3():
    T, C = 6, []
    C.append(frame("c1", "06-carousel-3-before-you-build/01.png", f'''
      <div class="ph-side"><img class="phf" src="plans.jpg" alt="" style="object-position:50% 50%"><i class="tint"></i></div>
      {head("نصائح هندسية", 1, T)}
      <div class="c-c c1">
        <p class="bignum" dir="ltr">4</p>
        <h1 class="h1">خطوات<br>قبل أن تبدأ<br>البناء</h1>
      </div>
      {foot(False, True)}''', extra="c1f"))
    for i, (t, b) in enumerate(TIPS):
        prog = "".join(f'<i class="{"on" if j == i else ("done" if j < i else "")}"></i>' for j in range(4))
        C.append(frame(f"c{i + 2}", f"06-carousel-3-before-you-build/{i + 2:02d}.png", f'''
          {head("قبل أن تبني", i + 2, T)}
          <div class="c-c tip">
            <p class="tn" dir="ltr">{i + 1:02d}</p>
            <h2 class="h1">{t}</h2>
            <p class="lead">{b}</p>
            <div class="prog">{prog}</div>
          </div>
          {foot(False)}'''))
    C.append(frame("c6", "06-carousel-3-before-you-build/06.png", f'''
      {pattern("c6", P["ad"], .2, 2.4, .09)}
      {head("الراية", 6, T)}
      <div class="c-c c6">
        <h2 class="h1">نرافقك في<br>الخطوات الأربع</h2>
        <p class="lead">الاستشارة والتصميم والتنفيذ والإشراف، عند فريق واحد.</p>
        {contact_card()}
        {lockup("horizontal", "#fff", P["ad"], "c6l")}
      </div>''', "p", True))
    return "".join(C)


# ------------------------------------------------------------------ overview (profile mock)
def overview():
    hl = "".join(f'<figure><span><img src="../02-highlight-covers/{n}.png" alt=""></span><figcaption>{t}</figcaption></figure>'
                 for n, t in (("who-we-are", "منو إحنه"), ("services", "خدماتنا"), ("contact", "تواصل معنا")))
    grid = "".join(f'<span><img src="../{p}" alt=""></span>' for p in ("06-carousel-3-before-you-build/01.png", "05-carousel-2-services/01.png", "04-carousel-1-new-identity/01.png"))
    return frame("ov", "overview.png", f'''
      <div class="ov-h">
        <span class="ov-av"><img src="../01-profile-picture.png" alt=""></span>
        <div class="ov-n"><b dir="ltr">{HANDLE}</b><strong>الراية</strong><span>مقاولات عامة واستشارات هندسية</span><span>{CONTACT["address"]}</span><span dir="ltr" style="text-align:right">{PHONE}</span></div>
      </div>
      <div class="ov-hl">{hl}</div>
      <div class="ov-g">{grid}</div>
      <p class="ov-c">معاينة تقريبية لشكل الحساب: الصورة الشخصية، والهايلايت، وأغلفة الكاروسيلات الثلاثة.</p>''', "p", False, "ov")


CSS = f"""
:root{{--g:{P["p"]};--gd:{P["deep"]};--au:{P["a"]};--al:{P["ad"]};--iv:{P["bg"]};--st:{P["stone"]};--ink:{P["ink"]}}}
*{{box-sizing:border-box;margin:0;padding:0}}
body{{background:#777;direction:rtl;width:1080px;-webkit-font-smoothing:antialiased}}
section.f+section.f{{margin-top:40px}}
img,svg{{display:block}}
ul,ol{{list-style:none}}
.f{{position:relative;flex:none;width:1080px;height:1350px;overflow:hidden;background:var(--iv);color:var(--ink);font-family:PlexAr,sans-serif}}
.f.st{{height:1920px}}.f.sq{{height:1080px}}
.dk{{background:var(--g);color:#fff}}
.dk.ol{{background:{OLIVE}}}
.pt{{position:absolute;inset:0;width:100%;height:100%}}
.phf{{filter:saturate(.6) contrast(1.06)}}
.tint{{position:absolute;inset:0;background:var(--g);opacity:.16;mix-blend-mode:multiply}}

/* header / footer */
.hd{{position:absolute;top:84px;right:90px;left:90px;z-index:3;display:flex;justify-content:space-between;align-items:center;font-size:28px;font-weight:600;color:var(--au)}}
.st .hd{{top:250px}}
.dk .hd{{color:var(--al)}}
.light-head .hd{{color:#fff}}
.hd .lb{{display:flex;align-items:center;gap:16px}}
.tri{{display:inline-block;width:0;height:0;border-style:solid;border-color:transparent;flex:none}}
.hd .n{{font-family:RayaAr;font-weight:500;font-size:32px;letter-spacing:.06em;opacity:.9}}
.ft{{position:absolute;bottom:80px;right:90px;left:90px;z-index:3;display:flex;justify-content:space-between;align-items:center;color:var(--g)}}
.st .ft{{bottom:330px}}
.dk .ft{{color:#fff}}
.mm{{display:flex;align-items:center;gap:14px}}
.mm svg{{width:40px;height:46px}}
.mm b{{font-family:RayaAr;font-size:44px;line-height:1;font-weight:700}}
.ctl{{display:flex;align-items:center;gap:16px;font-size:27px;font-weight:500}}
.ctl .tel{{letter-spacing:.03em}}
.ctl .tri{{transform:translateY(1px)}}
.nw{{display:flex;align-items:center;gap:26px}}
.hd .sw{{font-size:26px;font-weight:500}}
.ccd{{display:grid;gap:0;width:100%;max-width:820px;border-top:2px solid rgba(255,255,255,.18);text-align:right}}
.ccd p{{display:flex;justify-content:space-between;align-items:baseline;gap:30px;padding:22px 0;border-bottom:2px solid rgba(255,255,255,.18)}}
.ccd em{{font-style:normal;font-size:28px;font-weight:500;color:var(--al)}}
.ccd b{{font-size:40px;font-weight:500;color:#fff;letter-spacing:.02em}}
.ccd .hdl-s{{justify-content:center;border-bottom:0;padding-top:20px;font-size:28px;color:var(--al)}}
.sw{{display:flex;align-items:center;gap:16px;font-size:27px;font-weight:500;opacity:.9}}
.sw i{{display:block;width:70px;height:2px;background:currentColor;opacity:.7}}

/* type */
.h1{{font-family:RayaAr;font-weight:700;font-size:116px;line-height:1.14;color:var(--g);text-wrap:balance}}
.h1.big{{font-size:160px;line-height:1.05}}
.dk .h1{{color:#fff}}
.lead{{font-size:38px;line-height:1.72;font-weight:400;color:color-mix(in srgb,var(--ink) 84%,var(--iv))}}
.dk .lead{{color:rgba(255,255,255,.86)}}
.sub{{font-size:36px;font-weight:500;color:var(--au)}}
.dk .sub{{color:var(--al)}}
.gold{{color:var(--au)}}
.eb{{font-family:RayaAr;font-weight:500;font-size:40px;letter-spacing:.08em;color:var(--au);direction:ltr;text-align:right}}
.dk .eb{{color:var(--al)}}
.rule{{display:block;width:120px;height:4px;background:var(--al)}}
.hdl-b{{font-size:36px;font-weight:500;color:var(--al);letter-spacing:.02em}}

/* lists */
.li{{display:grid;gap:22px}}
.li li{{display:flex;align-items:baseline;gap:22px;font-size:38px;font-weight:500;line-height:1.45;color:var(--g)}}
.dk .li li{{color:#fff}}
.li .tri{{transform:translateY(-4px)}}
.three{{display:grid;gap:26px}}
.three li{{display:flex;align-items:center;gap:26px}}
.three b{{font-family:RayaAr;font-size:56px;font-weight:700;line-height:1.15;color:var(--g)}}
.dk .three b{{color:#fff}}
.steps{{display:grid;gap:0;border-top:2px solid color-mix(in srgb,var(--g) 18%,transparent)}}
.steps li{{display:flex;align-items:center;gap:34px;padding:34px 0;border-bottom:2px solid color-mix(in srgb,var(--g) 18%,transparent)}}
.steps .sn{{font-family:RayaAr;font-weight:500;font-size:92px;line-height:1;color:var(--au);width:130px;flex:none;text-align:left}}
.steps b{{display:block;font-family:RayaAr;font-size:60px;font-weight:700;line-height:1.15;color:var(--g)}}
.steps div span{{font-size:34px;line-height:1.55;color:color-mix(in srgb,var(--ink) 80%,var(--iv))}}
.steps.sm li{{padding:26px 0}}
.steps.sm .sn{{font-size:80px}}
.steps.sm b{{font-size:54px}}

/* profile + covers */
.pp{{position:absolute;inset:0;display:grid;place-items:center}}
.pp svg{{width:47%;height:auto}}
.hc{{position:absolute;inset:0;display:grid;place-items:center}}
.hc svg{{width:400px;height:400px}}

/* stories */
.s-c{{position:absolute;top:400px;right:90px;left:90px;bottom:450px;display:flex;flex-direction:column;justify-content:center;gap:34px}}
.s1m{{width:330px;height:auto;margin-bottom:24px}}
.s2 .exp{{width:440px;height:auto;align-self:center;margin-bottom:10px}}
.s2{{gap:40px}}
.ph-top{{position:absolute;top:0;left:0;right:0;height:820px}}
.ph-top img{{width:100%;height:100%;object-fit:cover}}
.ph-top::after{{content:"";position:absolute;inset:0;background:linear-gradient(rgba(0,0,0,.34),transparent 38%)}}
.slant{{position:absolute;left:0;right:0;bottom:-1px;height:240px;background:var(--iv);clip-path:polygon(0 100%,0 70%,138.6px 0,100% 0,100% 100%)}}
.dk .slant{{background:var(--g)}}
.s3{{top:760px;bottom:420px;justify-content:flex-start;gap:30px}}
.s5{{gap:30px}}
.s5 .steps{{margin-top:20px}}
.s6{{gap:40px}}
.ct{{display:grid;gap:0;border-top:2px solid rgba(255,255,255,.18);margin-top:10px}}
.ct li{{display:flex;justify-content:space-between;align-items:baseline;gap:30px;padding:30px 0;border-bottom:2px solid rgba(255,255,255,.18)}}
.ct em{{font-style:normal;font-size:30px;color:var(--al);font-weight:500}}
.ct b{{font-size:40px;font-weight:500}}
.s6l{{width:470px;height:auto;margin-top:46px}}

/* carousels */
.c-c{{position:absolute;top:200px;right:90px;left:90px;bottom:190px;display:flex;flex-direction:column;justify-content:center;gap:34px}}
.a1{{align-items:center;text-align:center;gap:30px}}
.a1m{{width:360px;height:auto;margin-bottom:28px}}
.a1 .h1{{font-size:124px}}
.cut{{position:absolute;width:880px;height:auto;left:-300px;bottom:-330px;opacity:.55}}
.a2{{justify-content:flex-start;padding-top:70px;gap:44px}}
.a2 .h1{{font-size:122px}}
.a2 .lead{{max-width:860px}}
.a3 .exp{{width:520px;height:auto;align-self:center;margin-bottom:16px}}
.a4{{gap:48px}}
.a5 .cols{{display:grid;grid-template-columns:2fr 1.2fr 1fr;height:420px;border-radius:6px;overflow:hidden;border:2px solid var(--st);margin-bottom:22px}}
.cs{{display:flex;flex-direction:column;justify-content:flex-end;padding:26px 24px}}
.cs b{{font-size:32px;font-weight:600}}
.cs span{{font-family:RayaLa;font-size:24px;letter-spacing:.1em;opacity:.85}}
.a6{{align-items:center;text-align:center;gap:36px}}
.a6l{{width:360px;height:auto;margin-bottom:6px}}
.a6{{gap:26px}}
.ph-full{{position:absolute;inset:0}}
.ph-full img{{width:100%;height:100%;object-fit:cover}}
.ph-full::after{{content:"";position:absolute;inset:0;background:linear-gradient(rgba(0,0,0,.36),transparent 30%)}}
.panel{{position:absolute;left:0;right:0;bottom:0;height:600px;background:var(--g);clip-path:polygon(0 100%,0 28%,0 28%,100% 0,100% 100%)}}
.panel{{clip-path:polygon(0 100%,0 23.1%,0 23.1%,240px 0,100% 0,100% 100%)}}
.b1{{top:auto;bottom:200px;justify-content:flex-end;gap:22px}}
.b1 .h1{{font-size:120px}}
.bx{{flex-direction:row;align-items:center;gap:56px;top:190px;bottom:180px}}
.bp{{flex:none;width:330px;height:auto}}
.bt{{flex:1;min-width:0;display:flex;flex-direction:column;gap:26px}}
.bt .h1{{font-size:96px}}
.bx .li li{{font-size:34px}}
.b4{{gap:24px}}
.b4 .h1{{font-size:104px}}
.b5{{align-items:center;text-align:center;gap:30px}}
.b5m{{width:200px;height:auto;margin-bottom:10px}}
.ph-side{{position:absolute;top:0;bottom:0;left:0;width:430px}}
.ph-side img{{width:100%;height:100%;object-fit:cover}}
.ph-side::after{{content:"";position:absolute;top:0;bottom:0;right:-1px;width:260px;background:var(--iv);clip-path:polygon(100% 0,100% 100%,0 100%,0 100%)}}
.ph-side::after{{clip-path:none;width:0}}
.c1{{right:90px;left:520px;justify-content:center;gap:0}}
.bignum{{font-family:RayaAr;font-weight:500;font-size:440px;line-height:.9;color:var(--au);text-align:right}}
.c1 .h1{{font-size:96px;line-height:1.18}}
.tip{{justify-content:flex-start;padding-top:40px;gap:30px}}
.tn{{font-family:RayaAr;font-weight:500;font-size:250px;line-height:.9;color:var(--au);text-align:right}}
.tip .h1{{font-size:104px}}
.tip .lead{{font-size:40px;max-width:880px}}
.prog{{display:flex;gap:16px;margin-top:auto}}
.prog i{{display:block;width:60px;height:6px;background:var(--st)}}
.prog i.done{{background:color-mix(in srgb,var(--g) 50%,var(--iv))}}
.prog i.on{{background:var(--au);width:120px}}
.c6{{gap:34px}}
.c1f .ft .ctl{{background:var(--g);color:#fff;padding:12px 20px;margin-left:-20px;border-radius:3px}}
.c1f .hd .n,.c1f .hd .sw{{color:#fff;opacity:1;text-shadow:0 1px 8px rgba(0,0,0,.55)}}
.ph-side .tint+i{{display:none}}
.c1f .ph-side::before{{content:"";position:absolute;inset:0;z-index:1;background:linear-gradient(rgba(0,0,0,.42),transparent 20%,transparent 76%,rgba(0,0,0,.5))}}
.c6l{{width:380px;height:auto;margin-top:26px}}

/* overview */
.ov{{height:1500px;background:#fff;padding:70px 60px;color:#111}}
.ov-h{{display:flex;align-items:center;gap:44px}}
.ov-av{{width:230px;height:230px;border-radius:50%;overflow:hidden;flex:none;box-shadow:0 0 0 3px #fff,0 0 0 5px #ddd}}
.ov-av img{{width:100%;height:100%}}
.ov-n{{display:flex;flex-direction:column;gap:6px;font-size:30px;line-height:1.4}}
.ov-n b{{font-size:36px;font-weight:600}}
.ov-n strong{{font-size:32px;font-weight:600}}
.ov-n span{{color:#333}}
.ov-hl{{display:flex;gap:46px;margin:56px 10px 50px}}
.ov-hl figure{{display:flex;flex-direction:column;align-items:center;gap:14px;font-size:26px}}
.ov-hl span{{width:150px;height:150px;border-radius:50%;overflow:hidden;box-shadow:0 0 0 3px #fff,0 0 0 5px #ccc}}
.ov-hl img{{width:100%;height:100%;object-fit:cover}}
.ov-g{{display:grid;grid-template-columns:repeat(3,1fr);gap:4px;margin:0 -60px}}
.ov-g span{{aspect-ratio:3/4;overflow:hidden}}
.ov-g img{{width:100%;height:100%;object-fit:cover}}
.ov-c{{margin-top:34px;font-size:24px;color:#666}}
"""


def render():
    body = profile() + covers() + olive_set() + stories() + carousel1() + carousel2() + carousel3()
    visible = re.sub(r"<[^>]+>", " ", body + overview()) + "0123456789/@." + HANDLE
    html = (f'<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><style>{font_css(set(visible))}{CSS}</style></head>'
            f'<body>{body}</body></html>')
    open(os.path.join(SRC, "kit.html"), "w", encoding="utf-8").write(html)
    ov = (f'<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><style>{font_css(set(visible))}{CSS}</style></head>'
          f'<body>{overview()}</body></html>')
    open(os.path.join(SRC, "overview.html"), "w", encoding="utf-8").write(ov)
    js = os.path.join(SRC, "shoot.js")
    open(js, "w").write("""
const { chromium } = require('playwright'); const path = require('path'); const fs = require('fs');
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({viewport:{width:1080,height:2400}, deviceScaleFactor:1});
  for (const page of ['kit.html', 'overview.html']) {
    await p.goto('file://' + path.join(__dirname, page), {waitUntil:'load'}); await p.evaluate(() => document.fonts.ready);
    await p.evaluate(() => Promise.all([...document.images].map(i => i.decode().catch(() => {})))); await p.waitForTimeout(400);
    for (const el of await p.$$('section.f')) {
      const out = path.join(__dirname, '..', await el.getAttribute('data-out'));
      fs.mkdirSync(path.dirname(out), {recursive:true}); await el.screenshot({path: out});
    }
  }
  await b.close();
})();""")
    subprocess.run(["node", js], check=True)


def package():
    z = os.path.join(OUT, "alraya-instagram.zip")
    with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as f:
        for dp, _, fs in os.walk(OUT):
            if "_src" in dp:
                continue
            for n in sorted(fs):
                if n.endswith(".png"):
                    full = os.path.join(dp, n)
                    f.write(full, os.path.join("alraya-instagram", os.path.relpath(full, OUT)))
    return z


if __name__ == "__main__":
    os.makedirs(SRC, exist_ok=True)
    render()
    z = package()
    n = sum(len([x for x in fs if x.endswith(".png")]) for dp, _, fs in os.walk(OUT) if "_src" not in dp)
    print(n, "images ·", os.path.relpath(z, ROOT), os.path.getsize(z) // 1024, "KB")
