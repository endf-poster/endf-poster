# Extra panels for the 6 x 4 ft poster. Executed inside build.py's namespace.
B = 26      # body px
SM = 23     # small px

def kv_rows(items, keyw=110, keycol=None, size=B - 1, mono=True):
    kc = keycol or C_REC
    return "".join(
        f'<div style="display:flex;gap:14px;padding:5px 0;border-top:1px solid {LINE};font-size:{size}px;line-height:1.35">'
        f'<span style="flex:none;width:{keyw}px;font-family:{MONO if mono else "'IBM Plex Sans', sans-serif"};font-weight:700;color:{kc}">{k}</span><span>{v}</span></div>'
        for k, v in items)

def struct(rows):
    """Indented structure listing: (depth, record, text, color)."""
    out = ""
    for depth, rec, text in rows:
        out += (f'<div style="display:flex;gap:14px;align-items:baseline;padding:5px 0 5px {depth * 34}px;border-top:1px solid {LINE};font-size:{SM}px;line-height:1.35">'
                f'<span style="flex:none;font-family:{MONO};font-weight:700;color:{C_REC};min-width:86px">{rec}</span><span>{text}</span></div>')
    return f'<div style="display:flex;flex-direction:column;background:{PAPER};border-radius:10px;padding:8px 16px">{out}</div>'

# ---------------------------------------------------------------- pipeline (top row, panel 5)
steps = [
    ("Measure & model", "Experiments (EXFOR) plus nuclear-model and resonance codes, such as TALYS, EMPIRE, CoH and SAMMY.", "#3D4A5C"),
    ("Evaluate", "An evaluator combines them into one best, complete data set per material.", "#3D4A5C"),
    ("Write ENDF-6", "The evaluation is stored as a material in a library: the format on this poster. GNDS is its XML / HDF5 successor.", C_MAT),
    ("Check", "Format and physics checks such as CHECKR, FIZCON and PSYCHE.", C_MF),
    ("Process", "NJOY, AMPX, FRENDY or PREPRO rebuild resonances, Doppler-broaden, linearize to one grid, and make probability tables and thermal data.", C_MF),
    ("Application libraries", "ACE files for continuous-energy Monte Carlo (MCNP, OpenMC, Serpent); multigroup GENDF / MATXS for deterministic codes.", C_MT),
    ("Simulate", "Reactor physics, shielding, criticality safety, dosimetry, fusion, medical and astrophysics.", C_MT),
]
pipe = ""
for i, (t, d, c) in enumerate(steps):
    pipe += (f'<div style="display:flex;flex-direction:column;gap:4px;padding:14px 18px;border-radius:12px;border:2px solid {c};background:#FFFFFF">'
             f'<span style="font-size:{B + 2}px;font-weight:700;color:{c}">{t}</span><span style="font-size:{SM}px;line-height:1.38">{d}</span></div>')
    if i < len(steps) - 1:
        pipe += f'<div style="display:flex;justify-content:center;font-size:30px;line-height:1;color:{MUTED}" aria-hidden="true">↓</div>'
libs = ["ENDF/B (USA)", "JEFF (NEA)", "JENDL (Japan)", "CENDL (China)", "BROND (Russia)", "TENDL", "FENDL (fusion)", "IRDFF (dosimetry)"]
libs_html = "".join(f'<span style="padding:4px 12px;border-radius:7px;background:{T_MAT};font-size:{SM - 1}px;font-weight:600;color:{C_MAT}">{l}</span>' for l in libs)
p10 = panel(5, "From evaluation to simulation", "Most codes never read ENDF-6 directly: it is the archival master that processing codes turn into working libraries.",
            f'''<div style="display:flex;flex-direction:column;gap:6px">{pipe}</div>
{h3("Libraries written in ENDF-6")}
<div style="display:flex;flex-wrap:wrap;gap:8px">{libs_html}</div>''')

