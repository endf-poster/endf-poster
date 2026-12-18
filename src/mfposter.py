"""Template for one-poster-per-MF ENDF-6 posters (72 x 48 in, 6912 x 4608 px).

A spec is a dict:
  mf, title, purpose, family, chapter, pages, chips: [(label, value)],
  blocks: list of tuples
    ('text', heading, [html paragraphs])
    ('list', heading, [html items])            numbered=False
    ('olist', heading, [html items])           numbered
    ('defs', heading, [(name, html def)])       name shown in mono
    ('flags', heading, [(name, [(value, html meaning)])])
    ('struct', heading, html note or '', [lines])   record layouts; '…' line = repeat marker; '# ' starts a comment
    ('formula', heading, [(html label, html expression)])
    ('table', heading, [header cells], [[cells]])
  A heading may start with '!' to let a long block break across columns.
"""
import html as _h, re
import paths as PT
import texmath as TM
from formulas_tex import F as FTEX
from fontTools.ttLib import TTFont

INK = "#1A1D21"; MUTED = "#4F555D"; PAPER = "#FAFAF7"; LINE = "#D5D3CC"
C_REC = "#6A3CA6"; T_REC = "#EEE6F8"
FAM = {
    "info": ("#3D4A5C", "#E6E9EE", "Information & resonances"),
    "rx": ("#A84A08", "#FBE9DA", "Reaction data"),
    "spec": ("#6A3CA6", "#EEE6F8", "Thermal, decay & yields"),
    "ph": ("#0F7068", "#DCF0EC", "Photon production"),
    "at": ("#A3195B", "#F8E3EC", "Photo- & electro-atomic"),
    "cov": ("#4B6B12", "#E9F0DC", "Covariances"),
}
MONO = "'IBM Plex Mono', ui-monospace, monospace"
SANS = "'IBM Plex Sans', system-ui, sans-serif"
W, H = 6912, 4608

_mono_cmap = set(TTFont(str(PT.TTF / 'IBMPlexMono-Regular.ttf')).getBestCmap())

def _mono_safe(s):
    """Escape and wrap characters Plex Mono lacks in a Plex Sans span; barred symbols become KaTeX."""
    s = re.sub(r"([A-Za-zα-ωµ])[\u0304\u0305]([dp](?![A-Za-z]))?",
               lambda m: TM._ph(r"\bar{" + TM.GREEK.get(m.group(1), m.group(1)) + "}" + ("_{" + m.group(2) + "}" if m.group(2) else "")), s)
    out = []
    for ch in s:
        if ch in (TM.OPEN, TM.CLOSE):
            out.append(ch); continue
        e = _h.escape(ch, quote=False)
        if ord(ch) > 127 and ord(ch) not in _mono_cmap:
            out.append(f'<span style="font-family:{SANS}">{e}</span>')
        else:
            out.append(e)
    return "".join(out)

RECS = r"(HEAD|CONT|LIST|TAB1|TAB2|TEXT|SEND|FEND|MEND|TEND|DIR|INTG)"

def _struct_line(ln, accent):
    if ln.strip().startswith("…"):
        return f'<div style="color:{MUTED};font-family:{SANS};font-style:italic;font-size:0.92em;padding:0.05em 0 0.05em 2ch">{_h.escape(ln.strip())}</div>'
    if ln.strip().startswith("##"):
        return f'<div style="color:{accent};font-family:{SANS};font-weight:700;font-size:0.95em;padding-top:0.35em">{_h.escape(ln.strip()[2:].strip())}</div>'
    depth = (len(ln) - len(ln.lstrip(" "))) // 2
    body = ln.strip()
    comment = ""
    if "  #" in body:
        body, comment = body.split("  #", 1)
    elif body.startswith("#"):
        comment, body = body[1:], ""
    b = _mono_safe(body)
    b = re.sub(r"^(\[[^/\]]*/)", lambda m: f'<span style="color:{MUTED}">{m.group(1)}</span>', b)
    b = re.sub(r"\]\s*" + RECS, lambda m: f']<b style="color:{C_REC}">{m.group(1)}</b>', b)
    c = f'<span style="font-family:{SANS};color:{MUTED};font-size:0.92em"> {_h.escape(comment.strip())}</span>' if comment else ""
    pad = 2 + depth * 2
    return f'<div style="padding-left:{pad}ch;text-indent:-2ch;white-space:pre-wrap;line-height:1.42;break-inside:avoid">{b}{c}</div>'

