"""KaTeX typesetting for poster text.

Markup understood in spec strings:
  $...$    inline math (TeX)
  $$...$$  display-style math set inline (\\displaystyle; left aligned, not centered)
Plus automatic conversion of simple HTML symbols in prose, e.g. ν̄, E<sub>inc</sub>, σ<sub>γ</sub>,
10<sup>−12</sup>, into inline math.
"""
import json, re, subprocess, pathlib, base64

import paths as PT
CACHE_F = PT.KATEX_CACHE
_cache = json.loads(CACHE_F.read_text()) if CACHE_F.exists() else {}
KDIR = PT.KATEX
OPEN, CLOSE = "\ue000", "\ue001"

GREEK = {
    "α": r"\alpha", "β": r"\beta", "γ": r"\gamma", "δ": r"\delta", "ε": r"\varepsilon", "ζ": r"\zeta", "η": r"\eta",
    "θ": r"\theta", "ϑ": r"\vartheta", "ι": r"\iota", "κ": r"\kappa", "λ": r"\lambda", "μ": r"\mu", "ν": r"\nu",
    "ξ": r"\xi", "π": r"\pi", "ρ": r"\rho", "σ": r"\sigma", "ς": r"\varsigma", "τ": r"\tau", "υ": r"\upsilon",
    "φ": r"\phi", "ϕ": r"\phi", "χ": r"\chi", "ψ": r"\psi", "ω": r"\omega", "µ": r"\mu",
    "Γ": r"\Gamma", "Δ": r"\Delta", "Θ": r"\Theta", "Λ": r"\Lambda", "Ξ": r"\Xi", "Π": r"\Pi", "Σ": r"\Sigma",
    "Φ": r"\Phi", "Ψ": r"\Psi", "Ω": r"\Omega",
}
SYM = {"−": "-", "–": "-", "×": r"\times ", "·": r"\cdot ", "≤": r"\le ", "≥": r"\ge ", "≠": r"\ne ", "≈": r"\approx ",
       "∞": r"\infty ", "…": r"\ldots ", "′": "'", "″": "''", "½": "1/2", "±": r"\pm ", "→": r"\to ", "∑": r"\sum ",
       "&lt;": "<", "&gt;": ">", "&amp;": r"\&", "*": r"\ast "}

_registry = []

def _ph(tex):
    _registry.append(tex)
    return f"{OPEN}{len(_registry) - 1}{CLOSE}"

def _script_tex(s):
    """Convert the inside of a <sub>/<sup> to TeX."""
    s = re.sub(r"</?(b|i|em|strong)>", "", s)
    out, i = [], 0
    while i < len(s):
        m = re.match(r"&(lt|gt|amp);", s[i:])
        if m:
            out.append(SYM[m.group(0)]); i += len(m.group(0)); continue
        ch = s[i]
        if ch.isascii() and ch.isalpha():
            m = re.match(r"[A-Za-z]+", s[i:]); w = m.group(0); i += len(w)
            out.append(w if len(w) == 1 else (rf"\{w}" if w in ("max", "min", "exp", "ln", "log", "sin", "cos") else rf"\mathrm{{{w}}}"))
            continue
        i += 1
        if ch.isdigit() or ch in "+=,()/.:[]|'":
            out.append(ch)
        elif ch in GREEK:
            out.append(GREEK[ch] + " ")
        elif ch in SYM:
            out.append(SYM[ch])
        elif ch in "\u0304\u0305" and out:
            out[-1] = rf"\bar{{{out[-1].strip()}}}"
        elif ch in " \u00a0\u2009\u202f":
            out.append(r"\,")
        else:
            return None  # unknown: leave the whole token as HTML
    return "".join(out)

BASE = r"(?:[A-Za-zΑ-Ωα-ωϑϕµ]|\d+(?=<sup>))"
SCRIPT = r"(?:<sub>(?:(?!</?su[bp]>)[^<]|<(?:b|i)>|</(?:b|i)>)*</sub>|<sup>(?:(?!</?su[bp]>)[^<]|<(?:b|i)>|</(?:b|i)>)*</sup>)"
TOKEN = re.compile(rf"(?<![A-Za-z0-9Α-Ωα-ω\-_/#&;]){BASE}[\u0303\u0304\u0305]?(?:{SCRIPT}){{0,2}}(?![A-Za-z0-9\u0303\u0304\u0305])")

def _auto_token(m):
    t = m.group(0)
    mm = re.match(rf"({BASE})([\u0303\u0304\u0305]?)((?:{SCRIPT}){{0,2}})$", t)
    base, ov, scripts = mm.groups()
    if not ov and not scripts:
        return t
    b = GREEK.get(base, base) if not base.isdigit() else base
    src = m.string
    if base.isascii() and base.isalpha() and src[m.start() - 1:m.start()] == "(" and src[m.end():m.end() + 1] == ")" and "<sup>" in scripts and "<sub>" not in scripts:
        b = rf"\mathrm{{{base}}}"  # a unit such as (s^-1)
    if ov:
        b = (rf"\tilde{{{b}}}" if ov == "\u0303" else rf"\bar{{{b}}}")
    tex = b
    for sm in re.finditer(r"<(sub|sup)>(.*?)</\1>", scripts):
        st = _script_tex(sm.group(2))
        if st is None:
            return t
        tex += ("_" if sm.group(1) == "sub" else "^") + "{" + st + "}"
    return _ph(tex)