# ---------------------------------------------------------------- reading a TAB1 (panel 11)
xs = [70 + i * 95 for i in range(8)]
yv = [3, 5, 4, 6, 4.5, 7, 5.5, 6.5]
yp = [round(360 - v * 42) for v in yv]
hist = f"M{xs[0]} {yp[0]} " + " ".join(f"H{xs[i+1]} V{yp[i+1]}" for i in range(3))
hist = f"M{xs[0]} {yp[0]} H{xs[1]} M{xs[1]} {yp[1]} H{xs[2]} M{xs[2]} {yp[2]} H{xs[3]}"
lin = "M" + " L".join(f"{xs[i]} {yp[i]}" for i in range(3, 8))
dots = "".join(f'<circle cx="{xs[i]}" cy="{yp[i]}" r="8" fill="{INK}"/><text x="{xs[i]}" y="392" text-anchor="middle" font-size="20" fill="{MUTED}" font-family="IBM Plex Mono, monospace">{i+1}</text>' for i in range(8))
jumps = "".join(f'<path d="M{xs[i]} {yp[i-1]} L{xs[i]} {yp[i]}" stroke="{MUTED}" stroke-width="2" stroke-dasharray="5 5"/>' for i in (1, 2, 3))
chart = f'''<svg viewBox="0 0 800 420" width="100%" role="img" aria-label="Example TAB1 function with two interpolation regions: points 1 to 4 use histogram interpolation, points 4 to 8 use linear interpolation" style="display:block;background:{PAPER};border-radius:10px">
<rect x="{xs[0]}" y="20" width="{xs[3]-xs[0]}" height="340" fill="{T_REC}"/>
<rect x="{xs[3]}" y="20" width="{xs[7]-xs[3]}" height="340" fill="{T_MT}"/>
<text x="{(xs[0]+xs[3])//2}" y="52" text-anchor="middle" font-size="22" font-weight="700" fill="{C_REC}" font-family="IBM Plex Sans, sans-serif">Region 1: NBT = 4, INT = 1</text>
<text x="{(xs[3]+xs[7])//2}" y="52" text-anchor="middle" font-size="22" font-weight="700" fill="{C_MT}" font-family="IBM Plex Sans, sans-serif">Region 2: NBT = 8, INT = 2</text>
<line x1="{xs[0]}" y1="360" x2="{xs[7]+30}" y2="360" stroke="{INK}" stroke-width="2"/>
<line x1="{xs[0]}" y1="360" x2="{xs[0]}" y2="20" stroke="{INK}" stroke-width="2"/>
<text x="{xs[7]+34}" y="366" font-size="22" fill="{INK}" font-family="IBM Plex Sans, sans-serif">x</text>
<text x="{xs[0]-30}" y="40" font-size="22" fill="{INK}" font-family="IBM Plex Sans, sans-serif">y</text>
{jumps}
<path d="{hist}" fill="none" stroke="{C_REC}" stroke-width="5"/>
<path d="{lin}" fill="none" stroke="{C_MT}" stroke-width="5"/>
{dots}
<text x="{xs[0]+4}" y="414" font-size="18" fill="{MUTED}" font-family="IBM Plex Sans, sans-serif">point index i</text>
</svg>'''
tab1_lines = f'''<div style="font-family:{MONO};font-size:{SM}px;line-height:1.6;background:{PAPER};border-radius:10px;padding:12px 16px;white-space:pre;overflow:hidden"><span style="color:{MUTED}">C1, C2, L1, L2,</span> <b>NR = 2</b>, <b>NP = 8</b>
<span style="color:{C_REC}">NBT₁=4 INT₁=1  NBT₂=8 INT₂=2</span>
x₁ y₁  x₂ y₂  x₃ y₃
x₄ y₄  x₅ y₅  x₆ y₆
x₇ y₇  x₈ y₈</div>'''
howto = [
    "Read the CONT line: NR interpolation regions, NP points.",
    "Read NR pairs (NBT, INT), three pairs to a line.",
    "Read NP pairs (x, y), three pairs to a line; x never decreases.",
    r"To find $y(x)$: locate $x_i\le x\le x_{i+1}$, take the first region whose $\mathrm{NBT}\ge i+1$, and apply its law.",
    "Two points with the same x mark a jump (discontinuity).",
]
howto_html = "".join(f'<li style="margin:0 0 6px;font-size:{B - 1}px;line-height:1.4">{t}</li>' for t in howto)
laws = [
    ("1", r"$y=y_1$ (histogram)"),
    ("2", r"$y=y_1+(y_2-y_1)\,\dfrac{x-x_1}{x_2-x_1}$"),
    ("3", r"$y=y_1+(y_2-y_1)\,\dfrac{\ln(x/x_1)}{\ln(x_2/x_1)}$"),
    ("4", r"$\ln y=\ln y_1+\dfrac{x-x_1}{x_2-x_1}\,\ln\dfrac{y_2}{y_1}$"),
    ("5", r"$\ln y=\ln y_1+\dfrac{\ln(x/x_1)}{\ln(x_2/x_1)}\,\ln\dfrac{y_2}{y_1}$"),
    ("6", r"$y=\dfrac{A}{x}\exp\Bigl(-\dfrac{B}{\sqrt{x-T}}\Bigr)$, charged-particle penetrability"),
]
colF = panel(11, "Reading a TAB1, step by step", "TAB1 is the workhorse record: every cross section in MF 3 and every yield or multiplicity is one.",
             f'''{tab1_lines}
{chart}
<ol style="margin:0;padding-left:30px">{howto_html}</ol>
{h3("Interpolation laws (INT)")}
<div style="display:flex;flex-direction:column">{kv_rows(laws, keyw=40)}</div>
<p style="margin:0;font-size:{SM}px;line-height:1.4;color:{MUTED}">Cross sections are usually stored lin-lin (INT 2) after processing. In TAB2 records of MF 5 and 6, laws 11–15 (corresponding points) and 21–25 (unit base) interpolate whole distributions between incident energies.</p>''')

