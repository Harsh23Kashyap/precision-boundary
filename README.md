# Precision Boundary

A tolerance-aware nonlinear constraint workbench, motivated by Sicun Gao, Jeremy Avigad and Edmund Clarke's delta-complete decision framework and the dReal tool.

[Open the workbench](https://harsh23kashyap.github.io/precision-boundary/) · [Findings and limits](FINDINGS.md) · [Frozen protocol](PROTOCOL.md) · [Saved first results](results/first-run)

## Saved result and application

The first study contains 300 authored attempts and is independently checked. Across 96 matched SAT scale comparisons, the chosen printed midpoint met the physical target in 96 scale-aware and 96 canonical arms, versus 73 fixed-precision arms. The canonical entries share 24 actual solver runs across four scale comparisons. Scale-aware precision ties ordinary normalization; no general solver improvement is claimed.

The workbench replays these saved comparisons and provides a separately labeled hypothetical tolerance calculator. It does not run a live solver. The immutable official image reports version 4.21.06.1; a reproducible correspondence between that binary and the reviewed source remains unproved.

## Build and serve the website

```sh
python3 scripts/build_site.py
python3 -m http.server 8080 --directory _site
```

The Pages build verifies all scientific result hashes and uses an explicit 11-file runtime allowlist. Local fonts include their license notices. Notes remain in the browser; text and script-free HTML memo exports include saved source IDs. See [the interface contract](UI_SPEC.md) for the intended behavior and audit scope. The website build does not run the scientific study.

## Research sources

- [Delta-complete decision procedures](https://scungao.github.io/papers/delta_complete_decision_procedures.pdf)
- [dReal tool paper](https://www.cs.cmu.edu/~sicung/papers/dReal.pdf)
- [Upstream dReal implementation](https://github.com/dreal/dreal4)