def _block(b, accent, tint):
    kind, heading = b[0], b[1]
    breakable = heading.startswith("!")
    heading = heading.lstrip("!")
    inner = ""
    if kind == "text":
        inner = "".join(f'<p style="margin:0 0 0.5em;orphans:3;widows:3">{p}</p>' for p in b[2])
    elif kind in ("list", "olist"):
        tag = "ol" if kind == "olist" else "ul"
        inner = f'<{tag} style="margin:0;padding-left:1.5em">' + "".join(f'<li style="margin:0 0 0.35em;break-inside:avoid">{i}</li>' for i in b[2]) + f"</{tag}>"
    elif kind == "defs":
        rows = "".join(f'<div style="break-inside:avoid;display:flex;gap:0.7em;padding:0.22em 0;border-top:1px solid {LINE}"><span style="flex:none;width:7.2em;font-family:{MONO};font-weight:700;color:{accent};font-size:0.92em;line-height:1.5;overflow-wrap:anywhere">{_mono_safe(k)}</span><span style="min-width:0">{v}</span></div>' for k, v in b[2])
        inner = f'<div style="display:flex;flex-direction:column">{rows}</div>'
    elif kind == "flags":
        parts = []
        for name, vals in b[2]:
            vv = "".join(f'<div style="display:flex;gap:0.6em;padding:0.12em 0"><span style="flex:none;min-width:2.6em;font-family:{MONO};font-weight:700;font-size:0.92em;line-height:1.5;color:{INK}">{_mono_safe(v)}</span><span style="min-width:0">{m}</span></div>' for v, m in vals)
            parts.append(f'<div style="padding:0.35em 0;border-top:1px solid {LINE}"><div style="font-family:{MONO};font-weight:700;color:{accent};font-size:0.95em">{_mono_safe(name)}</div><div style="padding-left:0.8em">{vv}</div></div>')
        inner = "".join(parts)
    elif kind == "struct":
        note = f'<p style="margin:0 0 0.45em">{b[2]}</p>' if b[2] else ""
        lines = "".join(_struct_line(l, accent) for l in b[3])
        inner = f'{note}<div style="font-family:{MONO};font-size:0.84em;background:{PAPER};border:1px solid {LINE};border-radius:10px;padding:0.55em 0.7em">{lines}</div>'
    elif kind == "formula":
        inner = "".join(f'<div style="break-inside:avoid;padding:0.35em 0;border-top:1px solid {LINE}"><div style="font-size:0.85em;color:{MUTED}">{lab}</div><div style="font-size:1.08em;line-height:1.5;padding-left:0.6em">{ex}</div></div>' for lab, ex in b[2])
    elif kind == "table":
        hdr, rows = b[2], b[3]
        n = len(hdr)
        cols = "fit-content(34%) " + " ".join(["minmax(0, 1fr)"] * (n - 1)) if n > 2 else "fit-content(40%) minmax(0, 1fr)"
        cells = "".join(f'<span style="font-weight:700;font-size:0.85em;color:{MUTED};padding:0.15em 0.5em 0.15em 0;border-bottom:2px solid {INK};overflow-wrap:break-word;hyphens:auto;min-width:0">{c}</span>' for c in hdr)
        for r in rows:
            cells += "".join(f'<span style="padding:0.18em 0.5em 0.18em 0;border-bottom:1px solid {LINE};overflow-wrap:break-word;hyphens:auto;min-width:0;{"font-family:" + MONO + ";font-weight:700;color:" + accent + ";font-size:0.92em;" if i == 0 else ""}">{(_mono_safe(c) if i == 0 else c)}</span>' for i, c in enumerate(r))
        inner = f'<div style="display:grid;grid-template-columns:{cols};align-items:baseline;font-size:{0.86 if n > 2 else 0.94}em;column-gap:0.3em">{cells}</div>'
    bi = "auto"
    return f'''<section style="break-inside:{bi};background:#FFFFFF;border:1.5px solid {LINE};border-radius:16px;padding:0.75em 0.95em 0.8em;margin:0 0 0.8em;display:block;-webkit-box-decoration-break:clone;box-decoration-break:clone">
<h2 style="break-after:avoid;margin:0 0 0.45em;font-size:1.32em;line-height:1.2;font-weight:600;display:flex;gap:0.45em;align-items:baseline"><span style="flex:none;width:0.55em;height:0.55em;border-radius:3px;background:{accent};display:inline-block"></span><span>{heading}</span></h2>
{inner}</section>'''

SUBS = {"∈": "in", "∉": "not in", "ƛ": "λ̄", "⟨": "&lt;", "⟩": "&gt;", "⁻": "<sup>−</sup>", "⁺": "<sup>+</sup>", "ϵ": "ε", "⋮": "…", "≡": "=", "⇒": "→", "⌈": "", "⌉": ""}
def _subs(x):
    if isinstance(x, str):
        for a, b in SUBS.items(): x = x.replace(a, b)
        return x
    if isinstance(x, (list, tuple)):
        return type(x)(_subs(i) for i in x)
    if isinstance(x, dict):
        return {k: _subs(v) for k, v in x.items()}
    return x

