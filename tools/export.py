"""Exports every logo version of the five v8 directions as SVG (editable),
PDF (vector) and PNG.

    python3 tools/export.py

(The five earlier directions in v7/logos were exported from identity6.py.)
"""
import os, sys, json
sys.path.insert(0, os.path.dirname(__file__))
import cairosvg
from vec import d, bounds
import identity8 as I

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "logos")
KINDS = ("symbol", "stacked", "ar", "en", "horizontal", "descriptor", "seal", "word")
SCHEMES = {}
for k, p in I.PAL.items():
    SCHEMES[f"pal-{k}"] = {"p": p["p"], "a": p["a"]}
    SCHEMES[f"pal-{k}-on-dark"] = {"p": "#FFFFFF", "a": p["ad"]}
SCHEMES["black"] = {"p": "#000000", "a": "#000000"}
SCHEMES["white"] = {"p": "#FFFFFF", "a": "#FFFFFF"}
ROLE_NAME = {"p": "primary", "a": "accent"}
PNG_SCHEMES = ("pal-a", "pal-a-on-dark", "black", "white")


def svg_doc(layers, colors, title):
    x0, y0, x1, y1 = bounds(*[p for p, _ in layers])
    w, h = x1 - x0, y1 - y0
    groups = {}
    for path, role in layers:
        groups.setdefault(role, []).append(path)
    body = ""
    for role in ("p", "a"):
        if role in groups:
            ps = "".join(f'<path fill="{colors[role]}" d="{d(q, 1)}"/>' for q in groups[role])
            body += f'<g id="{ROLE_NAME[role]}">{ps}</g>'
    return (f'<?xml version="1.0" encoding="UTF-8"?>\n<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x0:.1f} {y0:.1f} {w:.1f} {h:.1f}" '
            f'width="{w:.0f}" height="{h:.0f}"><title>{title}</title>{body}</svg>\n'), w, h


def main():
    manifest, count = {}, 0
    for n in ("01", "02", "03", "04", "05"):
        slug, name = I.SLUGS[n], I.NAMES[n]
        base = os.path.join(OUT, slug)
        for sub in ("svg", "pdf", "png"):
            os.makedirs(os.path.join(base, sub), exist_ok=True)
        lk = I.lockups(n)
        manifest[n] = {"slug": slug, "name": name, "files": []}
        for kind in KINDS:
            for sch, colors in SCHEMES.items():
                fn = f"alraya-{n}-{kind}-{sch}"
                doc, w, h = svg_doc(lk[kind], colors, f"ALRAYA {n} {kind} {sch}")
                open(os.path.join(base, "svg", fn + ".svg"), "w").write(doc)
                cairosvg.svg2pdf(bytestring=doc.encode(), write_to=os.path.join(base, "pdf", fn + ".pdf"))
                if sch in PNG_SCHEMES and kind != "word":
                    cairosvg.svg2png(bytestring=doc.encode(), write_to=os.path.join(base, "png", fn + ".png"),
                                     output_width=2000 if w >= h else None, output_height=None if w >= h else 2000)
                manifest[n]["files"].append(fn)
                count += 1
    json.dump(manifest, open(os.path.join(OUT, "manifest.json"), "w"), ensure_ascii=False, indent=1)
    pal = "\n".join(f"- `pal-{k}`: {p['name']} — أساسي {p['p']}، مكمّل {p['a']}، أرضية {p['bg']}، المكمّل على الداكن {p['ad']}." for k, p in I.PAL.items())
    readme = f"""# ملفات الشعارات — الاتجاهات الخمسة الجديدة

لكل اتجاه مجلد فيه ثلاث صيغ: `svg` (قابل للتحرير)، `pdf` (Vector)، و`png` (شفاف، 2000px).
هذه مقترحات للاختيار وليست هوية معتمدة.

## التكوينات
- `symbol`: الرمز وحده.
- `stacked`: الرمز فوق «الراية» وALRAYA.
- `ar`: الرمز مع «الراية» فقط.
- `en`: الرمز مع ALRAYA فقط.
- `horizontal`: التكوين الأفقي.
- `descriptor`: الأفقي مع وصف النشاط بالعربية والإنكليزية.
- `seal`: الختم الدائري.
- `word`: كلمة «الراية» وحدها.

## الألوان
{pal}
- `pal-*-on-dark`: للخلفية الداكنة (أبيض + المكمّل الفاتح).
- `black` / `white`: لون واحد.

كل ملف SVG مقسّم إلى طبقتين: `primary` و`accent`.
"""
    open(os.path.join(OUT, "README.md"), "w").write(readme)
    print(count, "versions (svg + pdf), png for", PNG_SCHEMES)


if __name__ == "__main__":
    main()
