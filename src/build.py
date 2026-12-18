#!/usr/bin/env python3
"""Generate the ENDF-6 poster artboard (Main.dc.html)."""
import sys as _s; _s.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__))); import paths as PT; import texmath as TM
import html, sys

OUT = sys.argv[1]
W, H = 6912, 4608  # 72 x 48 in (6 x 4 ft) at 96 px/in

INK = "#1A1D21"; MUTED = "#4F555D"; PAPER = "#FAFAF7"; LINE = "#D5D3CC"
C_MAT, T_MAT = "#1D5FA6", "#E1ECF8"
C_MF, T_MF = "#A84A08", "#FBE9DA"
C_MT, T_MT = "#0F7068", "#DCF0EC"
C_NS, T_NS = "#59606A", "#EAEAE7"
C_REC, T_REC = "#6A3CA6", "#EEE6F8"
D1, D2 = "#F1F0EB", "#E6E4DC"
MONO = "'IBM Plex Mono', ui-monospace, monospace"
e = html.escape

FAM = {
    "info": ("#3D4A5C", "Info & resonances"),
    "rx": ("#A84A08", "Reaction data"),
    "spec": ("#6A3CA6", "Thermal, decay, yields"),
    "ph": ("#0F7068", "Photon production"),
    "at": ("#A3195B", "Photo- & electro-atomic"),
    "cov": ("#4B6B12", "Covariances"),
}

def panel(num, title, sub, body, extra=""):
    return f'''<section style="background:#FFFFFF;border:1.5px solid {LINE};border-radius:18px;padding:36px 42px 40px;display:flex;flex-direction:column;gap:20px;{extra}">
<div style="display:flex;align-items:baseline;gap:14px"><span style="flex:none;width:64px;height:64px;border-radius:32px;background:{INK};color:#fff;font-weight:600;font-size:34.5px;display:flex;align-items:center;justify-content:center;align-self:center">{num}</span><h2 style="margin:0;font-size:48px;line-height:1.15;font-weight:600;letter-spacing:-0.01em">{title}</h2></div>
{f'<p style="margin:0;font-size:28px;line-height:1.45;color:{MUTED}">{sub}</p>' if sub else ''}
{body}
</section>'''

def h3(t, color=INK):
    return f'<h3 style="margin:6px 0 0;font-size:32.5px;font-weight:600;color:{color};letter-spacing:0.01em">{t}</h3>'

def chip(text, fg, bg, mono=True, size=16):
    ff = f"font-family:{MONO};" if mono else ""
    return f'<span style="{ff}display:inline-block;padding:1px 8px;border-radius:5px;background:{bg};color:{fg};font-weight:600;font-size:{size}px;line-height:1.5">{text}</span>'

# ---------------------------------------------------------------- header
legend_items = [("MAT", "cols 67–70", "which material", C_MAT, T_MAT),
                ("MF", "cols 71–72", "which kind of data", C_MF, T_MF),
                ("MT", "cols 73–75", "which reaction or quantity", C_MT, T_MT),
                ("NS", "cols 76–80", "line sequence no.", C_NS, T_NS)]
legend = "".join(f'''<div style="display:flex;flex-direction:column;gap:4px;padding:12px 18px;border-radius:10px;background:{t};min-width:300px">
<span style="font-family:{MONO};font-size:47px;font-weight:700;color:{c}">{k}</span>
<span style="font-size:26.5px;color:{INK};font-weight:600">{d}</span><span style="font-size:23.5px;color:{MUTED};font-family:{MONO}">{cols}</span></div>'''
    for k, cols, d, c, t in legend_items)

header = f'''<header style="display:flex;justify-content:space-between;align-items:flex-end;gap:40px;padding-bottom:22px;border-bottom:4px solid {INK}">
<div style="display:flex;flex-direction:column;gap:10px">
<span style="font-size:31px;font-weight:600;letter-spacing:0.16em;text-transform:uppercase;color:{C_MAT}">Evaluated Nuclear Data File · ENDF-6 format</span>
<h1 style="margin:0;font-size:184px;line-height:1;font-weight:700;letter-spacing:-0.025em">How an ENDF file is organized</h1>
<p style="margin:0;font-size:42px;line-height:1.4;color:{MUTED};max-width:2100px">Every ENDF file is plain text: a stream of fixed-width 80-character lines. Each line carries its own address in columns 67–80, so a reader always knows which material, which kind of data and which reaction it belongs to.</p>
</div>
<div style="display:flex;gap:14px;align-items:stretch">{legend}</div>
</header>'''

# ---------------------------------------------------------------- 1 hierarchy
def level(name, key, keycol, keybg, desc, inner, siblings, border, pad=18):
    sib = f'<div style="font-family:{MONO};font-size:23.5px;color:{MUTED};padding-left:4px">{siblings}</div>' if siblings else ""
    return f'''<div style="border:2.5px solid {border};border-radius:12px;padding:{pad}px;display:flex;flex-direction:column;gap:12px;background:#FFFFFF">
<div style="display:flex;align-items:center;gap:12px;flex-wrap:wrap"><span style="font-size:34.5px;font-weight:700;letter-spacing:0.06em;color:{border}">{name}</span>{chip(key, keycol, keybg) if key else ''}</div>
<div style="font-size:26.5px;line-height:1.4;color:{INK}">{desc}</div>
{inner}{sib}</div>'''

line_box = f'''<div style="border:2px dashed {C_NS};border-radius:10px;padding:12px 14px;display:flex;flex-direction:column;gap:6px;background:{PAPER}">
<span style="font-size:30px;font-weight:700;letter-spacing:0.06em;color:{C_NS}">LINE</span>
<span style="font-size:24.5px;line-height:1.4">80 characters: six 11-char data fields + MAT · MF · MT · NS address (see ②)</span></div>'''
rec = level("RECORDS", "HEAD · CONT · TAB1 · LIST …", C_REC, T_REC,
            "Standard record types (see panel 9); a section is a fixed sequence of them.",
            line_box, "", C_REC, 14)
