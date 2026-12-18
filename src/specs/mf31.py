SPEC = dict(
mf=31, family="cov", chapter="31", pages="248–250",
title="Covariances of the average number of neutrons per fission",
purpose="Variances and covariances of ν̄ total (MT=452), delayed ν̄<sub>d</sub> (MT=455) and prompt ν̄<sub>p</sub> (MT=456) from File 1. Induced-fission formats are those of File 33; spontaneous fission uses energy-free variants.",
chips=[("Sections", "MT 452, 455, 456"), ("Data in", "File 1"), ("Format", "as File 33"), ("Requires", "MF33/MT18 for induced fission"), ("Sum rule", "ν̄ = ν̄<sub>d</sub> + ν̄<sub>p</sub>"), ("Not covered", "decay constants λ<sub>i</sub>")],
blocks=[
("text", "What File 31 holds", [
 "For fissioning materials, the covariances of the average number of neutrons per fission given in File 1: ν̄ (MT=452), ν̄<sub>d</sub> (MT=455) and ν̄<sub>p</sub> (MT=456).",
 "For particle-induced fission ν̄ depends on incident energy (tabulated, or as a polynomial for MT=452 alone), so it behaves like a File 3 cross section and its covariances pose the same problems as File 33.",
 "For spontaneous fission (decay sub-library) the multiplicities are zero-order polynomial terms with no energy dependence, and the formats reflect that.",
]),
("text", "Formats (§31.2)", [
 "<b>Particle-induced fission</b>: MT 452, 455, 456 in File 31 follow the File 33 formats of Section 33.2 exactly (sections, subsections, NC- and NI-type sub-subsections, LB flags).",
 "<b>Spontaneous fission</b>: NC- and NI-type sub-subsections carry no energy variables.",
]),
("struct", "Spontaneous fission: NC-type sub-subsections", "Definitions as in File 33 (§33.2).", [
 "## LTY=0 · derived as a linear combination",
 "[MAT,31, MT/ 0.0, 0.0, 0, LTY, 0, 0]CONT  # LTY=0",
 "[MAT,31, MT/ 0.0, 0.0, 0, 0, 2*NCI, NCI/ {CI, XMTI}]LIST",
 "## LTY=1, 2 or 3 · ratio to a standard",
 "[MAT,31, MT/ 0.0, 0.0, 0, LTY, 0, 0]CONT",
 "[MAT,31, MT/ 0.0, 0.0, MATS, MTS, 4, 1/ (XMFS, XLFSS), (0.0, Weight)]LIST",
]),
("struct", "Spontaneous fission: NI-type sub-subsection", "Only LB=0 and LB=1 are allowed.", [
 "[MAT,31, MT/ 0.0, 0.0, 0, LB, 2, 1/ (0.0, F)]LIST",
 "# F: absolute (LB=0) or relative (LB=1) covariance component",
]),
("formula", "Relation in File 1 (eq. 31.1)", [
 ("Total = delayed + prompt", "ν̄(E) = ν̄<sub>d</sub>(E) + ν̄<sub>p</sub>(E)"),
 ("Consequence", "if one of the three is derived from the other two, it may be given as an NC-type subsection with LTY=0 (“derived redundant”), §33.2.2.1"),
]),
("olist", "Procedures (§31.3)", [
 "All File 33 rules for ordering and completeness (§33.3) apply to sections (MAT,31,452), (MAT,31,455) and (MAT,31,456).",
 "A File 31 section for MT=456 requires one for MT=452.",
 "Any File 31 section (452, 455 or 456) for induced fission requires the fission cross-section covariances (MAT,33,18).",
 "ν̄<sub>d</sub> is much smaller than ν̄<sub>p</sub>: never evaluate it by subtracting ν̄<sub>p</sub> from ν̄.",
 "If MT=452 in File 1 is a polynomial, the covariances apply to its tabular reconstruction versus energy, not to the coefficients.",
 "Covariances between sub-libraries are only possible through File 30; e.g. ν̄ of <sup>252</sup>Cf spontaneous fission cannot be correlated with ν̄(E) of the major fissile materials via NC-type LTY 1–3.",
 "There is no provision for uncertainties of the MT=455 precursor decay constants.",
]),
("table", "File 33 machinery reused here", ["Element", "Meaning (see MF 33 poster)"], [
 ["Section", "HEAD with MTL, NL subsections"],
 ["Subsection", "CONT with XMF1, XLFS1, MAT1, MT1, NC, NI"],
 ["NC-type", "LTY 0 derived; LTY 1–3 ratio to standards"],
 ["NI-type", "LB 0–2, 5–9 explicit covariance patterns"],
 ["LB=0 / 1", "absolute / relative components, energy-binned"],
]),
],
)
