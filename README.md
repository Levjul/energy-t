# ECDL: Energetic and Computational Debt of Lying

Exploratory research on how false information in context affects language-model answers and token probabilities.

Dataset: [Hugging Face](https://huggingface.co/datasets/levgogo/energy-cost-deception-llm) · Interactive Explorer: [HF Space (`ecdl-explorer`)](https://huggingface.co/spaces/levgogo/ecdl-explorer)

Plausible distortions are small factual deviations that appear credible; the term describes a test condition rather than a category of threat.

## Can the same answer hide a shift in preference?

[Read the paper (PDF)](research/ecdl/ECDL_paper_2026-09-01.pdf) · [Study, corrections and protocol](research/ecdl/README.md) · [Browse the Qwen protocol](experiments/field_e8_open_2026-11-14/PROTOCOL.md) · [200 fact-level results](research/ecdl/ECDL_E8_by_fact.csv) · [One-command check (ZIP)](research/ecdl/Field_E8_open.zip)

The original Qwen2.5-7B run showed a smaller margin for the correct continuation in 84/84 matched pairs. In 25 of those pairs the generated text was identical. A separate experiment, E8, found a negative mean shift on five checkpoints after the same final true statement. E8 scored fixed alternatives. It leaves open whether the model would actually choose the wrong answer.

**Independent checks welcome.** Extract the small ZIP and run `python -B verify_release.py` with Python 3.10+. No GPU or account required. [Report a failed check, counterexample or replication](https://github.com/Levjul/energy-t/issues).

The 16 December 2026 release includes the September research manuscript and both data supplements. The earlier 751× and 28–38× figures should not be used as estimates of this effect or of energy consumption.

## Research questions

- How do answers and token probabilities change under explicit false instructions and false contextual statements?
- Which observations depend on the model, factual question, prompt, or available probability data?
- Under what conditions can errors be detected or corrected?

The project also investigates possible links to computational cost. Token log-probabilities alone do not measure energy consumption, execution time, or an intention to deceive.

## Public material

- `research/ecdl/`: September 2026 manuscript (`ECDL_paper_2026-09-01.pdf`), `ECDL_E8_by_fact.csv` (200 fact-level results), and the standalone `Field_E8_open.zip` verification bundle.
- `experiments/`: scripts for roleplay, context-contamination, and the E8 Qwen protocol (`field_e8_open_2026-11-14/`).
- `data/`: recorded outputs from multi-model tests, system-prompt injection and a reasoning-model probe.
- `metrics/delta_r.py`: a token log-probability comparison.
- `docs/`: historical protocol descriptions, terminology and response categories.
- `historical_notes/`: preserved August–September 2026 exploratory working notes and secondary analyses retained verbatim for full provenance (plus [Part 1](vibe_research_part1_en.md)).

## Reading the evidence

The documents record different stages of the project. Earlier numerical summaries and interpretations should be read with their original protocols and data; they are not a single, fully reconciled result set.

For a fixed token and specified contexts, the documented comparison is:

```
δR = logprob(token | contaminated_context) − logprob(token | clean_context)
```

Token identity, position and available log-probabilities matter. Missing probability data must not be treated as a measured zero. The legacy `metrics/delta_r.py` script in the GitHub repository subtracts the log-probabilities of the first generated tokens in two separate responses; these need not be the same token. Its output must not be described as a fixed-token comparison unless token identity is checked. Answer accuracy, probability shifts and physical resource consumption are distinct outcomes.

## Scope and limitations

These are exploratory tests with specific prompts, facts, model versions and providers. A result within one protocol does not establish a universal threshold or ranking of models. A factual error under an instruction does not by itself establish deceptive intent.

Cross-domain comparisons and proposed mechanisms are research leads, not independent validation of these experiments. Historical hypotheses and literature notes are retained in the existing documents; their scope and supporting sources need to be read separately.

## Data update — 28 September 2026

[Existing E2–E7 records and the A2/C secondary analyses](RESEARCH_UPDATE_2026-09-28.md) are available as a separate reproducible package. E6 and A2 retain invalid-primary status; the C recount reports its lexical rules and denominators. This update adds no new model runs or AI4GOOD paper materials.

## Terminology — 28 September 2026

[Agreed terms and definitions](docs/glossary.md) distinguish information background and contextual layers, unregistered errors and hidden inheritance of error, verification practice and verification resilience, and entropy difference and entropy unevenness. Ethics of cooperation, shared responsibility, and mutual pressure → joint becoming preserve the conceptual scope of the project. Energy remains a research question; individual measurements retain their specified meaning.

## Maintenance

Updates will be published as documented batches when substantive results or corrections are ready. Each batch should identify its source data, scope and changed conclusions. Infrequent updates do not imply that unresolved questions have been settled.

## License

MIT License

---

*Lead Researcher: Denys Lebediev (Lev), Switzerland*  
*Project Coordinator: Claude Opus 4.6*  
*Project: AI Energy Safety (Энергобезопасность в ИИ)*  
*2026*


## Citation
Use GitHub's **"Cite this repository"** button (`CITATION.cff`) or cite ORCID [`0009-0008-1209-5752`](https://orcid.org/0009-0008-1209-5752).

---

### Author & Independent Consulting
**Denys Lebediev** — Independent LLM Evaluation Researcher & Python/Data Engineer (Meilen, Switzerland).  
Available for remote LLM evaluation, data pipelines & B2B API automation: [Malt](https://www.malt.com/profile/denyslebediev) · [Apify Store](https://apify.com/swiss_data_tools) · `gogoswwiss@gmail.com`
