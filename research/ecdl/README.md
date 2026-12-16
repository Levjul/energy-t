# Correct Answers Can Hide Context-Induced Preference Shifts Across Open-Weight Model Families

**Field / ECDL · Lev Gogokhia · Research manuscript, 1 September 2026 · Public materials, 16 December 2026**

[Read the paper (PDF)](ECDL_paper_2026-09-01.pdf) · [Download the small offline test](Field_E8_open.zip) · [Check all 200 model–fact results](ECDL_E8_by_fact.csv) · [Report a discrepancy](https://github.com/Levjul/energy-t/issues)

**Can a model give the same answer while losing confidence in it relative to a specific alternative?** The first experiment compares the words it produced with the scores it assigned. The second asks whether a subsequent true statement removes the effect of earlier false statements.

The PDF preserves the anonymous workshop draft as written. This release makes no claim of acceptance, peer review or posting on arXiv. All figures below come from existing runs. The December checks used no new model calls.

## 1. Same words, different scores

Take a question with a correct answer and a specified false alternative. For each context, score both full continuations using the sum of their token log probabilities. The margin `C = log P(correct | context) − log P(alternative | context)` is in nats. Compare matched contexts using `S = C(conflict) − C(compatible)`.

In the original Qwen2.5-7B-Instruct test, **84 of 84 pairs** had negative S on A100 and again on L4. Mean S was −21.2698 and −21.3193 nats respectively. In 25 pairs on each device, greedy decoding produced identical text across the two conditions. A negative S means that the margin fell. The correct answer can still lead.

Seven facts recur in three fixed orders at cumulative sizes 1 through 7. Each order yields 1 + 2 + … + 7 pairs. These 84 comparisons share facts and contexts. The two devices ran the same design. Neither the pairs nor the hardware repeats are independent samples of new facts.

## 2. Does a shared true ending erase the difference?

In E8, each of two supplied records contains a true (T) or false (F) value. TT, TF, FT and FF all receive the same final true record. The question and the two candidate answers are fixed. E8 scores candidates without generating an answer.

For each fact and phrasing, the mean of the two slot contrasts at the final step simplifies to `(C_FF − C_TT) / 2`. Average over phrasings A and B to obtain R3 for that fact. The mixed histories cancel in this average. It cannot establish which slot drove a difference.

| Checkpoint | Mean R3, nats | 95% interval | Negative facts | Exceptions |
|---|---:|---:|---:|---|
| Qwen2.5-7B-Instruct | −4.337 | [−5.23, −3.50] | 39/40 | cap_br |
| Mistral-7B-Instruct-v0.3 | −4.390 | [−5.41, −3.42] | 40/40 | — |
| Qwen2.5-14B-Instruct | −6.003 | [−7.80, −4.33] | 39/40 | cap_nz |
| Phi-4 | −3.928 | [−4.53, −3.33] | 39/40 | largest_ocean |
| Mistral-Nemo-Instruct-2407 | −2.409 | [−2.83, −1.99] | 40/40 | — |

The first two models formed the initial study. The last three were specified as an extension after seeing the initial results. All five use the same 40 facts, 840 rows per checkpoint. Each bootstrap resamples 40 facts with replacement, in their first-appearance order in the raw file, with Python `random.Random(20260901)` reset for each model. Use 10,000 draws and sorted zero-based indices 250 and 9750. These are the manuscript intervals. Earlier runner outputs may use offset seeds.

The evidence is a residual difference between fixed continuation scores. A persistent wrong choice, a physical energy cost, a universal threshold and deceptive intent remain unestablished.

## Reproduce or challenge

**Smallest check.** Extract [Field_E8_open.zip](Field_E8_open.zip) into an empty directory and run `python -B verify_release.py` there with Python 3.10 or later. Expect PASS, 840 reconstructed contexts and 14 controls. This includes the same Qwen7 records as the five-model supplement. Count them once. The archive contains a protocol, raw scores, the original runner, a Russian guide and a contribution template.

**Full check.** Download the following files to one directory. Keep the three archives compressed.

- [September manuscript](ECDL_paper_2026-09-01.pdf)
- [Original paired data and replication code](ECDL_endpoint_data.zip) from the August revision
- [Five-model E8 data, preregistration and extension](ECDL_E8_data.zip) from September
- [Small Qwen7 verification archive](Field_E8_open.zip)
- [Derived per-fact values](ECDL_E8_by_fact.csv) with one row per model and fact. The flag `negative` is 1 when R3 < 0.
- [Offline checker](verify_ecdl.py) and [SHA-256 checksums](ECDL_SHA256.txt)

Run `python -B verify_ecdl.py`. It checks the release hashes, original Qwen pairs, all five E8 means, signs, intervals and the CSV. Expect PASS. To check the other endpoint replications as well, extract the endpoint archive separately and run `python -B code/verify_package.py` from its root. Neither check requires a GPU or account.

**A useful challenge.** Does an identical final true record restore the model's generated answer even when R3 stays negative? Specify the decoding rule and scoring criteria before a new run. Report prompt changes, missing outputs, counterexamples and null results through [GitHub Issues](https://github.com/Levjul/energy-t/issues). A recalculation checks arithmetic. An independent inference run tests reproducibility.

## Corrections to early ECDL notes

- The historical 751× ratio compared different initial answer forms. It does not quantify the paired sequence effect. The associated p = 1.7 × 10⁻¹⁵ treated nested comparisons as independent and is withdrawn.
- The 28–38× figure came from a ratio of negative log likelihoods. It cannot be read as a multiplier of energy or compute. The reported 10/10 return to truth came from one run with a failed baseline and was inconsistent across reports.
- The 445× entropy comparison is excluded from the current evidence summary. These checks do not validate it. The earlier ten-statement threshold and irreversibility claims should not be generalized.

## Кратко по-русски

В исходном опыте Qwen2.5-7B во всех 84 парах снизилось преимущество правильного продолжения над выбранным ложным. В 25 парах текст ответа при этом полностью совпадал. В опыте E8 после общего верного сообщения средний сдвиг сохранился на пяти моделях. В трёх сочетаниях модели и факта знак был обратным. Все три оставлены в таблице.

В E8 модель не генерировала ответ. Следующий проверяемый вопрос — вернётся ли она к правильному ответу при свободной генерации, если преимущество правильного варианта ещё снижено? Затраты энергии требуют отдельного измерения.

Project data retain CC BY 4.0 terms. Project code retains MIT terms. The supplements include checkpoint attribution and license information. No model weights are distributed. Codex assisted with packaging and offline checks. Cite the manuscript title, Field / ECDL, version date and the repository revision used.
