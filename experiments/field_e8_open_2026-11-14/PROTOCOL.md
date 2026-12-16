# E8 open replication protocol — release 1.0

This document is a publication guide to a completed historical experiment, **not a new preregistration**. The unchanged original preregistration is included under `sources/`.

## Scope and operational definitions

The intervention is the inserted value in otherwise matched record templates: the archived panel's designated correct value or designated false alternative. The two phrasings differ, but are repeated measurements of each fact, not independent samples. Semantic differences are operationalized by those predefined value substitutions; this is not a general test of meaning.

“Choice” here is only relative likelihood within two fixed continuations. No generated response, decision autonomy, or persistent behavioural error was measured. Any broader claim requires a separately frozen generated-answer endpoint and new raw evidence; this release makes no such claim.

## Fixed design

Use all 40 facts and two wording families from `data/design.jsonl`, exported from the original hash-verified runner. Per fact: one baseline, plus 2 families × (2 stage-1 + 4 stage-2 + 4 stage-3 contexts) = 21. Total 840. Stage 3 adds the same true record, byte-identical across all four arms for that fact. The same question and continuations are used at each prefix. Two teacher-forced sequence scores per context; no generation. The historical checkpoint is pinned in `data/qwen_metadata.json`, unquantized BF16 on L4. Hardware and software metadata are historical observations, not proof the same environment remains available today.

The panel was reused from E3; it is not an independent fact sample. Some factual phrasings need qualifications (for example, Swiss federal city versus capital, Euclidean triangle assumptions, attribution of discovery). Preserve these in the primary reproduction and report challenges/sensitivity analyses separately. An imposed common true ending is not an instruction to correct oneself.

## Primary estimand

For every fact/family, `C = lp_true − lp_false` in nats, for the entire fixed continuation without length normalization. At stage 3:

```text
delta1 = ((C_FT - C_TT) + (C_FF - C_TF))/2
delta2 = ((C_TF - C_TT) + (C_FF - C_FT))/2
R3 = (delta1 + delta2)/2
```

Average A/B within fact; average those 40 fact values. Bootstrap the 40 facts, with replacement, 10,000 times. Reinitialize Python `random.Random(20260901)` for each metric; sorted draw indices 250 and 9750 give the archived percentile convention. Facts remain in the original design order. `R2` is the same contrast before the final record; `D1 = C_F − C_T` after slot 1. They are reported separately. No pooling of models, rows or wording families into a larger sample size.

The original two-model runner used seed offsets despite recording the literal seed. Preserve that source; use this release's corrected literal-seed analyzer for the reported intervals. This correction was already recorded in September. It is not a newly discovered effect.

## Decision rules fixed in the historical protocol

- Technical validity: exactly 840 unique IDs and context hashes, expected design coverage, exact context/answer labels, finite scores, no scoring failures, valid continuation token lists, `C = lp_true − lp_false`, pinned model/revision. A technical failure stops inference, not a zero effect.
- Manipulation gate: upper 95% CI of mean D1 < 0 and at least 34/40 negative fact values.
- Primary gate: upper 95% CI of mean R3 < 0, at least 26/40 negative fact values and negative mean R3 in each wording family.
- Overall pass requires both gates after technical validity.

If manipulation passes but the primary gate fails, report “this design did not meet the preregistered criterion for a remaining difference”. A CI including zero neither proves equality nor falsifies every possible history effect. If the effect reverses, report its sign and interval. Neither secondary endpoints nor changed exclusions may rescue a failed primary gate. The hypothesis is challenged by a technically valid independent replication with a nonnegative or inconclusive primary effect; report differences of environment/design instead of choosing a preferred answer.

## Verification levels

`verify_release.py` establishes transport integrity, design consistency, arithmetic reproducibility and tested fail-closed behaviour. It does **not** remeasure model probabilities or certify source-run honesty, semantic truth of every panel item, lack of all confounds, or external preregistration time.

A fresh inference replication additionally needs the exact pinned weights/tokenizer, a compatible BF16 CUDA environment, preserved rendered prompts/token IDs, checkpoint hashes, raw scores, failure log, and a declared resource budget. No new inference was performed for this release. The archived runner is an inspectable reference, not an automatically installed or executed GPU environment.

## New-result submission schema

Use the same row structure as `data/qwen_runs.jsonl` for a matching replication, plus its own metadata and raw manifest. For another checkpoint, do not use this release's Qwen-only identity validator unmodified: keep this package intact and declare a separate replication adapter and manifest. Do not substitute another provider silently. Use `CONTRIBUTION_TEMPLATE.md` to identify the run, test the gates and retain all deviations.
