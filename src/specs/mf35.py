SPEC = dict(
mf=35, family="cov", chapter="35", pages="305–308",
title="Covariances for energy distributions of secondary particles",
purpose="Absolute covariance matrices (LB=7) of the normalized bin probabilities of File 5 secondary-energy spectra, one matrix per broad incident-energy range. Rows and columns must sum to zero because spectra are normalized.",
chips=[("Data in", "File 5 (or angle-integrated File 6)"), ("Pattern", "LB=7, absolute, symmetric"), ("Per section", "NK incident-energy ranges"), ("Not allowed", "cross-range, cross-reaction, cross-file"), ("Constraint", "row sums = 0"), ("2023 change", "collapse procedure aligned with 31, 33")],
blocks=[
("text", "Scope (§35.1)", [
 "Covariances of File 5 energy distributions, normally LAB and normalized. If spectra are correlated with angle and given in File 6, File 35 refers to the angle-integrated distributions; no formats exist for correlated distributions, so energy–angle separability is assumed for uncertainty work.",
 "File 5 data rest on fragmentary experiments, so their uncertainties are highly correlated in incident energy: use only a few matrices per MT, each applying to the complete spectra over a broad incident range, however File 5 splits them into components.",
 "Not allowed: covariances between different incident-energy ranges, between materials or reactions, or with other files (e.g. File 3 or ν̄ in File 1).",
]),
("struct", "Section and subsection", "Subsections cover contiguous incident ranges: E2 of one is E1 of the next.", [
 "[MAT,35,MT/ ZA, AWR, 0, 0, NK, 0]HEAD",
 "  [MAT,35,MT/ E1, E2, LS, LB, NT, NE/ {E′k}, {Fk,k′}]LIST  # LS=1, LB=7",
 "  … NK subsections …",
 "[MAT,35, 0/ 0.0, 0.0, 0, 0, 0, 0]SEND",
]),
("defs", "Quantities", [
 ("NK", "number of subsections (incident-energy ranges)"),
 ("E1, E2", "lowest and highest incident energy of the range"),
 ("LS=1", "matrix symmetric"),
 ("LB=7", "new pattern: like LB=5 but absolute entries, natural for normalized probabilities"),
 ("NT", "entries: NE(NE+1)/2"),
 ("NE", "entries in {E′<sub>k</sub>}, defining NE−1 outgoing-energy bins"),
 ("{E′k}", "outgoing energies: E′<sub>1</sub> the lowest possible at E1, E′<sub>NE</sub> the highest possible at E2 in File 5"),
 ("{Fk,k′}", "covariance matrix by rows from the diagonal: F<sub>1,1</sub>, F<sub>1,2</sub> …; F<sub>2,2</sub> …; F<sub>NE−1,NE−1</sub>"),
]),
("formula", "Definition", [
 ("Covariance of bin probabilities", "Cov(p(E→E′<sub>i</sub>), p(E→E′<sub>j</sub>)) = Σ<sub>k,k′</sub> P<sup>i,k</sup><sub>j,k′</sub> F<sub>k,k′</sub>,  E1 ≤ E ≤ E2"),
 ("Selection", "P picks the term with E′<sub>k</sub> ≤ E′<sub>i</sub> ≤ E′<sub>k+1</sub> and E′<sub>k′</sub> ≤ E′<sub>j</sub> ≤ E′<sub>k′+1</sub> (operators of §33.2)"),
]),
("formula", "Normalization constraint (§35.3)", [
 ("Zero sums", "every row (and column) of F sums to zero; one element per row is redundant but kept as a check"),
 ("Acceptance (eq. 35.1)", "|S<sub>k</sub>| / Y<sub>k</sub> &lt; 10<sup>−5</sup>, with S<sub>k</sub> = Σ<sub>k′</sub> F<sub>k,k′</sub> and Y<sub>k</sub> the bin probability"),
 ("Correction (eq. 35.2)", "F̂<sub>k,k′</sub> = F<sub>k,k′</sub> − S<sub>k</sub>Y<sub>k′</sub> − S<sub>k′</sub>Y<sub>k</sub> + Y<sub>k</sub>Y<sub>k′</sub> Σ<sub>j</sub> S<sub>j</sub>  — also for processed or condensed matrices; approximate, for small deviations only"),
 ("Grouping (eq. 35.3)", "Y<sub>k</sub> are bin probabilities (not averages): merging bins sums them; splitting a broad bin scales by width, Y<sub>Ki</sub> = (ΔE<sub>i</sub>/ΔE<sub>I</sub>) Y<sub>KI</sub>, and covariances scale likewise"),
]),
("list", "Procedures and notes", [
 "F<sub>k,k′</sub> are covariances of the normalized spectral yields Y<sub>k</sub> on the evaluator's grid {E′<sub>k</sub>}.",
 "The 2023 manual adjusted the File 35 collapsing procedure to match Files 31 and 33.",
 "The “hot–cold” secondary-energy uncertainty method of Gerstl et al. can use data stored this way, with a 2 × 2 matrix per incident range (ORNL/RSIC-42, 1978; LA-8333-MS, 1980).",
]),
],
)