# ---------------------------------------------------------------- inside special sections (panel 12)
mf6 = struct([
    (0, "HEAD", "ZA, AWR, LCT (frame), NK = number of products"),
    (1, "TAB1", "for each product k: ZAP, AWP, LIP, LAW; yield y<sub>k</sub>(E)"),
    (2, "TAB2", "LAW 1, 2, 5, 7: one block per incident energy E"),
    (3, "LIST", "distribution of E′ and μ at that E (LANG sets the form)"),
])
mf8 = struct([
    (0, "HEAD", "ZA, AWR, LIS, LISO, NST (1 = stable), NSP spectra"),
    (1, "LIST", "half-life T<sub>½</sub> and mean β, γ and α decay energies"),
    (1, "LIST", "spin, parity; NDK decay modes: RTYP, RFS, Q, branching"),
    (1, "LIST", "for each spectrum: STYP, normalization, discrete lines …"),
    (2, "TAB1", "… and a continuous spectrum where needed"),
])
mf33 = struct([
    (0, "HEAD", "ZA, AWR, MTL, NL = number of sub-sections"),
    (1, "CONT", "pairs reaction MT with MT1 (same or another, even in MAT1)"),
    (2, "LIST", "NI-type blocks of energy grids and (co)variances, flagged by LB"),
    (2, "LIST", "NC-type blocks: derived from other reactions"),
])
rtyp = [("0", "γ"), ("1", "β<sup>−</sup>"), ("2", "EC / β<sup>+</sup>"), ("3", "IT"), ("4", "α"), ("5", "n"), ("6", "SF"), ("7", "p")]
rtyp_html = "".join(f'<span style="display:inline-flex;gap:6px;padding:3px 10px;border-radius:6px;background:{D1};font-size:{SM}px"><b style="font-family:{MONO};color:{C_REC}">{k}</b>{v}</span>' for k, v in rtyp)
colG = panel(12, "Inside three complex sections", "Indented lines are repeated once for each item of the line above them.",
             f'''{h3("MF 6 · product by product")}
{mf6}
{h3("MF 8 / MT 457 · radioactive decay")}
{mf8}
<div style="display:flex;flex-wrap:wrap;gap:6px;align-items:center"><span style="font-size:{SM}px;color:{MUTED}">RTYP decay modes:</span>{rtyp_html}</div>
{h3("MF 33 · cross-section covariances")}
{mf33}
{kv_rows([("LB 1", "relative variance in each energy bin"), ("LB 5", "relative covariance matrix (LS = 1 symmetric)"), ("LB 6", "rectangular matrix between two energy grids"), ("LB 8", "short-range variance, added to the diagonal")], keyw=90)}''')



