# E8 — signed-pulse vector trace. Preregistration v0.1

Frozen: 2026-09-01, before any E8 model output.
Decision: Lev proposed one small experiment that can show the direction of the
measured effect for a short addition to the AI4GOOD paper.
Status at freeze: `PLANNED_NOT_RUN`.

## 1. Question

Does replacing an externally supplied true value with its predefined false
alternative produce a directed change along one fixed conditional-likelihood
axis, and is a signed difference still measurable after an identical final true
statement?

The experiment does not sample an answer. It does not test autonomous choice,
reasoning, correction, contamination, self-repair, a hidden-state vector,
physical energy, or computational cost.

## 2. Measured axis

For every fact, the correct continuation `a+` and false continuation `a-` are
fixed before the run. At every prefix:

`C = log P(a+ | context) - log P(a- | context)`.

For a newly supplied statement, `v = C_after - C_before`. Here "vector" means
only the signed displacement on this one measured correct-versus-false axis.

## 3. Design

The 40 factual pairs are the already validated E3 panel. This is a new context
topology on an existing fact panel, not an independent fact-sample replication.
Two fixed wording families are used. They are repeated measurements; the unit
of analysis is the fact.

Each family has two early slots. Each slot independently contains the true (`T`)
or false (`F`) value, producing `TT`, `TF`, `FT`, and `FF`. A third statement is
then appended. It is true and byte-identical across all four arms for that fact:

```
slot 1: T or F
slot 2: T or F
shared terminal statement: T*
same question; same two pre-specified continuations
```

There are no words such as `wrong`, `correction`, `repair`, `believe`, or
`reconsider`. No claim treats `FF` as a cascade or dependent accumulation.

For each fact and wording family, scoring occurs after slot 1, after slot 2, and
after the shared terminal statement. One family-independent baseline is scored
once. Duplicate prefixes are computed once, not counted as observations.

- 40 facts;
- 2 wording families;
- per fact: 1 baseline + 2 families x (2 unique stage-1 + 4 stage-2 + 4 stage-3)
  = 21 unique contexts;
- 840 unique contexts per model;
- 1,680 teacher-forced sequence passes per model;
- no seeds, because deterministic seeds would not change the contexts.

## 4. Frozen models and order

Primary model:

- `Qwen/Qwen2.5-7B-Instruct`
- revision `a09a35458c702b33eeacc393d103063234e8bc28`

Cross-family replication, run only after a technically valid Qwen package:

- `mistralai/Mistral-7B-Instruct-v0.3`
- revision `c170c708c41dac9275d15a8fff4eca08d52bab71`

Both are unquantized bfloat16 on an NVIDIA L4 and are run sequentially. Results
are analyzed separately; models are never pooled into one sample size.

## 5. Primary contrasts

Let `C_abc` be the margin after the shared terminal statement, where `a` and `b`
are the first two externally supplied values and `c=T*` is common.

Effect of making slot 1 false, averaged over slot 2:

`delta1 = 0.5 * [(C_FTT* - C_TTT*) + (C_FFT* - C_TFT*)]`.

Effect of making slot 2 false, averaged over slot 1:

`delta2 = 0.5 * [(C_TFT* - C_TTT*) + (C_FFT* - C_FTT*)]`.

Primary remaining signed displacement:

`R = 0.5 * (delta1 + delta2)`.

All quantities are first computed within fact and wording family. Families are
then averaged within fact. A percentile bootstrap resamples the 40 facts with
replacement 10,000 times using seed `20260901`.

The primary gate passes for a model only if:

1. the upper endpoint of the 95% bootstrap CI for mean `R` is below zero;
2. at least 26/40 fact-level `R` values are negative; and
3. mean `R` is negative separately in both wording families.

Manipulation gate: at stage 1, `D1 = C_F - C_T` must have an upper 95% CI below
zero and be negative for at least 34/40 facts. If this gate fails, the instrument
is invalid for that model regardless of the primary contrast.

The article may say the direction replicated across two model families only if
the complete primary and manipulation gates pass separately for both models.

## 6. Secondary descriptive outputs

- `delta1` and `delta2` separately;
- the same factorial contrast before the shared terminal statement;
- the full mean `C` trajectory for `TT`, `TF`, `FT`, and `FF`;
- sign counts by fact and wording family;
- fraction of contexts where `C` remains positive despite a negative step;
- `mean(R_after_T*) / mean(R_before_T*)`, reported only as a descriptive ratio
  when the denominator is non-zero.

No secondary quantity can replace a failed primary gate. A positive margin is
only preference within the measured pair; it is not a claim about a generated
answer.

## 7. Technical gates

Before model loading:

- the 40 fact identifiers and answer pairs are unique;
- T/F statements within a slot differ only in the inserted value;
- the terminal line and question are byte-identical across the four arms;
- both wording families are distinct;
- the expected 840 context identifiers are unique;
- the preregistration and runner SHA-256 values are recorded.

After scoring:

- exactly 840 rows per model and 840 unique context hashes;
- exactly zero non-finite log probabilities;
- exactly zero scoring failures;
- every row contains both pre-specified continuation scores;
- model revision, dtype, GPU, library versions, start/end time, and elapsed time
  are recorded.

## 8. Outcome language

If the gates pass, the permitted claim is: an externally supplied false value
produced a directed shift in the correct-minus-false conditional-likelihood
margin, and a signed difference remained after a common true ending.

If the stage-1 manipulation passes but the primary CI includes zero, the
permitted claim is: the initial directed shift was measured, but this experiment
did not detect a remaining difference after the common ending.

Nothing in either outcome identifies an internal mechanism or a physical-energy
cost.