sec = level("SECTION", "MT", C_MT, T_MT,
            "One reaction or quantity, e.g. MT 102 = (n,γ) capture. Ends with a <b>SEND</b> line (MT = 0).",
            rec, "+ MT 1 · 2 · 4 · 16 · 18 · 102 … ascending", C_MT, 16)
fil = level("FILE", "MF", C_MF, T_MF,
            "One kind of data, e.g. MF 3 = cross sections. Ends with an <b>FEND</b> line (MF = MT = 0).",
            sec, "+ MF 1 · 2 · 3 · 4 · 5 · 6 · 12 … 33 ascending", C_MF, 16)
mat = level("MATERIAL", "MAT", C_MAT, T_MAT,
            "One evaluation: a nuclide, element, compound or isomer, e.g. MAT 2631 = <sup>56</sup>Fe. Ends with an <b>MEND</b> line (MAT = 0).",
            fil, "+ MAT 125 · 128 · 2631 · 9228 … ascending", C_MAT, 18)
tape = level("TAPE", "TPID … TEND", "#FFFFFF", INK,
             "A whole library file. Opens with one TPID text line and closes with a <b>TEND</b> line (MAT = −1).",
             mat, "", INK, 20)
p1 = panel(1, "The hierarchy: boxes inside boxes", "Each level is identified by one number in the line address and closed by its own terminator line.", tape)

# ---------------------------------------------------------------- 2 anatomy of a line
def f11(v):
    return v.rjust(11)

def mkline(fields, mat, mf, mt, ns, kinds=None):
    # fields: list of 6 strings (already formatted <=11 chars) or None for blank
    out = []
    for i, fv in enumerate(fields):
        s = (fv if fv is not None else "").rjust(11)
        bg = D1 if i % 2 == 0 else D2
        out.append(f'<span style="background:{bg}">{e(s).replace(" ", "&nbsp;")}</span>')
    out.append(f'<span style="background:{T_MAT};color:{C_MAT};font-weight:700">{str(mat).rjust(4)}</span>')
    out.append(f'<span style="background:{T_MF};color:{C_MF};font-weight:700">{str(mf).rjust(2).replace(" ", "&nbsp;")}</span>')
    out.append(f'<span style="background:{T_MT};color:{C_MT};font-weight:700">{str(mt).rjust(3).replace(" ", "&nbsp;")}</span>')
    out.append(f'<span style="background:{T_NS};color:{C_NS}">{str(ns).rjust(5).replace(" ", "&nbsp;")}</span>')
    return "".join(out)

