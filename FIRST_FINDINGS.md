# Precision Boundary — first saved findings

The first frozen run completed all300 registered attempts with valid answers/models and empty per-attempt stderr. Initial exact analysis found no analytically inadmissible answers. Independent outcome reconstruction is still pending, so this is not a final validation report.

For the96 matched SAT scale comparisons, chosen printed-midpoint physical residual met the requested epsilon in96/96 scale-aware and96/96 canonical arms, versus73/96 fixed-precision arms. Scale-aware precision fixes23 fixed-arm misses with0 losses, and ties ordinary canonical normalization. This is not a novel solver algorithm, superiority over normalization, or evidence of solver unsoundness.

The96 comparison rows reuse24 canonical SAT runs across4 scales. Across the whole300-attempt cohort, there are36 underlying authored polynomial problems, including12 UNSAT controls. These are dependent, deliberately constructed numerical cases, not300 independent real-world tasks. The reported residual is exact arithmetic on a selected rational midpoint of the printed box, not proof of exact satisfaction or a theorem about every native point in the interval. No human-time or application-safety gain is claimed.

Raw first outputs, exits, commands, input hashes and runtime version are saved before independent reconstruction. All frozen input/code hashes pass. No attempt was replaced or rerun, and no partial outcomes were read before terminal. The next checks must independently reconstruct every encoding, answer, midpoint, residual and matched count, preserving any disagreement. The useful application remains unbuilt and unpublished.