LAST_PRE = ''
def build(spec, fs, cols=5):
    global LAST_PRE
    TM.reset()
    spec = dict(spec)
    blocks_ = []
    for b in spec["blocks"]:
        if b[0] == "formula":
            h = b[1].lstrip("!")
            b = (b[0], b[1], [(l, FTEX.get(f"{spec['mf']}|{h}|{i}", e)) for i, (l, e) in enumerate(b[2])])
        blocks_.append(b)
    spec["blocks"] = blocks_
    spec = _subs(TM.protect_explicit(spec))
    accent, tint, famname = FAM[spec["family"]]
    hs = max(1.0, min(1.7, fs / 38))
    chips = "".join(f'<div style="display:flex;flex-direction:column;gap:{round(4*hs)}px;padding:{round(12*hs)}px {round(20*hs)}px;border-radius:{round(12*hs)}px;background:#FFFFFF;border:1.5px solid {LINE}"><span style="font-size:{round(20*hs)}px;font-weight:700;letter-spacing:0.08em;text-transform:uppercase;color:{MUTED}">{k}</span><span style="font-size:{round(29*hs)}px;font-weight:600;line-height:1.25">{v}</span></div>' for k, v in spec.get("chips", []))
    blocks = "\n".join(_block(b, accent, tint) for b in spec["blocks"])
    mfnum = spec["mf"]
    header = f'''<header style="display:flex;gap:{round(56*hs)}px;align-items:stretch;padding-bottom:{round(36*hs)}px;border-bottom:5px solid {INK}">
<div style="flex:none;width:{round(470*hs)}px;border-radius:{round(24*hs)}px;background:{accent};color:#FFFFFF;display:flex;flex-direction:column;justify-content:center;align-items:center;padding:{round(24*hs)}px">
<span style="font-size:{round(54*hs)}px;font-weight:700;letter-spacing:0.12em">FILE · MF</span><span style="font-family:{MONO};font-size:{round(250*hs)}px;line-height:0.95;font-weight:700">{mfnum}</span></div>
<div style="display:flex;flex-direction:column;gap:{round(18*hs)}px;min-width:0;flex:1 1 auto;justify-content:center">
<span style="font-size:{round(30*hs)}px;font-weight:700;letter-spacing:0.16em;text-transform:uppercase;color:{accent}">ENDF-6 format · {famname} · manual chapter {spec["chapter"]}, pp. {spec["pages"]}</span>
<h1 style="margin:0;font-size:{round(126*hs)}px;line-height:1.02;font-weight:700;letter-spacing:-0.02em">{spec["title"]}</h1>
<p style="margin:0;font-size:{round(38*hs)}px;line-height:1.38;color:{MUTED};max-width:{round(3900*hs)}px">{spec["purpose"]}</p>
<div style="display:flex;gap:{round(16*hs)}px;flex-wrap:wrap">{chips}</div>
</div></header>'''
    footer = f'''<footer style="display:flex;justify-content:space-between;gap:40px;padding-top:{round(18*hs)}px;border-top:2px solid {INK};font-size:{round(22*hs)}px;color:{MUTED};line-height:1.4">
<span>Source: <i>ENDF-6 Formats Manual</i>, CSEWG Document ENDF-102 (2023), report BNL-224854-2023-INRE, chapter {spec["chapter"]}. Record layouts follow the manual; descriptions are condensed. The manual is the normative reference. <b style="font-weight:600;color:#2b2f36">CC0 1.0 Universal: this sheet is dedicated to the public domain (creativecommons.org/publicdomain/zero/1.0). Fonts: IBM Plex and KaTeX, SIL Open Font License 1.1.</b></span>
<span style="white-space:nowrap">Symbols not defined here: manual Appendix A (Glossary) · limits: Appendix G</span></footer>'''
    body = f'''<div style="width:{W}px;height:{H}px;box-sizing:border-box;padding:96px 104px;background:{PAPER};color:{INK};font-family:{SANS};display:flex;flex-direction:column;gap:40px;overflow:hidden">
{header}
<main id="cols" style="flex:1 1 auto;min-height:0;column-count:{cols};column-gap:48px;column-fill:balance;font-size:{fs}px;line-height:1.45;overflow:hidden">
{blocks}
</main>
{footer}
</div>'''
    body = TM.auto(body)
    LAST_PRE = body
    return TM.unprotect(body)

def dc_doc(spec, body):
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>MF {spec["mf"]}: {_h.escape(re.sub("<[^>]+>", "", spec["title"]))}</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;600;700&amp;family=IBM+Plex+Sans:ital,wght@0,400;0,600;0,700;1,400&amp;display=swap" rel="stylesheet">
<style>
body{{margin:0;background:{PAPER}}}
a{{color:#1D5FA6}}a:hover{{color:#123f70}}
sup,sub{{line-height:0}}
{TM.css('data')}
</style>
</helmet>
{body}
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{{"$preview":{{"width":{W},"height":{H}}}}}'>
class Component extends DCLogic {{
  renderVals() {{
    return {{}};
  }}
}}
</script>
</body>
</html>
'''
