SPEC = dict(
mf=10, family="spec", chapter="10", pages="192–194",
title="Cross sections for production of radioactive nuclides",
purpose="Explicit activation cross sections σ(E) for producing each final state (LFS) of a radioactive product, e.g. isomers. Redundant with File 3, so excluded from total-cross-section sums. Also the place for sub-actinide and non-neutron-induced fission.",
chips=[("Sections", "one per MT, ascending"), ("Subsections", "one per final state LFS"), ("Record", "one TAB1 per LFS"), ("Called for by", "File 8, LMF=10"), ("Units", "barns vs lab energy (eV)"), ("Covariances", "File 40")],
blocks=[
("text", "What File 10 holds", [
 "Neutron activation cross sections, such as (n,p) and (n,2n), and cross sections for a particular state of a radioactive product, as functions of the laboratory incident particle or photon energy E (eV), with an interpolation scheme between points.",
 "One section per MT in increasing order; within it, one subsection per final state LFS of the daughter. File 10 is allowed only for evaluations of single isotopes.",
]),
("struct", "Section and subsection", "Each section starts with HEAD and ends with SEND; each subsection is one TAB1.", [
 "[MAT, 10, MT/ ZA, AWR, LIS, 0, NS, 0]HEAD",
 "  [MAT, 10, MT/ QM, QI, IZAP, LFS, NR, NP/ Eint/ σ(E)]TAB1",
 "  … NS subsections, one per LFS …",
 "[MAT, 10, 0/ 0.0, 0.0, 0, 0, 0, 0]SEND",
]),
("defs", "Quantities", [
 ("LIS", "level number of the target"),
 ("LFS", "level of the product IZAP: 0 ground, 1 first excited, 2 second excited, …, 98 an unspecified range of final states"),
 ("QM", "mass-difference Q-value (eV), §3.3.2"),
 ("QI", "Q-value for this state: QM minus the isomer's excitation energy; QI = QM for the ground state without intermediate states"),
 ("IZAP", "1000·Z + A of the product, or −1 for fission (or a specific fission product's Z, A)"),
 ("NS", "final states with cross sections for this MT"),
 ("NR, NP, Eint", "interpolation ranges, points (limits: Appendix G) and schemes (§0.5.2)"),
 ("σ(E)", "production cross section in barns"),
]),
("olist", "Procedures (§10.3)", [
 "Cover the whole range from the subsection's threshold to at least 20 MeV; File 10 cross sections cannot share an energy range with File 9 multiplicities.",
 "For negative-Q reactions the first point is the subsection's threshold, with σ = 0 there.",
 "The File 3 total-cross-section mesh must be the union of all File 10 meshes for each MT; keep points to a minimum (NT limit: Appendix G).",
 "File 10 cross sections are redundant: leave them out of the total-cross-section check sum. They must not exceed the File 3 cross section for the same MT.",
 "Enter File 8 data for an MT only once File 10 (or File 9) data exist: every File 8 MT (except 454, 457, 459) with LMF=10 for an LFS needs matching cross sections here.",
]),
("text", "Isomer production (§10.3.1)", [
 "Isomer production cross sections must be given here for File 8 reactions with LMF=10 for that MT and LFS. For reactions represented by File 2 resonance parameters, File 10 cannot be used: use multiplicities in File 6 or File 9.",
 "<b>Example</b>: <sup>93</sup>Nb(n,2n)<sup>92</sup>Nb. Only the cross section for the 10.16-day isomer of <sup>92</sup>Nb appears in File 10 under MT=16 with LIS=0, LFS=1. The full (n,2n) cross section stays in File 3, MT=16, and is the only one transport needs. Energy-dependent multiplicities in File 9 would be an equally valid choice.",
]),
("text", "Sub-actinide and non-neutron-induced fission (§10.3.2)", [
 "When the projectile is not a neutron or the target is not an actinide, the fission cross section may be given in File 10, MT=18. This avoids all the mandatory content of LFI=1 fission evaluations (fission widths, ν̄, prompt fission spectra …).",
 "Then File 3, MT=18 should not be used. In File 10, MT=18 set IZAP = −1 and NS = 1, and fill the corresponding File 8 data. (New in the 2023 manual: fission may be denoted as a “decay product” in MF=10.)",
]),
("formula", "Relations", [
 ("Bound", "σ<sub>MF10</sub>(E; MT, LFS) ≤ σ<sub>MF3</sub>(E; MT)"),
 ("Equivalent File 9 multiplicity", "Y<sub>LFS</sub>(E) = σ<sub>MF10</sub>(E) / σ<sub>MF3</sub>(E)"),
]),
("table", "Related files", ["File", "Role"], [
 ["3", "total reaction cross section for the same MT; File 10 must not exceed it"],
 ["8", "product identification and decay; LMF=10 points here"],
 ["9", "alternative representation as multiplicities"],
 ["40", "covariances of File 10 cross sections"],
]),
],
)