ruler_t = "".join(str((i // 10) % 10) if i % 10 == 0 else "&nbsp;" for i in range(1, 81))
ruler_u = "".join(str(i % 10) for i in range(1, 81))
ex = [
    (["2.605600+4", "5.545440+1", "0", "0", "0", "0"], 2631, 3, 102, 1, "HEAD", "ZA = 26056, AWR = 55.454"),
    (["7.646100+6", "7.646100+6", "0", "0", "1", "180"], 2631, 3, 102, 2, "TAB1 →", "QM, QI (eV), NR = 1, NP = 180"),
    (["180", "2", None, None, None, None], 2631, 3, 102, 3, "", "NBT = 180, INT = 2 (lin-lin)"),
    (["1.000000-5", "1.415670+0", "2.530000-2", "1.400000-2", "1.000000-1", "7.030000-3"], 2631, 3, 102, 4, "", "(E, σ) pairs: eV, barns"),
    (["0.0", "0.0", "0", "0", "0", "0"], 2631, 3, 0, 99999, "SEND", "end of section (MT = 0)"),
]
# fix the "0.0" style to ENDF 11-char floats
ex[4] = ([" 0.000000+0", " 0.000000+0", "0", "0", "0", "0"], 2631, 3, 0, 99999, "SEND", "end of section (MT = 0)")
rows = "".join(f'''<div style="display:flex;align-items:center;gap:18px"><div style="font-family:{MONO};font-size:28px;line-height:1.45;white-space:nowrap">{mkline(f, m, mf, mt, ns)}</div>
<div style="font-size:23.5px;line-height:1.3;color:{MUTED}"><b style="color:{C_REC};font-family:{MONO}">{lab}</b> {note}</div></div>''' for f, m, mf, mt, ns, lab, note in ex)

fieldbar_items = [("C1", 11, D1, INK), ("C2", 11, D2, INK), ("L1", 11, D1, INK), ("L2", 11, D2, INK), ("N1", 11, D1, INK), ("N2", 11, D2, INK),
                  ("MAT", 4, T_MAT, C_MAT), ("MF", 2, T_MF, C_MF), ("MT", 3, T_MT, C_MT), ("NS", 5, T_NS, C_NS)]
fieldbar = "".join(f'<span style="display:inline-flex;align-items:center;justify-content:center;width:{n}ch;height:56px;background:{bg};color:{fg};font-weight:700;border-right:1px solid #FFFFFF;box-sizing:border-box;font-size:28px;line-height:1.2;overflow:hidden"><span style="font-size:{26 if n>2 else 22}px">{lab}</span></span>' for lab, n, bg, fg in fieldbar_items)
colspans = [("1–11", 11), ("12–22", 11), ("23–33", 11), ("34–44", 11), ("45–55", 11), ("56–66", 11), ("67", 4), ("71", 2), ("73", 3), ("76–80", 5)]
colbar = "".join(f'<span style="display:inline-block;width:{n}ch;text-align:center;font-size:28px;line-height:1;color:{MUTED};white-space:nowrap;overflow:visible"><span style="font-size:20px">{t}</span></span>' for t, n in colspans)

text_items = [("HL · 66 characters of free text", 66, D1, INK), ("MAT", 4, T_MAT, C_MAT), ("MF", 2, T_MF, C_MF), ("MT", 3, T_MT, C_MT), ("NS", 5, T_NS, C_NS)]
textbar = "".join(f'<span style="display:inline-flex;align-items:center;justify-content:center;width:{n}ch;height:46px;background:{bg};color:{fg};font-weight:700;border-right:1px solid #FFFFFF;box-sizing:border-box;font-size:28px;line-height:1.2;overflow:hidden"><span style="font-size:{24 if n>2 else 20}px">{lab}</span></span>' for lab, n, bg, fg in text_items)
def mktext(hl, mat, mf, mt, ns):
    s = e(hl.ljust(66)[:66]).replace(" ", "&nbsp;")
    return (f'<span style="background:{D1}">{s}</span>'
            f'<span style="background:{T_MAT};color:{C_MAT};font-weight:700">{str(mat).rjust(4).replace(" ", "&nbsp;")}</span>'
            f'<span style="background:{T_MF};color:{C_MF};font-weight:700">{str(mf).rjust(2).replace(" ", "&nbsp;")}</span>'
            f'<span style="background:{T_MT};color:{C_MT};font-weight:700">{str(mt).rjust(3).replace(" ", "&nbsp;")}</span>'
            f'<span style="background:{T_NS};color:{C_NS}">{str(ns).rjust(5).replace(" ", "&nbsp;")}</span>')
text_row = f'''<div style="display:flex;align-items:center;gap:18px"><div style="font-family:{MONO};font-size:28px;line-height:1.45;white-space:nowrap">{mktext(" Comments in File 1 are free text, up to 66 columns per line ...", 2631, 1, 451, 7)}</div>
</div>'''
text_block = ""
text_side = f"""<div style="font-size:24px;line-height:1.36;color:{INK}"><b>Or a TEXT record</b> <span style="font-family:{MONO};color:{C_REC};white-space:nowrap">[MAT,MF,MT/ HL] TEXT</span>, <span style="font-family:{MONO};white-space:nowrap">FORMAT(A66,I4,I2,I3,I5)</span>: 66 characters of text replace the six fields; the address stays. Used for MF 1 / MT 451 comments and the tape label TPID (MAT = tape number, MF = MT = 0). Printable ASCII only, no tabs.</div>"""

anat_body = f'''<div style="display:flex;flex-direction:column;gap:4px;padding:14px 20px;background:{PAPER};border-radius:10px;border:1px solid {LINE}">
<div style="font-family:{MONO};font-size:28px;line-height:1.05;color:{MUTED};white-space:nowrap">{ruler_t}</div>
<div style="font-family:{MONO};font-size:28px;line-height:1.05;color:{MUTED};white-space:nowrap;margin-bottom:8px">{ruler_u}</div>
{rows}
<div style="font-size:22px;color:{MUTED};margin-top:6px">Start of MF 3 / MT 102, the radiative-capture cross section of <sup>56</sup>Fe (MAT 2631). Data values are illustrative.</div>
</div>
<div style="display:flex;gap:28px;align-items:flex-start">
<div style="display:flex;flex-direction:column;gap:4px;font-family:{MONO};font-size:28px">
<div style="display:flex;white-space:nowrap">{fieldbar}</div><div style="display:flex;white-space:nowrap">{colbar}</div>
<div style="display:flex;white-space:nowrap;margin-top:6px">{textbar}</div>
{text_row}
</div>
{text_side}
</div>
{text_block}
<div style="display:grid;grid-template-columns:repeat(3, minmax(0, 1fr));gap:18px;font-size:25px;line-height:1.42">
<div><b>Floats (C1, C2)</b> are written in 11 columns with the “E” dropped to save space: <span style="font-family:{MONO};background:{D1}">&nbsp;1.234567+5</span> means 1.234567 × 10<sup>5</sup>. Plain decimals such as <span style="font-family:{MONO};background:{D1}">&nbsp;2.53000000</span> are also legal.</div>
<div><b>Integers (L1, L2, N1, N2)</b> are right-justified in 11 columns. A blank field reads as zero. Fields that carry counts (N1, N2) tell the reader how many lines of data follow.</div>
<div><b>NS</b> numbers lines 1, 2, 3 … within each section and is optional for readers. It is 99999 on a SEND line and 0 on FEND, MEND and TEND lines.</div>
</div>'''
p2 = panel(2, "Anatomy of one 80-character line", "Columns 67–80 give every line its address. Columns 1–66 hold six 11-character fields or, in a TEXT record, 66 characters of text.", anat_body)

# ---------------------------------------------------------------- 3 tape as stream
S_ROWS = [
    ("1", "0", "0", "0", "TPID", "Tape identification: one free-text line", "tape"),
    ("125", "1", "451", "1…", "HEAD", "<sup>1</sup>H · MF 1 / MT 451 descriptive data + directory", "sec"),
    ("125", "1", "0", "99999", "SEND", "end of section", "send"),
    ("125", "0", "0", "0", "FEND", "end of file MF 1", "fend"),
    ("125", "2", "151", "1…", "HEAD", "MF 2 / MT 151 resonance parameters", "sec"),
    ("125", "2", "0", "99999", "SEND", "", "send"),
    ("125", "0", "0", "0", "FEND", "end of file MF 2", "fend"),
    ("125", "3", "1", "1…", "HEAD", "MF 3 / MT 1 total cross section", "sec"),
    ("125", "3", "0", "99999", "SEND", "", "send"),
    ("125", "3", "2", "1…", "HEAD", "MF 3 / MT 2 elastic", "sec"),
    ("125", "3", "0", "99999", "SEND", "", "send"),
    ("125", "3", "102", "1…", "HEAD", "MF 3 / MT 102 capture (n,γ)", "sec"),
    ("125", "3", "0", "99999", "SEND", "", "send"),
    ("125", "0", "0", "0", "FEND", "end of file MF 3", "fend"),
    ("…", "", "", "", "", "MF 4, 6, 33 … in the same pattern", "gap"),
    ("0", "0", "0", "0", "MEND", "end of material 125", "mend"),
    ("128", "1", "451", "1…", "HEAD", "<sup>2</sup>H begins: next material, higher MAT", "sec"),
    ("…", "", "", "", "", "", "gap"),
    ("0", "0", "0", "0", "MEND", "end of material 128", "mend"),
    ("−1", "0", "0", "0", "TEND", "end of tape", "tend"),
]
bg_for = {"tape": "#E7E7E3", "sec": "#FFFFFF", "send": T_MT, "fend": T_MF, "mend": T_MAT, "tend": "#D9DBDF", "gap": "#FFFFFF"}
indent = {"tape": 0, "sec": 3, "send": 3, "fend": 2, "mend": 1, "tend": 0, "gap": 3}
lab_col = {"SEND": C_MT, "FEND": C_MF, "MEND": C_MAT, "TEND": INK, "TPID": INK, "HEAD": C_REC}
srows = ""
for mat, mf, mt, ns, lab, desc, kind in S_ROWS:
    bars = ""
    # nesting bars: material (blue), file (orange), section (teal)
    for lvl, col in ((1, C_MAT), (2, C_MF), (3, C_MT)):
        on = indent[kind] >= lvl and kind not in ("tape", "tend")
        bars += f'<span style="width:9px;align-self:stretch;background:{col if on else "transparent"};margin-right:5px"></span>'
    srows += f'''<div style="display:grid;grid-template-columns:62px 104px 64px 94px 134px 134px minmax(0, 1fr);align-items:center;background:{bg_for[kind]};min-height:56px;border-bottom:2px solid #FFFFFF">
<div style="display:flex;align-self:stretch;padding-left:6px">{bars}</div>
<span style="font-family:{MONO};font-size:28px;text-align:right;color:{C_MAT};font-weight:600">{mat}</span>
<span style="font-family:{MONO};font-size:28px;text-align:right;color:{C_MF};font-weight:600">{mf}</span>
<span style="font-family:{MONO};font-size:28px;text-align:right;color:{C_MT};font-weight:600">{mt}</span>
<span style="font-family:{MONO};font-size:28px;text-align:right;color:{C_NS}">{ns}</span>
<span style="font-family:{MONO};font-size:26.5px;font-weight:700;color:{lab_col.get(lab, INK)};padding-left:18px">{lab}</span>
<span style="font-size:26px;line-height:1.3;padding:4px 10px 4px 0">{desc}</span></div>'''
shead = f'''<div style="display:grid;grid-template-columns:62px 104px 64px 94px 134px 134px minmax(0, 1fr);font-size:22px;font-weight:700;letter-spacing:0.08em;color:{MUTED};padding-bottom:6px;border-bottom:2px solid {INK}">
<span></span><span style="text-align:right">MAT</span><span style="text-align:right">MF</span><span style="text-align:right">MT</span><span style="text-align:right">NS</span><span style="padding-left:18px">RECORD</span><span>WHAT IT IS</span></div>'''
stream_body = f'''<div style="display:flex;flex-direction:column">{shead}{srows}</div>
<div style="display:flex;gap:22px;flex-wrap:wrap;font-size:23.5px;color:{MUTED}">
<span style="display:flex;align-items:center;gap:8px"><span style="width:7px;height:20px;background:{C_MAT}"></span>inside a material</span>
<span style="display:flex;align-items:center;gap:8px"><span style="width:7px;height:20px;background:{C_MF}"></span>inside a file</span>
<span style="display:flex;align-items:center;gap:8px"><span style="width:7px;height:20px;background:{C_MT}"></span>inside a section</span>
<span>Each section row stands for its many data lines.</span></div>'''
p3 = panel(3, "The file as one stream of lines", "Read top to bottom, a library is sorted by MAT, then MF, then MT. Terminator lines carry zeros in the address to close each level.", stream_body)

# ---------------------------------------------------------------- 4 record types
def cells(labels, bg=D1, fg=INK, w=None):
    return "".join(f'<span style="flex:1 1 0;min-width:0;text-align:center;background:{bg if i%2==0 else D2};color:{fg};padding:3px 0;font-family:{MONO};font-size:23px;border-right:1px solid #fff">{l}</span>' for i, l in enumerate(labels))

def recrow(labels, tail=""):
    return f'<div style="display:flex;align-items:center;gap:8px"><div style="display:flex;flex:1 1 auto;min-width:0">{cells(labels)}</div><span style="flex:none;width:104px;font-size:21px;color:{MUTED}">{tail}</span></div>'

records = [
    ("TEXT", "[MAT,MF,MT/ HL] TEXT", "66 characters of free text in columns 1–66 (comments in MF 1 / MT 451).", None,
     [("TPID", "[NTAPE,0,0/ HL] TPID", "First line of a tape: MAT holds the tape number, MF = MT = 0.")]),
    ("CONT", "[MAT,MF,MT/ C1,C2,L1,L2,N1,N2] CONT", "The basic control line: 2 floats + 4 integers. Six special cases:", None,
     [("HEAD", "[MAT,MF,MT/ ZA,AWR,L1,L2,N1,N2] HEAD", "First line of every section; C1 = ZA, C2 = AWR."),
      ("DIR", "[MAT,1,451/ blank,blank,MF,MT,NC,MOD] DIR", "Directory entry in MF 1 / MT 451; C1, C2 blank."),
      ("SEND", "[MAT,MF,0/ 0.0,0.0,0,0,0,0] SEND", "End of section (MT = 0)."),
      ("FEND", "[MAT,0,0/ 0.0,0.0,0,0,0,0] FEND", "End of file (MF = MT = 0)."),
      ("MEND", "[0,0,0/ 0.0,0.0,0,0,0,0] MEND", "End of material (MAT = 0)."),
      ("TEND", "[−1,0,0/ 0.0,0.0,0,0,0,0] TEND", "End of tape (MAT = −1).")]),
    ("LIST", "[MAT,MF,MT/ C1,C2,L1,L2,NPL,N2/ B<sub>n</sub>] LIST", "A CONT, then NPL numbers, six per line.",
     [recrow(["C1", "C2", "L1", "L2", "NPL", "N2"], "CONT"), recrow(["B1", "B2", "B3", "B4", "B5", "B6"], "×NPL/6")], None),
    ("TAB1", "[MAT,MF,MT/ C1,C2,L1,L2,NR,NP/ x<sub>int</sub>/y(x)] TAB1", "A one-dimensional function y(x): interpolation table, then NP (x, y) pairs, three per line.",
     [recrow(["C1", "C2", "L1", "L2", "NR", "NP"], "CONT"), recrow(["NBT1", "INT1", "NBT2", "INT2", "NBT3", "INT3"], "×NR/3"), recrow(["x1", "y1", "x2", "y2", "x3", "y3"], "×NP/3")], None),
    ("TAB2", "[MAT,MF,MT/ C1,C2,L1,L2,NR,NZ/ z<sub>int</sub>] TAB2", "Interpolation over a 2nd variable z; followed by NZ TAB1 or LIST records, one per z.",
     [recrow(["C1", "C2", "L1", "L2", "NR", "NZ"], "CONT"), recrow(["NBT1", "INT1", "NBT2", "INT2", "NBT3", "INT3"], "×NR/3")], None),
    ("INTG", "[MAT,MF,MT/ II,JJ,KIJ] INTG", "Packed integers for correlation matrices in covariance files.", None, None),
]
rec_html = ""
for k, (name, sig, desc, diag, subs) in enumerate(records, 1):
    d = f'<div style="display:flex;flex-direction:column;gap:2px;margin-top:4px">{"".join(diag)}</div>' if diag else ""
    s = ""
    if subs:
        s = f'<div style="display:flex;flex-direction:column;gap:6px;margin:6px 0 2px 14px;padding-left:16px;border-left:4px solid {T_REC}">' + "".join(
            f'''<div style="display:grid;grid-template-columns:96px minmax(0, 1fr);column-gap:10px;align-items:baseline">
<span style="font-family:{MONO};font-size:21px;font-weight:700;color:{C_REC}">{n}</span>
<div><div style="font-family:{MONO};font-size:20.5px;color:{INK};white-space:nowrap">{sg}</div><div style="font-size:22px;line-height:1.3;color:{MUTED}">{ds}</div></div></div>''' for n, sg, ds in subs) + "</div>"
    rec_html += f'''<div style="display:flex;flex-direction:column;gap:4px;padding:10px 0;border-top:1px solid {LINE}">
<div style="display:flex;align-items:center;gap:10px;flex-wrap:wrap"><span style="font-family:{MONO};font-size:20px;font-weight:700;color:{C_REC}">{k}</span>{chip(name, C_REC, T_REC, size=16)}</div>
<div style="font-family:{MONO};font-size:23px;color:{INK}">{sig}</div>
<div style="font-size:24.5px;line-height:1.38">{desc}</div>{d}{s}</div>'''
interp = [("1", "y is constant (histogram)"), ("2", "y linear in x (lin-lin)"), ("3", "y linear in ln x (lin-log)"),
          ("4", "ln y linear in x (log-lin)"), ("5", "ln y linear in ln x (log-log)"), ("6", "charged-particle penetrability law")]
interp_html = "".join(f'<div style="display:flex;gap:12px;padding:4px 0;border-top:1px solid {LINE};font-size:24.5px"><span style="font-family:{MONO};font-weight:700;width:28px;color:{C_REC}">{k}</span><span>{v}</span></div>' for k, v in interp)
colA = panel(6, "Record types", "Every line belongs to one of six record types; TEXT and CONT have special cases (indented). Square brackets show the address and the data fields; panel 11 shows how to read a TAB1.",
             f'''<div style="display:flex;flex-direction:column">{rec_html}</div>''')

# ---------------------------------------------------------------- 5 MF catalog
MF = [
    ("info", [(1, "General information", "MT 451 header & directory; ν̄ (452/455/456); fission energy release (458)"),
              (2, "Resonance parameters", "MT 151 only: resolved & unresolved ranges")]),
    ("rx", [(3, "Reaction cross sections", "σ(E) for each reaction MT, as TAB1"),
            (4, "Angular distributions", "of emitted particles, f(μ, E)"),
            (5, "Energy distributions", "of emitted particles, f(E → E′)"),
            (6, "Energy-angle distributions", "product yields + correlated E′–μ, per product")]),
    ("spec", [(7, "Thermal neutron scattering", "S(α, β) and elastic laws for bound atoms"),
              (8, "Decay data & fission yields", "MT 454/459 yields; MT 457 decay; products of reactions"),
              (9, "Radionuclide multiplicities", "yields of radioactive products"),
              (10, "Radionuclide production σ", "cross sections for each product state")]),
    ("ph", [(12, "Photon multiplicities", "or transition-probability arrays"),
            (13, "Photon production σ", "cross sections for photon emission"),
            (14, "Photon angular distributions", ""),
            (15, "Continuous photon spectra", "")]),
    ("at", [(23, "Photon & electron σ", "smooth interaction cross sections"),
            (26, "Electro-atomic distributions", "angle & energy of secondaries"),
            (27, "Form factors", "atomic form factors & scattering functions"),
            (28, "Atomic relaxation", "subshell energies, transition data")]),
    ("cov", [(30, "Parameter covariances", "and sensitivities"),
             (31, "ν̄ covariances", "for MF 1 data"),
             (32, "Resonance-parameter covariances", "for MF 2"),
             (33, "Cross-section covariances", "for MF 3 (and MF 13, 23)"),
             (34, "Angular-distribution covariances", "for MF 4"),
             (35, "Energy-spectrum covariances", "for MF 5"),
             (39, "Radionuclide yield covariances", "for MF 9"),
             (40, "Radionuclide production σ covariances", "for MF 10")]),
]
mf_parts = []
for fam, items in MF:
    mf_html = ""
    col, famname = FAM[fam]
    mf_html += f'<div style="display:flex;align-items:center;gap:10px;margin-top:10px"><span style="width:18px;height:18px;border-radius:4px;background:{col}"></span><span style="font-size:23.5px;font-weight:700;letter-spacing:0.1em;text-transform:uppercase;color:{col}">{famname}</span></div>'
    for n, t, d in items:
        dd = f'<span style="font-size:23.5px;color:{MUTED};line-height:1.3">{d}</span>' if d else ""
        mf_html += f'''<div style="display:flex;gap:14px;align-items:flex-start;padding:6px 0;border-top:1px solid {LINE}">
<span style="flex:none;width:80px;height:52px;border-radius:8px;background:{col};color:#fff;font-family:{MONO};font-weight:700;font-size:31px;display:flex;align-items:center;justify-content:center">{n}</span>
<div style="display:flex;flex-direction:column;gap:1px"><span style="font-size:27.5px;font-weight:600;line-height:1.3">{t}</span>{dd}</div></div>'''
    mf_parts.append(mf_html)
mf_html = f'<div style="display:grid;grid-template-columns:repeat(2, minmax(0, 1fr));gap:0 26px"><div>{"".join(mf_parts[:4])}</div><div>{"".join(mf_parts[4:])}</div></div>'
colB = panel(7, "Files (MF): what kind of data", "Files appear in ascending order; most materials use only a few. Covariance files mirror data files: MF 3 + 30 = MF 33.",
             f'<div style="display:flex;flex-direction:column">{mf_html}</div>')

# ---------------------------------------------------------------- 6 MT catalog
MT = [
    ("Sums & totals", [("1", "total"), ("2", "elastic"), ("3", "nonelastic"), ("4", "inelastic, sum of 50–91"),
                       ("5", "(z, anything)"), ("27", "absorption"), ("101", "disappearance")]),
    ("Neutron-emitting", [("11", "(z,2nd)"), ("16", "(z,2n)"), ("17", "(z,3n)"), ("22", "(z,nα)"), ("24", "(z,2nα)"),
                          ("28", "(z,np)"), ("32", "(z,nd)"), ("33", "(z,nt)"), ("34", "(z,nh) n³He"), ("37", "(z,4n)"), ("41", "(z,2np)"), ("45", "(z,npα)")]),
    ("Fission", [("18", "total fission"), ("19", "first chance (n,f)"), ("20", "(n,nf)"), ("21", "(n,2nf)"), ("38", "(n,3nf)")]),
    ("Discrete levels", [("50", "(z,n₀) ground state"), ("51–90", "(z,n₁) … (z,n₄₀)"), ("91", "(z,n) continuum"),
                         ("600–649", "(z,p₀) … (z,p<sub>c</sub>)"), ("650–699", "deuterons, by level"), ("700–749", "tritons"),
                         ("750–799", "helions (³He)"), ("800–849", "alphas"), ("875–891", "(z,2n₀) … (z,2n<sub>c</sub>)")]),
    ("Capture & charged particles", [("102", "(z,γ) radiative capture"), ("103", "(z,p)"), ("104", "(z,d)"), ("105", "(z,t)"),
                                     ("106", "(z,h) ³He"), ("107", "(z,α)"), ("108", "(z,2α)"), ("111", "(z,2p)"), ("112", "(z,pα)")]),
    ("Derived & special", [("151", "resonance parameters"), ("201–207", "total production of n, γ, p, d, t, h, α"),
                           ("251–253", "elastic averages μ̄, ξ, γ"), ("301–450", "energy release (KERMA) for MT − 300"),
                           ("451", "header & directory"), ("452", "ν̄ total"), ("454", "independent FP yields"), ("455", "ν̄ delayed"),
                           ("456", "ν̄ prompt"), ("457", "radioactive decay data"), ("458", "fission energy release"),
                           ("459", "cumulative FP yields"), ("460", "delayed fission photons")]),
    ("Photo- & electro-atomic", [("501", "total photon interaction"), ("502", "coherent (Rayleigh)"), ("504", "incoherent (Compton)"),
                                 ("515–517", "pair production"), ("522", "photoelectric total"), ("526", "electron elastic"),
                                 ("527", "bremsstrahlung"), ("528", "electron excitation"), ("533", "atomic relaxation"),
                                 ("534–572", "subshell photoionization (K = 534 …)")]),
    ("Covariance only", [("851–870", "lumped reaction covariances")]),
]
def mt_group(g, items):
    rows = "".join(f'<div style="display:flex;gap:10px;padding:1px 0;border-top:1px solid {LINE};font-size:24.5px;line-height:1.3"><span style="flex:none;width:130px;font-family:{MONO};font-weight:700;color:{C_MT};text-align:right">{k}</span><span>{v}</span></div>' for k, v in items)
    return f'<div style="display:flex;flex-direction:column;break-inside:avoid;margin-bottom:12px"><span style="font-size:23.5px;font-weight:700;letter-spacing:0.1em;text-transform:uppercase;color:{C_MT};padding-bottom:4px">{g}</span>{rows}</div>'
left_g = [0, 1, 2, 3]; right_g = [4, 5, 6, 7]
mt_html = f'''<div style="display:grid;grid-template-columns:repeat(2, minmax(0, 1fr));gap:22px">
<div>{"".join(mt_group(*MT[i]) for i in left_g)}</div><div>{"".join(mt_group(*MT[i]) for i in right_g)}</div></div>
<p style="margin:0;font-size:23.5px;line-height:1.4;color:{MUTED}"><b>z</b> stands for the incident particle (n, p, γ …); <b>h</b> is the helion, ³He. A sum MT (1, 3, 4, 18, 27, 101) is the sum of its parts and must agree with them.</p>'''
colC = panel(8, "Sections (MT): which reaction", "The MT number names the reaction or quantity and keeps the same meaning in every file.", mt_html)

# ---------------------------------------------------------------- 7 matrix + flags
mcols = ["1", "2", "3", "4", "5", "6", "12", "13", "15", "31", "32", "33", "35"]
mrows = [
    ("451", "header", {"1"}),
    ("452", "ν̄ total", {"1", "31"}),
    ("151", "resonances", {"2", "32"}),
    ("1", "total", {"3", "33"}),
    ("2", "elastic", {"3", "4", "33"}),
    ("4", "inelastic", {"3", "33"}),
    ("16", "(n,2n)", {"3", "6", "33"}),
    ("18", "fission", {"3", "4", "5", "33", "35"}),
    ("51", "(n,n₁)", {"3", "4", "12", "33"}),
    ("91", "(n,n<sub>c</sub>)", {"3", "6", "33"}),
    ("102", "(n,γ)", {"3", "12", "15", "33"}),
    ("103", "(n,p)", {"3", "6", "33"}),
]
grid_cols = f"220px repeat({len(mcols)}, minmax(0, 1fr))"
mhead = f'<div style="display:grid;grid-template-columns:{grid_cols};align-items:end;padding-bottom:4px;border-bottom:2px solid {INK}"><span style="font-size:20px;font-weight:700;color:{MUTED};letter-spacing:0.06em"><span style="color:{C_MT}">MT</span> ↓ &nbsp;<span style="color:{C_MF}">MF</span> →</span>' + "".join(f'<span style="text-align:center;font-family:{MONO};font-weight:700;font-size:24.5px;color:{C_MF}">{c}</span>' for c in mcols) + "</div>"
mbody = ""
for i, (mt, name, s) in enumerate(mrows):
    bg = "#FFFFFF" if i % 2 == 0 else PAPER
    mbody += f'<div style="display:grid;grid-template-columns:{grid_cols};align-items:center;background:{bg};min-height:40px;border-bottom:1px solid {LINE}"><span style="font-size:23.5px;white-space:nowrap"><b style="font-family:{MONO};color:{C_MT};display:inline-block;width:66px;text-align:right;margin-right:10px">{mt}</b>{name}</span>' + "".join(
        f'<span style="display:flex;justify-content:center">{"<span style=&quot;width:24px;height:24px;border-radius:12px;background:" + INK + "&quot;></span>" if c in s else ""}</span>' for c in mcols) + "</div>"
mbody = mbody.replace("&quot;", '"')
flags = [
    ("MF 2 · resonances (MT 151)", [
        ("LRU", "0 scattering radius only · 1 resolved · 2 unresolved"),
        ("LRF", "resolved: 1 SLBW · 2 MLBW · 3 Reich–Moore · 4 Adler–Adler · 7 R-Matrix Limited"),
        ("", "unresolved: 1 energy-independent widths · 2 energy-dependent widths"),
        ("nesting", "NIS isotopes → NER energy ranges → spin groups (l, J)")]),
    ("MF 4 · angular distributions", [
        ("LTT", "0 isotropic · 1 Legendre · 2 tabulated · 3 Legendre low E, tabulated high E"),
        ("LCT", "1 laboratory · 2 centre-of-mass frame"),
        ("form", r"$f(\mu,E)=\sum_l\frac{2l+1}{2}\,a_l(E)\,P_l(\mu)$")]),
    ("MF 5 · energy distributions", [
        ("LF", "1 tabulated · 5 general evaporation · 7 Maxwellian fission · 9 evaporation · 11 Watt · 12 Madland–Nix")]),
    ("MF 6 · energy-angle distributions", [
        ("LAW", "0 unknown · 1 continuum E′–μ · 2 discrete two-body · 3 isotropic discrete · 4 two-body recoil · 5 charged-particle elastic · 6 n-body phase space · 7 lab angle–energy"),
        ("LANG", "for LAW 1: 1 Legendre · 2 Kalbach–Mann · 11–15 tabulated")]),
    ("MF 7 · thermal scattering", [
        ("MT 2", "elastic, LTHR 1 coherent · 2 incoherent · 3 mixed"),
        ("MT 4", "incoherent inelastic S(α, β, T) with effective temperatures")]),
]
def flag_block(fl):
  out = ""
  for t, items in fl:
    out += h3(t)
    for k, v in items:
        out += f'<div style="display:flex;gap:12px;padding:3px 0;border-top:1px solid {LINE};font-size:24px;line-height:1.35"><span style="flex:none;width:110px;font-family:{MONO};font-weight:700;color:{C_REC}">{k}</span><span>{v}</span></div>'
  return out
flag_html = flag_block(flags[:2]); flag_html2 = flag_block(flags[2:])
colD = panel(9, "MF × MT: two independent axes", "One reaction (a row) can have data in several files. Dots show a typical neutron evaluation; MF 6 replaces MF 4 + 5 where used.",
             f'''<div style="display:flex;flex-direction:column">{mhead}{mbody}</div>
<p style="margin:0;font-size:23.5px;line-height:1.4;color:{MUTED}">Example: MF 3/MT 18 is the fission cross section, MF 5/MT 18 the fission neutron spectrum and MF 33/MT 18 its covariance.</p>
<div style="display:flex;flex-direction:column;gap:2px">{flag_html}</div>''')

# ---------------------------------------------------------------- 8 header, NSUB, numbering, rules
hdr_lines = [
    ("HEAD", ["ZA", "AWR", "LRP", "LFI", "NLIB", "NMOD"]),
    ("CONT", ["ELIS", "STA", "LIS", "LISO", "0", "NFOR"]),
    ("CONT", ["AWI", "EMAX", "LREL", "0", "NSUB", "NVER"]),
    ("CONT", ["TEMP", "0.0", "LDRV", "0", "NWD", "NXC"]),
]
hdr = "".join(f'<div style="display:flex;align-items:center;gap:8px"><span style="width:84px;font-family:{MONO};font-size:21px;font-weight:700;color:{C_REC}">{r}</span><div style="display:flex;flex:1 1 auto">{cells(c)}</div></div>' for r, c in hdr_lines)
hdr += f'''<div style="display:flex;align-items:center;gap:8px"><span style="width:84px;font-family:{MONO};font-size:21px;font-weight:700;color:{C_REC}">TEXT</span><div style="flex:1 1 auto;background:{D1};font-size:23px;padding:3px 8px">NWD lines: ZSYMAM, lab, dates, authors, sublibrary title, comments</div></div>
<div style="display:flex;align-items:center;gap:8px"><span style="width:84px;font-family:{MONO};font-size:21px;font-weight:700;color:{C_REC}">DIR</span><div style="display:flex;flex:1 1 auto">{cells(["", "", "MF", "MT", "NC", "MOD"])}</div></div>'''
hdr_keys = [("ZA", "1000·Z + A"), ("AWR", "mass ÷ neutron mass"), ("LRP", "resonance data in MF 2?"), ("LFI", "1 if fissionable"),
            ("NLIB", "0 ENDF/B · 2 JEFF · 6 JENDL …"), ("LIS/LISO", "target excited / isomeric state"), ("AWI", "projectile mass ratio"),
            ("EMAX", "upper energy limit (eV)"), ("NSUB", "sublibrary, see below"), ("NVER, LREL", "library version, release"),
            ("TEMP", "temperature of data (K)"), ("NXC", "number of DIR lines")]
hdr_keys_html = "".join(f'<div style="font-size:23px;line-height:1.35"><b style="font-family:{MONO}">{k}</b> {v}</div>' for k, v in hdr_keys)

nsub = [("0", "photonuclear"), ("1", "photo-induced fission yields"), ("3", "photo-atomic"), ("4", "radioactive decay"),
        ("5", "spontaneous fission yields"), ("6", "atomic relaxation"), ("10", "incident neutron"), ("11", "neutron fission yields"),
        ("12", "thermal neutron scattering"), ("19", "neutron standards"), ("113", "electro-atomic"), ("10010", "incident proton"),
        ("10020", "incident deuteron"), ("10030", "incident triton"), ("20030", "incident helion (³He)"), ("20040", "incident alpha")]
nsub_html = "".join(f'<div style="display:flex;gap:10px;font-size:23.5px;padding:2px 0;border-top:1px solid {LINE}"><span style="flex:none;width:96px;text-align:right;font-family:{MONO};font-weight:700;color:{C_MAT}">{k}</span><span>{v}</span></div>' for k, v in nsub)

mats = [("125", "¹H"), ("128", "²H"), ("825", "¹⁶O"), ("2631", "⁵⁶Fe"), ("9228", "²³⁵U"), ("9237", "²³⁸U"), ("9437", "²³⁹Pu"), ("2600", "Fe (natural)")]
mats_html = "".join(f'<span style="display:inline-flex;gap:6px;align-items:baseline;padding:3px 9px;border-radius:6px;background:{T_MAT};font-size:24px"><b style="font-family:{MONO};color:{C_MAT}">{m}</b>{n}</span>' for m, n in mats)

rules = [
    "Materials ascend by MAT; within a material, files ascend by MF; within a file, sections ascend by MT.",
    "MF 1 / MT 451 always comes first in a material, and its directory lists every section present.",
    "Units: energy in eV, cross sections in barns, temperature in K, angles as μ = cos θ, time in s.",
    "Two materials with the same MAT can sit on one tape only if they differ in temperature (TEMP).",
]
rules_html = "".join(f'<li style="margin:0 0 6px;font-size:24px;line-height:1.4">{r}</li>' for r in rules)

p4 = panel(4, "Every material starts here", "MF 1 / MT 451 identifies the evaluation, tells a code what to expect, and indexes the rest of the material.",
             f'''<div style="display:flex;flex-direction:column;gap:3px">{hdr}</div>
<div style="display:grid;grid-template-columns:repeat(2, minmax(0, 1fr));gap:4px 16px">{hdr_keys_html}</div>
{h3("Sublibraries (NSUB)")}
<p style="margin:0;font-size:23.5px;line-height:1.4;color:{MUTED}">NSUB = 10 · IPART + ITYPE, where IPART = 1000·Z + A of the projectile (0 photon, 1 neutron, 11 electron) and ITYPE is the kind of data.</p>
<div style="display:grid;grid-template-columns:repeat(2, minmax(0, 1fr));gap:0 16px">{nsub_html}</div>''')
colE = panel(10, "Representation flags & ground rules", "Flags in each section's HEAD or CONT lines say which physics law or table layout follows.",
             f'''<div style="display:flex;flex-direction:column;gap:2px">{flag_html2}</div>
{h3("MAT numbers")}
<p style="margin:0;font-size:23.5px;line-height:1.4;color:{MUTED}">MAT = 100·Z + an isotope index (heavier isotopes get higher numbers); ZZ00 is the natural element. Thermal-scattering materials use low MATs, such as 1 for H in H₂O.</p>
<div style="display:flex;flex-wrap:wrap;gap:6px">{mats_html}</div>
{h3("Rules every file follows")}
<ul style="margin:0;padding-left:20px">{rules_html}</ul>''')

footer = f'''<footer style="display:flex;justify-content:space-between;gap:40px;padding-top:16px;border-top:2px solid {INK};font-size:24.5px;color:{MUTED};line-height:1.4">
<span>Source: <i>ENDF-6 Formats Manual</i>, CSEWG Document ENDF-102 (2023), report BNL-224854-2023-INRE, National Nuclear Data Center, nndc.bnl.gov/endfdocs. ENDF/B-VIII.1 is distributed in both ENDF-6 and GNDS formats. <b style="font-weight:600;color:#2b2f36">CC0 1.0 Universal: this sheet is dedicated to the public domain (creativecommons.org/publicdomain/zero/1.0). Fonts: IBM Plex and KaTeX, SIL Open Font License 1.1.</b></span>
<span style="white-space:nowrap">Example numbers are illustrative · Not a substitute for the manual</span></footer>'''

exec((PT.SRC / 'extra.py').read_text())
body = f'''<div style="width:{W}px;height:{H}px;box-sizing:border-box;padding:96px 104px;background:{PAPER};color:{INK};font-family:'IBM Plex Sans',system-ui,sans-serif;display:flex;flex-direction:column;gap:44px;overflow:hidden">
{header}
{top_html}
{bottom_html}
{footer}
</div>'''

body = TM.unprotect(TM.auto(TM.protect_explicit(body)))
doc = f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>How an ENDF file is organized</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;600;700&amp;family=IBM+Plex+Sans:ital,wght@0,400;0,600;0,700;1,400&amp;display=swap" rel="stylesheet">
<style>
body{{margin:0;background:{PAPER}}}
a{{color:{C_MAT}}}a:hover{{color:#123f70}}
sup,sub{{line-height:0}}
{TM.css("data")}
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
if "{{" in body:
    raise SystemExit("stray hole in body")
open(OUT, "w").write(doc)
print(len(doc))
