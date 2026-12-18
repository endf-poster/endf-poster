SPEC = dict(
mf=26, family="at", chapter="26", pages="220–222",
title="Secondary distributions for photo- and electro-atomic data",
purpose="Secondary photons and electrons from electro-atomic reactions, energy given to the atom, and excitation energy transfer. A simplified File 6: product subsections with yield and a LAW (1, 2 or 8).",
chips=[("Based on", "File 6 formats"), ("Products", "ZAP 0 photon · 11 electron"), ("Laws", "1 continuum · 2 two-body · 8 energy transfer"), ("Yield", "always 1"), ("Reactions", "MT 526, 527, 528, 534 …"), ("Cross sections", "File 23")],
blocks=[
("text", "Physics assumptions by reaction", [
 "<b>Elastic (MT=526)</b>: normalized angular distribution of the scattered electron, tabulated (LAW=2, LANG=12) for cosines from −1 to 0.999999. The atom is so heavy that the electron keeps its energy and no energy goes to the atom.",
 "<b>Bremsstrahlung (MT=527)</b>: two subsections. The photon is emitted isotropically with a tabulated spectrum (LAW=1, LANG=1, NA=0); the electron continues straight ahead with an energy loss (LAW=8). Recoil energy is ignored.",
 "<b>Excitation (MT=528)</b>: the incident electron excites outer electrons; the energy transfer is given with LAW=8 and the electron goes straight ahead.",
 "<b>Ionization (MT=534, 535 …)</b>: one section per subshell. Two identical electrons emerge; the lower-energy one is called the “recoil”. With binding energy E<sub>k</sub>, recoil energies span 0 to (E−E<sub>k</sub>)/2 and scattered energies (E−E<sub>k</sub>)/2 to E−E<sub>k</sub>. Only the recoil distribution is given; sample E<sub>r</sub> and set the scattered energy to E − E<sub>k</sub> − E<sub>r</sub>. Both electrons continue in the incident direction; no energy to the atom. E<sub>k</sub> is in the corresponding section of File 23 (EPE; the manual text says “File 3”).",
 "Relaxation of the ionized atom (further X-rays and electrons) is computed from File 28.",
]),
("struct", "Section format", "For bremsstrahlung, the photon subsection comes before the electron.", [
 "[MAT,26, MT/ ZA, AWR, 0, 0, NK, 0]HEAD",
 "  [MAT,26, MT/ ZAP, AWI, 0, LAW, NR, NP/ Eint/ y(E)]TAB1",
 "  <LAW-dependent structure for this product>",
 "  … repeated for the NK subsections …",
 "[MAT,26, MT/ 0.0, 0.0, 0, 0, 0, 0]SEND",
]),
("defs", "Quantities", [
 ("ZA, AWR", "material charge and mass parameters"),
 ("AWI", "projectile mass parameter"),
 ("NK", "subsections: one per product (photon or electron), or one for an energy transfer"),
 ("ZAP", "0 for photons, 11 for electrons"),
 ("LAW", "1 continuum (bremsstrahlung, ionization); 2 two-body angular (elastic); 8 energy transfer (excitation, bremsstrahlung)"),
 ("y(E)", "yield; always 1 here, kept for File 6 consistency"),
 ("ET(E)", "energy transfer in excitation or bremsstrahlung (eV)"),
]),
("struct", "LAW=1 · continuum distribution", "As File 6 LAW=1, but only LANG=1 with NA=0: a plain tabulated energy distribution, no angular dependence.", [
 "[MAT,26, MT/ 0.0, 0.0, LANG, LEP, NR, NE/ Eint]TAB2  # LANG=1",
 "[MAT,26, MT/ 0.0, E1, ND, NA, NW, NEP/ E′1, b0(E1,E′1), …]LIST  # NA=0",
 "… one LIST per incident energy …",
]),
("struct", "LAW=2 · two-body angular distribution", "As File 6 LAW=2, but only LANG 11–15 (linear-linear tabulated); used only for elastic scattering, cosines −1 to 0.99999.", [
 "[MAT,26, MT/ 0.0, 0.0, 0, 0, NR, NE/ Eint]TAB2",
 "[MAT,26, MT/ 0.0, E1, LANG, 0, NW, NL/ (µ, p) pairs]LIST",
 "… one LIST per incident energy …",
]),
("struct", "LAW=8 · energy transfer", "Energy transfer in excitation and energy loss in bremsstrahlung.", [
 "[MAT,26, MT/ 0.0, 0.0, 0, 0, NR, NP/ Eint/ ET(E)]TAB1",
]),
("table", "What each reaction contains", ["MT", "Subsections"], [
 ["526 elastic", "electron (ZAP=11), LAW=2 angular distribution"],
 ["527 bremsstrahlung", "photon (ZAP=0) LAW=1 spectrum; electron LAW=8 energy loss"],
 ["528 excitation", "electron, LAW=8 energy transfer"],
 ["534 … subshell ionization", "recoil electron, LAW=1 spectrum (0 to (E−E<sub>k</sub>)/2)"],
]),
("struct", "Example (manual, carbon, EEDL)", "Start of MT=526 in File 26: yield TAB1 for the electron, then the angular TAB2.", [
 " 6.000000+3 11.9078164   0   0   1   0 60026526",
 " 1.100000+1 5.438673-4   0   2   1   2 60026526",
 "          2          2                   60026526",
 " 1.000000+1 1.000000+0 1.00000+11 1.000000+0 60026526",
 " 0.000000+0 0.000000+0   0   0   1  16 60026526",
 "# ZAP = 11 (electron), AWI = 5.438673e-4, LAW = 2, yield 1.0 from 10 eV to 100 GeV",
]),
],
)
