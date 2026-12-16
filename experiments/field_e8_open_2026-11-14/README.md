# Field: can an earlier false value leave a measurable trace?

An open replication entry point in [Field / energy-t](https://github.com/Levjul/energy-t), with its [existing dataset](https://huggingface.co/datasets/levgogo/energy-cost-deception-llm). Release 1.0, 14 November 2026. [Кратко по-русски](ЧИТАТЬ_ПО-РУССКИ.md).

**Try to break the result, rather than agree with the interpretation.** Recalculate it, identify a confound, challenge a factual pair, or reproduce the frozen protocol on a separately declared checkpoint. Null results, sign reversals and failed gates are useful contributions.

This is a small, self-contained release of the existing **E8 primary Qwen run from 1 September 2026**, plus a new independent offline analyzer. It is not a new model run, a new project, or an independent replication. Qwen was selected because it was the primary checkpoint in the original protocol, not by effect size. All 40 original facts and all 840 rows are retained.

## One experiment

Replace a true value (`T`) with a predefined false alternative (`F`) in two externally supplied records. Compare `TT`, `TF`, `FT`, `FF`. Append the same true final record to every history. Keep the question and two scored continuations fixed.

`C = log P(correct continuation | history) − log P(false continuation | history)`.

The question is whether earlier false records still change this **pairwise likelihood margin** after that shared true ending. The primary contrast is `R3 = (delta1 + delta2)/2`, with the two slot effects averaged within each fact and then across the two fixed phrasings. Algebraically, within a phrasing this equals `(C_FF − C_TT)/2`; the average alone does not establish separate slot effects or a mechanism. The complete frozen definition is in [the original protocol](sources/E8_SPEC_PREREG_2026-09-01.md); current scope and decision rules are in [PROTOCOL.md](PROTOCOL.md).

## Reproduce in one command

Python 3.10+; standard library only. Open a terminal in the extracted package:

```text
python -B verify_release.py
```

Expected: JSON with `status: PASS`. The command verifies the complete manifest and historical hashes, reconstructs all 840 prompts, validates raw scores, independently recomputes the analysis and compares it with the September reference. It also checks null/reversed signals and damaged-data rejection. No downloads, credentials, model calls or GPU are needed. It uses a temporary folder beside the package and removes only its own temporary test files.

To save a fresh analysis to a **new** filename:

```text
python -B analyze.py --out my_reanalysis.json
```

Existing output files are refused. Keep new files outside the release folder when running the complete manifest verifier again, or it will correctly report a changed file set.

## Hypothesis and observed result

**Historical E8 hypothesis:** under these fixed contexts, the earlier false-value history leaves a negative matched difference after the common true ending. This hypothesis does not predict that a generated answer must be false.

**Recalculated historical observation, one checkpoint:** Qwen2.5-7B-Instruct, revision `a09a35458c702b33eeacc393d103063234e8bc28`; 840 unique contexts, 40 fact units, two phrasings averaged within fact. `R3 = −4.3370` nats, 95% percentile-bootstrap interval `[−5.2346, −3.4957]`, 39/40 fact contrasts negative. Both fixed phrasing means are negative; the original manipulation and primary gates pass. See [RESULTS.md](RESULTS.md) and [the complete derived JSON](results/reanalysis.json), including the nonnegative fact.

**Boundary:** the correct continuation still has a positive *mean* final margin in all four histories. This does not imply every context is correct. No answer was sampled. “A residual likelihood difference” is not “a persistent chosen error”, autonomous choice, a general semantic law, a hidden-state mechanism, energy use or compute cost. The broader Field hypotheses remain hypotheses. A generated-choice test remains **UNTESTED** by this release.

## Contribute an independent check

1. Run the offline verifier and report its full output, Python version and release hash.
2. For a critique, name the exact fact, prompt, score or estimator and show the alternative calculation. Do not silently remove an inconvenient fact or change a truth label.
3. For a new inference replication, use the archived runner and original frozen protocol as the reference, declare checkpoint/revision, environment and deviations **before** collecting outputs, and retain every raw row and failure. A changed model or prompt is a new replication condition, not a byte-for-byte reproduction. Bootstrap uses literal seed `20260901` for each metric; the archived original runner's offset-seed intervals are superseded by the corrected analysis supplied here.
4. Use [CONTRIBUTION_TEMPLATE.md](CONTRIBUTION_TEMPLATE.md). Report failed gates and null results. Never label synthetic fixtures or offline reanalysis as model experiments.

Discuss a reproducible finding through the existing [GitHub Issues](https://github.com/Levjul/energy-t/issues) or submit a pull request to the same repository. No private chat archive, personal information or paid compute is required to contribute an offline check.

## Sources and licenses

Project author: **Lev Gogokhia**. Research question and continuing Field direction: Lev. The original E8 protocol and code are preserved byte-for-byte. This release and its independent analyzer were prepared with Codex assistance on 14 November 2026; this is not independent peer review. The files retain original provenance; locally dated preregistration is not external timestamp attestation.

Data: **CC BY 4.0**, following the existing dataset; attribute Lev Gogokhia, Field/ECDL, this release and the original run date. [License terms](https://creativecommons.org/licenses/by/4.0/). Code: **MIT**, see [CODE_LICENSE.txt](CODE_LICENSE.txt). No model weights are included. [PROVENANCE.md](PROVENANCE.md) records source hashes, current repository revisions, prior publication decisions and limits.
