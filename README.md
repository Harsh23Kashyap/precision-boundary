# Precision Boundary

Research preparation for a tolerance-aware nonlinear constraint workbench, motivated by Sicun Gao, Jeremy Avigad and Edmund Clarke's delta-complete decision framework and the dReal tool.

The first frozen300-attempt authored study is complete and independently checked. Across96 matched SAT scale comparisons, printed midpoint physical targets were met in96scale-aware and96canonical arms versus73fixed-precision arms. Scale-aware precision ties ordinary normalization; no general solver improvement is claimed. See [findings](FINDINGS.md), [protocol](PROTOCOL.md) and [first results](results/first-run). The [interactive workbench](https://harsh23kashyap.github.io/precision-boundary/) replays saved comparisons and provides a separately labeled hypothetical tolerance calculator. It does not run a live solver. The immutable official image reports4.21.06.1; binary/source reproducible-build correspondence remains unproved.

Paper: https://scungao.github.io/papers/delta_complete_decision_procedures.pdf
Tool paper: https://www.cs.cmu.edu/~sicung/papers/dReal.pdf
Upstream: https://github.com/dreal/dreal4


Build and serve the saved application:

```sh
python3 scripts/build_site.py
python3 -m http.server 8080 --directory _site
```

The Pages build verifies all scientific result hashes and uses an explicit11-file runtime allowlist. Local fonts include their license notices. Notes remain in the browser; text and script-free HTML memo exports include saved source IDs. See UI_SPEC.md for the intended interface and audit scope. No scientific inference runs during site build.