RELS = ("=", "\\le", "\\ge", "<", ">", "\\ne", "\\approx", "\\Rightarrow")
def split_rel(tex):
    """Split TeX at top-level relations (outside braces, brackets, parentheses and environments)."""
    pieces, cur, depth, i = [], "", 0, 0
    while i < len(tex):
        if tex.startswith("\\begin", i): depth += 1
        if tex.startswith("\\end", i): depth -= 1
        c = tex[i]
        if c == "\\":
            m = re.match(r"\\([A-Za-z]+|.)", tex[i:]); tok = m.group(0)
            if tok in ("\\{", "\\langle"): depth += 1
            if tok in ("\\}", "\\rangle"): depth -= 1
            if depth == 0 and tok in RELS and cur.strip() and not re.match(r"[A-Za-z]", tex[i + len(tok):i + len(tok) + 1]):
                pieces.append(cur); cur = "{}" + tok
            else:
                cur += tok
            i += len(tok); continue
        if c in "{([": depth += 1
        if c in "})]": depth -= 1
        if depth == 0 and c in "=<>" and cur.strip() and not cur.endswith("{}"):
            pieces.append(cur); cur = "{}" + c; i += 1; continue
        cur += c; i += 1
    pieces.append(cur)
    # glue a trailing comma piece-start back; drop empties
    pieces = [p for p in pieces if p.strip()]
    if len(pieces) >= 2:  # keep the left-hand side with its first relation
        pieces = [pieces[0] + pieces[1]] + pieces[2:]
    return pieces

def protect_explicit(x):
    """Replace $..$ / $$..$$ with placeholders, recursively over spec structures."""
    if isinstance(x, str):
        x = x.replace("$$ $${}", "$$<wbr>$${}")
        x = re.sub(r"\$\$(.+?)\$\$", lambda m: "<wbr>".join(_ph(r"\displaystyle " + p) for p in split_rel(m.group(1))), x)
        x = re.sub(r"\$(.+?)\$", lambda m: _ph(m.group(1)), x)
        return x
    if isinstance(x, (list, tuple)):
        return type(x)(protect_explicit(i) for i in x)
    if isinstance(x, dict):
        return {k: protect_explicit(v) for k, v in x.items()}
    return x

def auto(htmltext):
    """Convert simple HTML symbols (outside tags) to placeholders."""
    parts = re.split(r"(<[^>]*>)", htmltext)
    # rejoin so sub/sup tags stay with their text; operate on text with only sub/sup/b/i tags visible
    return TOKEN.sub(_auto_token, htmltext)

def render_all(texs):
    need = [t for t in dict.fromkeys(texs) if t not in _cache]
    if need:
        r = subprocess.run(["node", str(PT.SRC / "katex_render.js")], input=json.dumps(need), capture_output=True, text=True, check=True)
        for t, h in zip(need, json.loads(r.stdout)):
            _cache[t] = h
        CACHE_F.write_text(json.dumps(_cache))
    errs = [(t, _cache[t]) for t in texs if _cache[t].startswith("KATEX_ERROR")]
    if errs:
        raise ValueError("KaTeX errors:\n" + "\n".join(f"  {t!r}: {e}" for t, e in errs))

def unprotect(s):
    ids = [int(i) for i in re.findall(OPEN + r"(\d+)" + CLOSE, s)]
    render_all([_registry[i] for i in ids])
    def sub(m):
        tex = _registry[int(m.group(1))]
        h = _cache[tex]
        return f'<span class="dm">{h}</span>' if tex.startswith("\\displaystyle ") else h
    return re.sub(OPEN + r"(\d+)" + CLOSE, sub, s)

def reset():
    _registry.clear()

# ---- CSS ----
USED_FONTS = [p.name[6:-6] for p in sorted((KDIR / "fonts").glob("KaTeX_*.woff2"))]
OVERRIDES = ".katex{font-size:1.12em;line-height:1.2}.dm{display:inline-block;margin:0.12em 0;white-space:nowrap}.dm .katex{font-size:1.16em}"

def css(mode="file"):
    """KaTeX CSS with fonts as file:// URLs (mode='file') or embedded base64 (mode='data')."""
    c = (KDIR / "katex.min.css").read_text()
    def src(m):
        name = m.group(1)
        if name not in USED_FONTS:
            return m.group(0)
        f = KDIR / "fonts" / f"KaTeX_{name}.woff2"
        url = f.as_uri() if mode == "file" else "data:font/woff2;base64," + base64.b64encode(f.read_bytes()).decode()
        return f'src:url({url}) format("woff2")'
    c = re.sub(r'src:url\(fonts/KaTeX_([A-Za-z0-9-]+)\.woff2\)[^;}]*', src, c)
    return c + OVERRIDES

def svg_font_faces():
    """@font-face rules (base64) for the KaTeX fonts, mirroring katex.min.css family/weight/style."""
    c = (KDIR / "katex.min.css").read_text()
    out = []
    for m in re.finditer(r"@font-face\{([^}]*)\}", c):
        body = m.group(1)
        fm = re.search(r'src:url\(fonts/KaTeX_([A-Za-z0-9-]+)\.woff2\)', body)
        if not fm or fm.group(1) not in USED_FONTS:
            continue
        fam = re.search(r"font-family:([^;]+)", body).group(1)
        st = re.search(r"font-style:([^;]+)", body).group(1)
        wt = re.search(r"font-weight:([^;]+)", body).group(1)
        data = base64.b64encode((KDIR / "fonts" / f"KaTeX_{fm.group(1)}.woff2").read_bytes()).decode()
        out.append(f"@font-face{{font-family:{fam};src:url(data:font/woff2;base64,{data}) format('woff2');font-style:{st};font-weight:{wt}}}")
    return "".join(out)
