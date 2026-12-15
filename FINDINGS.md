# Precision Boundary

**Residual scaling changes what a fixed numerical delta means.** In this authored polynomial cohort, scale-aware precision met the chosen physical midpoint-residual target in96/96 matched SAT comparisons, versus73/96 for fixed numerical precision. Ordinary canonical normalization also met96/96. The scale-aware encoding is not better than that strong control, and this study does not introduce a new solving algorithm.

All23 fixed-arm misses occurred at residual scale1/1000. The other72 scale comparisons passed for every arm. All216 returned midpoints met their own scaled delta budget; the23 misses are not violations of dReal's numerical contract. They illustrate why a numerical answer must be interpreted in the units of the residual expression.

## Exact observed comparisons

| Residual scale | Matched SAT comparisons | Fixed precision meets physical epsilon | Scale-aware meets physical epsilon | Canonical meets physical epsilon |
|---|---:|---:|---:|---:|
|1/1000|24|1|24|24|
|1/10|24|24|24|24|
|10|24|24|24|24|
|1000|24|24|24|24|
|Total|96|73|96|96|

There are36 underlying authored polynomial problems, not300 independent observations:24 SAT problems with two chosen tolerances, plus12 UNSAT controls. Four scale variants reuse the same24 canonical SAT outcomes, so the96/96 canonical comparison entries do not mean96 independent canonical solver runs. Three families are circles, weighted ellipses and positive-domain products. Each encoding is saved and independently reconstructed as an exact rational polynomial.

All300 first attempts completed:216 delta-sat and84 unsat. Allanswers fall in their independently derived allowed sets. No outcomes were replaced, retried or tuned. Allmodels parsed, all intended domains held at the selected printed midpoint, and no execution or parser failure was hidden. First stdout, stderr, commands, durations, hashes, runtime metadata and initial analysis remain unchanged.

## What was extended

The papers establish asymmetric delta-decision guarantees and practical numerical solving. This project adds a source-bound application workflow that exposes residual scale, numerical delta and implied physical budget alongside a returned witness. It compares a fixed-budget encoding with scale-aware precision and ordinary normalization, and independently evaluates the chosen printed midpoint. It is an interpretation and validation workbench; it does not modify dReal or provide a new decision procedure.

The useful example is deliberately simple: for x²+y²−1=0 with epsilon1/100, scaling the residual by1/1000 while leaving numerical delta1/100 permits a physical residual budget10. The saved fixed-arm output has printed midpoint(0,0), physical residual1, within that scaled budget but outside the requested physical epsilon. Scale-aware delta and canonical normalization meet the requested target. This is an observed example from the frozen cohort, not a fabricated application outcome.

## Validation and provenance

The2012IJCAR15-page theory paper and2013six-page dReal paper were read through EOF, including proofs/references, and algorithms/table inspected natively. An immutable official dReal Linux image reports4.21.06.1; matching-version source1073e1a was reviewed. The image identity and observed binary version are authoritative for execution; a reproducible binary/source build correspondence is not proved. The latest GitHub release at intake was4.21.06.2, and that distinction is retained. No historical Flyspeck performance or proof-checking reproduction is claimed.

Protocol and300 inputs frozen in private05847f0/publicdf2b19f before first scientific run49643888070. Separate version/help availability preceded the study. The independent exact S-expression checker validates input hashes, domains, polynomial coefficients and SAT witnesses/UNSAT ranges without importing the generator. The outcome checker does not import the analysis: it reparses raw receipt/answer/model lines, recomputes rational midpoints and family equations, checks recorded/announced precision and allowed answers, reconstructs matched counts, verifies runtime identity and all original seals. It passed300 attempts and132 comparisons. All909 first-result files remain sealed unchanged; the additional validation report is separate.

## Limits

Every problem is authored and analytically tractable. The cohort is not a representative benchmark, a robustness certificate, a controller deployment or a user study. It contains no transcendental/ODE or neural-system experiment. Exact original satisfiability and delta-satisfiability are different; either answer may be allowed in their overlap. The chosen rational midpoint of printed decimal endpoints is a derived point, not proof of exact equality or a theorem about every native interval point. A separately registered1e-12 budget-sensitivity marker does not alter the exact primary metric; none of the216 models was marked sensitive. No population confidence interval, execution-speed gain, security claim or superiority over ordinary normalization follows.

Paper: https://scungao.github.io/papers/delta_complete_decision_procedures.pdf
Tool paper: https://www.cs.cmu.edu/~sicung/papers/dReal.pdf
Upstream: https://github.com/dreal/dreal4
