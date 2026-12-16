# E8 — historical scores independently recalculated on 14 November 2026

No new model inference was performed. These are scores recorded on 1 September 2026 for the original primary Qwen checkpoint, not evidence from an independent researcher.

| Metric | Mean, nats | 95% percentile CI | Negative facts |
|---|---:|---|---:|
| D1 | -27.036364 | [-30.170746, -24.046728] | 40/40 |
| R2 | -17.968348 | [-19.492158, -16.435826] | 40/40 |
| R3 | -4.337037 | [-5.234591, -3.495729] | 39/40 |

840 unique contexts; 40 analysis units. Both phrasings are averaged within fact. All three mean/interval/sign summaries agree with the September literal-seed reference within absolute tolerance 1e-10. Technical validity, manipulation gate and primary gate pass for this checkpoint. No claim is made about other checkpoints from this small package.

| Phrasing | Mean D1 | Mean R2 | Mean R3 |
|---|---:|---:|---:|
| A | -21.133210 | -15.195487 | -2.855071 |
| B | -32.939518 | -20.741209 | -5.819003 |

Mean final correct-minus-false margins:

- TT: 28.298467 nats.
- TF: 24.856093 nats.
- FT: 24.591637 nats.
- FF: 19.624393 nats.

These four positive **means** coexist with a negative matched R3. They are not generated-answer accuracy. Every fact remains in the primary analysis, including the nonnegative fact-level R3: **cap_br**. Full fact-level values are in `results/reanalysis.json`.

The supported observation is a residual signed pairwise-likelihood difference after the common true ending, within these fixed records. A persistent chosen error, general semantic mechanism, autonomous self-expansion, energy cost and cross-model generality remain unestablished by this release. No causal claim is made about an internal mechanism. Token length and identity are part of the fixed continuation score; the numbers are not normalized energy or resource costs.

This is a reproducibility result for existing data. It invites an independent inference replication and methodological criticism, including null and reversed outcomes. The reference file also documents four additional historical checkpoints; their raw rows are deliberately outside this minimal one-checkpoint release. Do not treat that reference file as a new verification of all five models.