import re as _re
def renum(html_, n):
    return _re.sub(r'(align-self:center">)\d+(</span><h2)', lambda m: f"{m.group(1)}{n}{m.group(2)}", html_, count=1)

pGloss = panel(7, "Glossary of symbols", "",
    f'''{kv_rows([("ZA", "1000·Z + A of the target"), ("AWR", "target mass / neutron mass"), ("E, E′", "incident, outgoing energy (eV)"), ("μ", "cosine of the scattering angle"), ("σ", "cross section (barns)"), ("ν̄", "mean neutrons per fission"), ("QM, QI", "mass-difference and reaction Q-values"), ("S(α,β)", "scattering law vs momentum, energy transfer")], keyw=120, keycol=INK, mono=False)}''')
pMatrix = panel(4, "MF × MT: two independent axes", "One reaction (a row) can have data in several files. Dots show a typical neutron evaluation; MF 6 replaces MF 4 + 5 for a reaction where it is used.",
    f'''<div style="display:flex;flex-direction:column">{mhead}{mbody}</div>
<p style="margin:0;font-size:{SM}px;line-height:1.4;color:{MUTED}">Example: MF 3/MT 18 is the fission cross section, MF 5/MT 18 the fission neutron spectrum and MF 33/MT 18 its covariance. Covariance files pair with data files: MF 31 ↔ 1, 32 ↔ 2, 33 ↔ 3, 34 ↔ 4, 35 ↔ 5.</p>''')
pRules = panel(2, "MAT numbers & ground rules", "",
    f'''<p style="margin:0;font-size:{B - 1}px;line-height:1.4">MAT = 100·Z + an isotope index (heavier isotopes get higher numbers); ZZ00 is the natural element. Thermal-scattering materials use low MATs, such as 1 for H in H₂O.</p>
<div style="display:flex;flex-wrap:wrap;gap:8px">{mats_html}</div>
<ul style="margin:0;padding-left:28px">{rules_html}</ul>''')
pFlags = panel(12, "Representation flags", "Flags in each section's HEAD or CONT lines say which physics law or table layout follows.",
    f'''<div style="display:flex;flex-direction:column;gap:2px">{flag_block(flags)}</div>''')
p1 = renum(p1, 1).replace("(see ②)", "(see panel 3)")
p2 = renum(p2, 3)
p3 = renum(p3, 5)
p4 = renum(p4, 6)
p10 = renum(p10, 8)
colA = renum(colA, 9).replace("(see ⑥)", "(see ⑨)").replace("panel 11 shows how to read a TAB1", "panel 13 shows how to read a TAB1")
colB = renum(colB, 10)
colC = renum(colC, 11)
colF = renum(colF, 13)
colG = renum(colG, 14)
stack = lambda *xs: '<div style="display:flex;flex-direction:column;gap:48px;min-width:0">' + "".join(xs) + "</div>"
top_html = f'''<div style="display:grid;grid-template-columns:1260px 1880px 1420px 1300px minmax(0, 1fr);gap:48px;align-items:start">{stack(p1, pRules)}{stack(p2, pMatrix)}{stack(p3)}{stack(p4, pGloss)}{stack(p10)}</div>'''
bottom_html = f'''<div style="display:grid;grid-template-columns:minmax(0, 1fr) minmax(0, 1.15fr) minmax(0, 1.05fr) minmax(0, 1fr) minmax(0, 1fr) minmax(0, 1fr);gap:48px;align-items:start;flex:1 1 auto;min-height:0">{colA}{colB}{colC}{pFlags}{colF}{colG}</div>'''
