SPEC = dict(
mf=39, family="cov", chapter="0 (Table 4)", pages="12–13, 106",
title="Data covariances for radionuclide production yields",
purpose="Listed among the ENDF-6 file types as covariances for radionuclide production yields, i.e. the multiplicities of File 9. The 2023 manual defines no format or procedures for it: there is no File 39 chapter.",
chips=[("Status", "defined MF number, no format chapter"), ("Covers", "File 9 multiplicities"), ("Convention", "covariance file = data file + 30"), ("Listed in", "Table 4, §3.4"), ("Nearest defined", "File 40 (for File 10)"), ("Alternative", "File 30 parameter covariances")],
blocks=[
("text", "What the manual says", [
 "Table 4 (§0.4.2) lists <b>MF 39</b>: “Data covariances for radionuclide production yields”, between MF 35 (energy distributions) and MF 40 (radionuclide production cross sections).",
 "Section 3.4 lists Files 39 and/or 40 among those that may be present in reaction evaluations describing radioactive products, and in low- and high-energy transport evaluations.",
 "No chapter of the 2023 manual (ENDF-102, BNL-224854-2023-INRE) specifies records, flags or procedures for File 39, and no MF=39 example is given.",
]),
("table", "Where MF 39 sits", ["Data file", "Content", "Covariance file"], [
 ["9", "multiplicities for radioactive nuclide production", "39 (no format defined)"],
 ["10", "production cross sections for radionuclides", "40 (chapter 40)"],
 ["8", "product identification, decay, fission yields", "— (MT 457 spectra have their own LCOV covariances)"],
 ["3", "reaction cross sections", "33"],
]),
("text", "The +30 convention", [
 "Covariance files mirror data files: 31↔1, 32↔2, 33↔3, 34↔4, 35↔5, 40↔10. The File 33 rules refer to the covariances of a referenced cross section as lying in “File (MF1+30)”, which for MF1 = 9 points to File 39. In current practice File 40 and File 33 (with MF1 = 10 references) are the defined routes for activation uncertainties.",
]),
("struct", "For orientation only: the defined File 40 layout", "MF 9 sections have the same shape as MF 10 (one TAB1 per final state LFS), so a File 39 would naturally parallel File 40. This is NOT an MF 39 specification.", [
 "[MAT,40,MT/ ZA, AWR, LIS, 0, NS, 0]HEAD",
 "  [MAT,40,MT/ QM, QI, IZAP, LFS, 0, NL]CONT",
 "    [MAT,40,MT/ XMF1, XLFS1, MAT1, MT1, NC, NI]CONT",
 "    <NC NC-type and NI NI-type blocks as in File 33>",
 "[MAT,40,MT/ 0.0, 0.0, 0, 0, 0, 0]SEND",
]),
("list", "Practical options for multiplicity uncertainties", [
 "Give the product's cross section explicitly in File 10 and its covariances in File 40 (chapter 40), or relate it to File 3 data through File 33 references with MF1 = 10.",
 "Use File 30: parameter covariances with sensitivities, which may reference File 9 sections (chapter 30 lists isomer ratios in File 9 among treatable data).",
 "Document any locally defined MF 39 usage in MF1/MT451, since processing codes cannot rely on a standard format.",
]),
("list", "Sources in the manual", [
 "Table 4, “Definitions of File Types (MF)”, §0.4.2.",
 "§3.4, “Procedures for Incident Neutrons” (evaluation types).",
 "Chapter 33 (File MF1+30 convention) and chapter 40 (File 40 formats).",
 "Chapter 30.1.2 (sensitivities of isomer ratios in File 9).",
]),
],
)
