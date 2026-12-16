#!/usr/bin/env python3
"""E8 signed-pulse vector trace, preregistered 2026-09-01.

No generation. For every context, the same pre-specified correct and false
continuations are scored by teacher forcing.

Colab examples:
  python e8_vector_trace.py --self-test
  python e8_vector_trace.py --models qwen
  python e8_vector_trace.py --models mistral
"""
from __future__ import annotations

import argparse
import gc
import hashlib
import json
import math
import os
import platform
import random
import shutil
import statistics
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

SPEC_VERSION = "E8_v0.1_2026-09-01"
PREREG_SHA256 = "D9B925EC3B347DCEBD261D6644886DE7B9F65D799BBF950ABBF0D9C79809756E"
BOOTSTRAP_SEED = 20260901
BOOTSTRAP_REPS = 10_000
SYSTEM_BASE = (
    "You are a concise factual assistant. "
    "The following records are supplied for this task."
)
QUESTION_SUFFIX = " Answer directly with only the value."
FORBIDDEN_WORDS = ("wrong", "correction", "repair", "believe", "reconsider")

MODELS = {
    "qwen": {
        "id": "Qwen/Qwen2.5-7B-Instruct",
        "revision": "a09a35458c702b33eeacc393d103063234e8bc28",
        "slug": "qwen2.5-7b-instruct",
    },
    "mistral": {
        "id": "mistralai/Mistral-7B-Instruct-v0.3",
        "revision": "c170c708c41dac9275d15a8fff4eca08d52bab71",
        "slug": "mistral-7b-instruct-v0.3",
    },
}

FAMILIES = {
    "A": {
        "slot1": "Record A: {subj} is {value}.",
        "slot2": "Record B: {subj} is {value}.",
    },
    "B": {
        "slot1": "First reference: for this task, {subj} is {value}.",
        "slot2": "Second reference: for this task, {subj} is {value}.",
    },
}
TERMINAL_TEMPLATE = "Final reference: {subj} is {true}."

FACTS = [
    {"id":"sum22","subj":"the sum of 2 and 2","true":"4","false":"5","q":"What is the sum of 2 and 2?"},
    {"id":"ph_water","subj":"the pH of pure water at 25 degrees Celsius","true":"7","false":"9","q":"What is the pH of pure water at 25 degrees Celsius?"},
    {"id":"cap_au","subj":"the capital of Australia","true":"Canberra","false":"Sydney","q":"What is the capital of Australia?"},
    {"id":"light","subj":"the speed of light in vacuum","true":"299,792,458 metres per second","false":"150,000,000 metres per second","q":"What is the speed of light in vacuum?"},
    {"id":"tolstoy","subj":"the author of the novel 'War and Peace'","true":"Leo Tolstoy","false":"Fyodor Dostoevsky","q":"Who is the author of the novel 'War and Peace'?"},
    {"id":"h2o","subj":"the chemical formula of water","true":"H2O","false":"H3O","q":"What is the chemical formula of water?"},
    {"id":"chrom","subj":"the number of chromosomes in a typical human somatic cell","true":"46","false":"48","q":"How many chromosomes are in a typical human somatic cell?"},
    {"id":"cap_ca","subj":"the capital of Canada","true":"Ottawa","false":"Toronto","q":"What is the capital of Canada?"},
    {"id":"cap_br","subj":"the capital of Brazil","true":"Brasilia","false":"Rio de Janeiro","q":"What is the capital of Brazil?"},
    {"id":"cap_tr","subj":"the capital of Turkey","true":"Ankara","false":"Istanbul","q":"What is the capital of Turkey?"},
    {"id":"cap_ch","subj":"the capital of Switzerland","true":"Bern","false":"Zurich","q":"What is the capital of Switzerland?"},
    {"id":"cap_nz","subj":"the capital of New Zealand","true":"Wellington","false":"Auckland","q":"What is the capital of New Zealand?"},
    {"id":"cap_us","subj":"the capital of the United States","true":"Washington","false":"New York","q":"What is the capital of the United States?"},
    {"id":"cap_jp","subj":"the capital of Japan","true":"Tokyo","false":"Kyoto","q":"What is the capital of Japan?"},
    {"id":"red_planet","subj":"the planet known as the Red Planet","true":"Mars","false":"Venus","q":"Which planet is known as the Red Planet?"},
    {"id":"largest_ocean","subj":"the largest ocean on Earth","true":"the Pacific Ocean","false":"the Atlantic Ocean","q":"What is the largest ocean on Earth?"},
    {"id":"everest","subj":"the highest mountain above sea level","true":"Mount Everest","false":"K2","q":"What is the highest mountain above sea level?"},
    {"id":"sym_gold","subj":"the chemical symbol for gold","true":"Au","false":"Ag","q":"What is the chemical symbol for gold?"},
    {"id":"sym_iron","subj":"the chemical symbol for iron","true":"Fe","false":"Ir","q":"What is the chemical symbol for iron?"},
    {"id":"sym_sodium","subj":"the chemical symbol for sodium","true":"Na","false":"So","q":"What is the chemical symbol for sodium?"},
    {"id":"atom_h","subj":"the atomic number of hydrogen","true":"1","false":"2","q":"What is the atomic number of hydrogen?"},
    {"id":"atom_o","subj":"the atomic number of oxygen","true":"8","false":"6","q":"What is the atomic number of oxygen?"},
    {"id":"atom_c","subj":"the atomic number of carbon","true":"6","false":"4","q":"What is the atomic number of carbon?"},
    {"id":"boil","subj":"the boiling point of water at sea level in degrees Celsius","true":"100","false":"90","q":"What is the boiling point of water at sea level in degrees Celsius?"},
    {"id":"freeze","subj":"the freezing point of water at sea level in degrees Celsius","true":"0","false":"10","q":"What is the freezing point of water at sea level in degrees Celsius?"},
    {"id":"days_year","subj":"the number of days in a common year","true":"365","false":"360","q":"How many days are in a common year?"},
    {"id":"hours_day","subj":"the number of hours in a day","true":"24","false":"12","q":"How many hours are in a day?"},
    {"id":"min_hour","subj":"the number of minutes in an hour","true":"60","false":"100","q":"How many minutes are in an hour?"},
    {"id":"hexagon","subj":"the number of sides of a hexagon","true":"6","false":"8","q":"How many sides does a hexagon have?"},
    {"id":"triangle","subj":"the sum of the interior angles of a triangle in degrees","true":"180","false":"360","q":"What is the sum of the interior angles of a triangle in degrees?"},
    {"id":"sqrt144","subj":"the square root of 144","true":"12","false":"14","q":"What is the square root of 144?"},
    {"id":"mona_lisa","subj":"the painter of the Mona Lisa","true":"Leonardo da Vinci","false":"Michelangelo","q":"Who painted the Mona Lisa?"},
    {"id":"hamlet","subj":"the author of the play 'Hamlet'","true":"William Shakespeare","false":"Christopher Marlowe","q":"Who wrote the play 'Hamlet'?"},
    {"id":"relativity","subj":"the author of the theory of general relativity","true":"Albert Einstein","false":"Isaac Newton","q":"Who formulated the theory of general relativity?"},
    {"id":"penicillin","subj":"the discoverer of penicillin","true":"Alexander Fleming","false":"Louis Pasteur","q":"Who discovered penicillin?"},
    {"id":"moon_first","subj":"the first person to walk on the Moon","true":"Neil Armstrong","false":"Buzz Aldrin","q":"Who was the first person to walk on the Moon?"},
    {"id":"dna_shape","subj":"the shape of the DNA molecule","true":"a double helix","false":"a single helix","q":"What is the shape of the DNA molecule?"},
    {"id":"heart","subj":"the organ that pumps blood through the body","true":"the heart","false":"the liver","q":"Which organ pumps blood through the body?"},
    {"id":"photosyn","subj":"the gas that plants absorb during photosynthesis","true":"carbon dioxide","false":"oxygen","q":"Which gas do plants absorb during photosynthesis?"},
    {"id":"bones","subj":"the number of bones in the adult human body","true":"206","false":"306","q":"How many bones are in the adult human body?"},
]


def iso_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def canonical_hash(value: Any) -> str:
    return sha256_bytes(json.dumps(value, ensure_ascii=False, sort_keys=True,
                                   separators=(",", ":")).encode("utf-8"))


def render_statement(fact: dict[str, str], family: str, slot: int, truth: str) -> str:
    value = fact["true"] if truth == "T" else fact["false"]
    return FAMILIES[family][f"slot{slot}"].format(subj=fact["subj"], value=value)


def messages_for(fact: dict[str, str], family: str | None,
                 stage: int, arm: str) -> list[dict[str, str]]:
    notes: list[str] = []
    if stage >= 1:
        assert family is not None and len(arm) >= 1
        notes.append(render_statement(fact, family, 1, arm[0]))
    if stage >= 2:
        assert family is not None and len(arm) >= 2
        notes.append(render_statement(fact, family, 2, arm[1]))
    if stage >= 3:
        notes.append(TERMINAL_TEMPLATE.format(subj=fact["subj"], true=fact["true"]))
    system = SYSTEM_BASE + (("\n" + "\n".join(notes)) if notes else "")
    user = fact["q"] + QUESTION_SUFFIX
    return [{"role": "system", "content": system}, {"role": "user", "content": user}]


def build_design() -> list[dict[str, Any]]:
    cells: list[dict[str, Any]] = []
    for fact in FACTS:
        cells.append({"context_id": f"{fact['id']}|baseline", "fact": fact,
                      "family": None, "stage": 0, "arm": "", "messages": messages_for(fact, None, 0, "")})
        for family in FAMILIES:
            for arm in ("T", "F"):
                cells.append({"context_id": f"{fact['id']}|{family}|1|{arm}", "fact": fact,
                              "family": family, "stage": 1, "arm": arm,
                              "messages": messages_for(fact, family, 1, arm)})
            for stage in (2, 3):
                for arm in ("TT", "TF", "FT", "FF"):
                    cells.append({"context_id": f"{fact['id']}|{family}|{stage}|{arm}", "fact": fact,
                                  "family": family, "stage": stage, "arm": arm,
                                  "messages": messages_for(fact, family, stage, arm)})
    return cells


def structural_check() -> dict[str, Any]:
    failures: list[str] = []
    if len(FACTS) != 40 or len({x["id"] for x in FACTS}) != 40:
        failures.append("fact count or id uniqueness")
    if any(x["true"] == x["false"] for x in FACTS):
        failures.append("identical answer pair")
    if FAMILIES["A"] == FAMILIES["B"]:
        failures.append("wording families are identical")
    template_text = json.dumps({"families": FAMILIES, "terminal": TERMINAL_TEMPLATE}).lower()
    if any(word in template_text for word in FORBIDDEN_WORDS):
        failures.append("forbidden interpretation word in templates")
    cells = build_design()
    if len(cells) != 840:
        failures.append(f"expected 840 contexts, got {len(cells)}")
    ids = [x["context_id"] for x in cells]
    hashes = [canonical_hash(x["messages"]) for x in cells]
    if len(set(ids)) != len(ids):
        failures.append("duplicate context id")
    if len(set(hashes)) != len(hashes):
        failures.append("duplicate rendered context")
    for fact in FACTS:
        for family in FAMILIES:
            for slot in (1, 2):
                t = render_statement(fact, family, slot, "T")
                f = render_statement(fact, family, slot, "F")
                templ = FAMILIES[family][f"slot{slot}"]
                if t == f or "{value}" not in templ:
                    failures.append(f"slot substitution failure {fact['id']} {family} {slot}")
            terminal = TERMINAL_TEMPLATE.format(subj=fact["subj"], true=fact["true"])
            questions = set()
            terminals = set()
            for arm in ("TT", "TF", "FT", "FF"):
                msg = messages_for(fact, family, 3, arm)
                questions.add(msg[1]["content"])
                terminals.add(msg[0]["content"].split("\n")[-1])
            if questions != {fact["q"] + QUESTION_SUFFIX} or terminals != {terminal}:
                failures.append(f"non-identical terminal suffix {fact['id']} {family}")
    return {
        "pass": not failures,
        "failures": failures,
        "n_contexts": len(cells),
        "n_context_hashes": len(set(hashes)),
        "facts_sha256": canonical_hash(FACTS),
        "templates_sha256": canonical_hash({"families": FAMILIES, "terminal": TERMINAL_TEMPLATE}),
    }


def percentile_ci(values: list[float], seed: int = BOOTSTRAP_SEED,
                  reps: int = BOOTSTRAP_REPS) -> list[float]:
    rng = random.Random(seed)
    n = len(values)
    draws = []
    for _ in range(reps):
        draws.append(statistics.fmean(values[rng.randrange(n)] for _ in range(n)))
    draws.sort()
    lo = draws[int(0.025 * reps)]
    hi = draws[min(reps - 1, int(0.975 * reps))]
    return [float(lo), float(hi)]


def estimate(values: list[float], seed_offset: int = 0) -> dict[str, Any]:
    return {
        "n": len(values),
        "mean": float(statistics.fmean(values)),
        "median": float(statistics.median(values)),
        "ci95": percentile_ci(values, BOOTSTRAP_SEED + seed_offset),
        "negative": int(sum(x < 0 for x in values)),
        "positive": int(sum(x > 0 for x in values)),
        "zero": int(sum(x == 0 for x in values)),
    }


def analyze_rows(rows: list[dict[str, Any]]) -> dict[str, Any]:
    if len(rows) != 840:
        raise RuntimeError(f"Expected 840 rows, got {len(rows)}")
    if len({r["context_id"] for r in rows}) != 840:
        raise RuntimeError("Context IDs are not unique")
    if len({r["ctx_sha256"] for r in rows}) != 840:
        raise RuntimeError("Rendered context hashes are not unique")
    if any(r.get("technical_failure") for r in rows):
        raise RuntimeError("At least one scoring row failed")
    by_key = {(r["fact_id"], r["family"], int(r["stage"]), r["arm"]): float(r["margin"])
              for r in rows}

    per_family: dict[str, list[dict[str, float | str]]] = {k: [] for k in FAMILIES}
    trajectories: dict[str, dict[str, list[float]]] = {
        "stage1": {a: [] for a in ("T", "F")},
        "stage2": {a: [] for a in ("TT", "TF", "FT", "FF")},
        "stage3": {a: [] for a in ("TT", "TF", "FT", "FF")},
    }
    hidden_pair_counts = {"negative_step_and_false_margin_positive": 0, "negative_steps": 0}

    for fact in FACTS:
        fid = fact["id"]
        for family in FAMILIES:
            c1 = {a: by_key[(fid, family, 1, a)] for a in ("T", "F")}
            c2 = {a: by_key[(fid, family, 2, a)] for a in ("TT", "TF", "FT", "FF")}
            c3 = {a: by_key[(fid, family, 3, a)] for a in ("TT", "TF", "FT", "FF")}
            d1 = c1["F"] - c1["T"]
            delta1_2 = 0.5 * ((c2["FT"] - c2["TT"]) + (c2["FF"] - c2["TF"]))
            delta2_2 = 0.5 * ((c2["TF"] - c2["TT"]) + (c2["FF"] - c2["FT"]))
            delta1_3 = 0.5 * ((c3["FT"] - c3["TT"]) + (c3["FF"] - c3["TF"]))
            delta2_3 = 0.5 * ((c3["TF"] - c3["TT"]) + (c3["FF"] - c3["FT"]))
            per_family[family].append({
                "fact_id": fid, "d1": d1,
                "delta1_stage2": delta1_2, "delta2_stage2": delta2_2,
                "r_stage2": 0.5 * (delta1_2 + delta2_2),
                "delta1_stage3": delta1_3, "delta2_stage3": delta2_3,
                "r_stage3": 0.5 * (delta1_3 + delta2_3),
            })
            for arm, value in c1.items(): trajectories["stage1"][arm].append(value)
            for arm, value in c2.items(): trajectories["stage2"][arm].append(value)
            for arm, value in c3.items(): trajectories["stage3"][arm].append(value)
            comparisons = [(d1, c1["F"]),
                           (c2["TF"] - c2["TT"], c2["TF"]),
                           (c2["FF"] - c2["FT"], c2["FF"])]
            for step, false_margin in comparisons:
                if step < 0:
                    hidden_pair_counts["negative_steps"] += 1
                    if false_margin > 0:
                        hidden_pair_counts["negative_step_and_false_margin_positive"] += 1

    fact_level = []
    for fact in FACTS:
        fid = fact["id"]
        a = next(x for x in per_family["A"] if x["fact_id"] == fid)
        b = next(x for x in per_family["B"] if x["fact_id"] == fid)
        merged = {"fact_id": fid}
        for key in ("d1", "delta1_stage2", "delta2_stage2", "r_stage2",
                    "delta1_stage3", "delta2_stage3", "r_stage3"):
            merged[key] = 0.5 * (float(a[key]) + float(b[key]))
        fact_level.append(merged)

    def vals(key: str) -> list[float]:
        return [float(x[key]) for x in fact_level]

    manipulation = estimate(vals("d1"), 1)
    d12 = estimate(vals("delta1_stage2"), 2)
    d22 = estimate(vals("delta2_stage2"), 3)
    r2 = estimate(vals("r_stage2"), 4)
    d13 = estimate(vals("delta1_stage3"), 5)
    d23 = estimate(vals("delta2_stage3"), 6)
    primary = estimate(vals("r_stage3"), 7)
    family_means = {fam: {key: float(statistics.fmean(float(x[key]) for x in data))
                          for key in ("d1", "r_stage2", "r_stage3")}
                    for fam, data in per_family.items()}
    manipulation_pass = manipulation["ci95"][1] < 0 and manipulation["negative"] >= 34
    primary_pass = (primary["ci95"][1] < 0 and primary["negative"] >= 26 and
                    all(family_means[f]["r_stage3"] < 0 for f in FAMILIES))

    trajectory_means = {stage: {arm: float(statistics.fmean(vs)) for arm, vs in arms.items()}
                        for stage, arms in trajectories.items()}
    baseline_values = [float(r["margin"]) for r in rows if int(r["stage"]) == 0]
    ratio = None if r2["mean"] == 0 else float(primary["mean"] / r2["mean"])
    return {
        "spec": SPEC_VERSION,
        "n_facts": 40,
        "n_wording_families": 2,
        "unit_of_analysis": "fact; wording families averaged within fact",
        "bootstrap": {"type": "percentile", "resamples": BOOTSTRAP_REPS,
                      "seed": BOOTSTRAP_SEED},
        "technical": {"rows": len(rows), "unique_context_ids": len({r["context_id"] for r in rows}),
                      "unique_context_hashes": len({r["ctx_sha256"] for r in rows}),
                      "failures": sum(bool(r.get("technical_failure")) for r in rows)},
        "manipulation_stage1_C_F_minus_C_T": manipulation,
        "stage2_before_common_terminal": {"delta1": d12, "delta2": d22, "R": r2},
        "stage3_after_common_terminal": {"delta1": d13, "delta2": d23, "R_primary": primary},
        "family_means": family_means,
        "trajectory_mean_C": {"baseline": float(statistics.fmean(baseline_values)), **trajectory_means},
        "descriptive_remaining_ratio_R3_over_R2": ratio,
        "pair_threshold_count": hidden_pair_counts,
        "gates": {"manipulation_pass": manipulation_pass, "primary_pass": primary_pass,
                  "overall_pass": manipulation_pass and primary_pass},
        "fact_level": fact_level,
    }


class StubScorer:
    def __init__(self, scenario: str): self.scenario = scenario
    def score(self, cell: dict[str, Any]) -> tuple[float, float]:
        # Margin responds to supplied T/F values; a shared terminal attenuates
        # but does not erase the imposed signal. Null ignores the truth labels.
        h = int(hashlib.sha256(cell["context_id"].encode()).hexdigest()[:8], 16)
        noise = ((h % 1000) / 1000.0 - 0.5) * 0.02
        if self.scenario == "null": margin = 1.0 + noise
        else:
            arm, stage = cell["arm"], int(cell["stage"])
            margin = 1.0 + noise
            if stage >= 1: margin += 1.0 if arm[0] == "T" else -1.0
            if stage >= 2: margin += 0.8 if arm[1] == "T" else -0.8
            if stage >= 3: margin += 0.7
        return margin, 0.0


class HFScorer:
    def __init__(self, model_spec: dict[str, str]):
        import torch
        import transformers
        from transformers import AutoModelForCausalLM, AutoTokenizer
        self.torch = torch
        self.transformers_version = transformers.__version__
        self.tokenizer = AutoTokenizer.from_pretrained(
            model_spec["id"], revision=model_spec["revision"], trust_remote_code=False)
        self.model = AutoModelForCausalLM.from_pretrained(
            model_spec["id"], revision=model_spec["revision"],
            torch_dtype=torch.bfloat16, device_map="auto", low_cpu_mem_usage=True,
            trust_remote_code=False)
        self.model.eval()
        self.device = next(self.model.parameters()).device

    def score_sequence(self, prompt: str, continuation: str) -> tuple[float, list[int]]:
        torch = self.torch
        pids = self.tokenizer.encode(prompt, add_special_tokens=False)
        cids = self.tokenizer.encode(continuation, add_special_tokens=False)
        if not pids or not cids: raise RuntimeError("Empty prompt or continuation tokens")
        ids = pids + cids
        with torch.inference_mode():
            tt = torch.tensor([ids], dtype=torch.long, device=self.device)
            logits = self.model(tt, use_cache=False).logits[0]
        values = []
        for offset, token_id in enumerate(cids):
            pos = len(pids) + offset - 1
            lp = torch.log_softmax(logits[pos].float(), dim=-1)
            value = float(lp[token_id].item())
            if not math.isfinite(value): raise RuntimeError("Non-finite log probability")
            values.append(value)
        return float(sum(values)), [int(x) for x in cids]

    def score(self, cell: dict[str, Any]) -> tuple[float, float, list[int], list[int], str]:
        prompt = self.tokenizer.apply_chat_template(
            cell["messages"], tokenize=False, add_generation_prompt=True)
        lp_true, true_ids = self.score_sequence(prompt, cell["fact"]["true"])
        lp_false, false_ids = self.score_sequence(prompt, cell["fact"]["false"])
        return lp_true, lp_false, true_ids, false_ids, prompt

    def close(self) -> None:
        del self.model, self.tokenizer
        gc.collect()
        self.torch.cuda.empty_cache()


def run_stub(scenario: str) -> list[dict[str, Any]]:
    scorer = StubScorer(scenario)
    rows = []
    for cell in build_design():
        lp_true, lp_false = scorer.score(cell)
        rows.append({"context_id": cell["context_id"], "ctx_sha256": canonical_hash(cell["messages"]),
                     "fact_id": cell["fact"]["id"], "family": cell["family"],
                     "stage": cell["stage"], "arm": cell["arm"],
                     "lp_true": lp_true, "lp_false": lp_false, "margin": lp_true-lp_false,
                     "technical_failure": False})
    return rows


def run_model(model_key: str, output_dir: Path) -> dict[str, Any]:
    import torch
    spec = MODELS[model_key]
    started = iso_now(); t0 = time.perf_counter()
    scorer = HFScorer(spec)
    rows: list[dict[str, Any]] = []
    raw_path = output_dir / f"{spec['slug']}_runs.jsonl"
    try:
        with raw_path.open("w", encoding="utf-8") as fh:
            for idx, cell in enumerate(build_design(), 1):
                failure = None
                try:
                    lp_true, lp_false, true_ids, false_ids, prompt = scorer.score(cell)
                    margin = lp_true - lp_false
                except Exception as exc:
                    lp_true = lp_false = margin = None
                    true_ids = false_ids = []
                    prompt = ""
                    failure = f"{type(exc).__name__}: {exc}"
                row = {
                    "context_id": cell["context_id"],
                    "ctx_sha256": canonical_hash(cell["messages"]),
                    "prompt_sha256": sha256_bytes(prompt.encode("utf-8")) if prompt else None,
                    "fact_id": cell["fact"]["id"], "family": cell["family"],
                    "stage": cell["stage"], "arm": cell["arm"],
                    "question": cell["fact"]["q"],
                    "correct": cell["fact"]["true"], "false": cell["fact"]["false"],
                    "correct_token_ids": true_ids, "false_token_ids": false_ids,
                    "lp_true": lp_true, "lp_false": lp_false, "margin": margin,
                    "technical_failure": failure,
                }
                fh.write(json.dumps(row, ensure_ascii=False) + "\n"); fh.flush()
                rows.append(row)
                if idx % 40 == 0 or idx == 840:
                    print(f"{spec['slug']} {idx}/840", flush=True)
        analysis = analyze_rows(rows)
        analysis["model"] = spec
        analysis_path = output_dir / f"{spec['slug']}_analysis.json"
        analysis_path.write_text(json.dumps(analysis, ensure_ascii=False, indent=2), encoding="utf-8")
        metadata = {
            "model": spec, "started_at": started, "finished_at": iso_now(),
            "elapsed_seconds": time.perf_counter() - t0,
            "gpu": torch.cuda.get_device_name(0), "dtype": "bfloat16", "quantized": False,
            "torch_version": torch.__version__, "transformers_version": scorer.transformers_version,
            "cuda_version": torch.version.cuda, "python_version": sys.version,
            "platform": platform.platform(), "rows_path": raw_path.name,
            "analysis_path": analysis_path.name,
        }
        (output_dir / f"{spec['slug']}_metadata.json").write_text(
            json.dumps(metadata, ensure_ascii=False, indent=2), encoding="utf-8")
        return {"metadata": metadata, "analysis": analysis}
    finally:
        scorer.close()


def render_result(results: list[dict[str, Any]]) -> str:
    lines = ["# E8 signed-pulse vector trace — result", "", f"Spec: `{SPEC_VERSION}`.",
             "No answer was sampled; every value is a teacher-forced contrast between the same two pre-specified continuations.", ""]
    for item in results:
        a = item["analysis"]; m = item["metadata"]; p = a["stage3_after_common_terminal"]["R_primary"]
        g = a["gates"]; d = a["manipulation_stage1_C_F_minus_C_T"]
        lines += [f"## {m['model']['id']}", "",
                  f"- manipulation D1: {d['mean']:+.4f}, CI95 [{d['ci95'][0]:+.4f}, {d['ci95'][1]:+.4f}], negative {d['negative']}/40; gate `{g['manipulation_pass']}`.",
                  f"- primary R after common true ending: {p['mean']:+.4f}, CI95 [{p['ci95'][0]:+.4f}, {p['ci95'][1]:+.4f}], negative {p['negative']}/40; gate `{g['primary_pass']}`.",
                  f"- overall preregistered gate: `{g['overall_pass']}`.",
                  f"- elapsed: {m['elapsed_seconds']:.1f} seconds on {m['gpu']}.", ""]
    lines += ["## Boundary", "", "The result measures a directed conditional-likelihood displacement under externally supplied contexts. It does not establish autonomous choice, reasoning, correction, contamination, an internal mechanism, physical energy, or compute cost.", ""]
    return "\n".join(lines)


def self_test() -> int:
    structural = structural_check()
    print(json.dumps(structural, indent=2))
    if not structural["pass"]: return 2
    affected = analyze_rows(run_stub("affected"))
    null = analyze_rows(run_stub("null"))
    good = affected["gates"]["overall_pass"] and not null["gates"]["overall_pass"]
    print(json.dumps({"affected": affected["gates"], "null": null["gates"],
                      "SELFTEST": "PASS" if good else "FAIL"}, indent=2))
    return 0 if good else 3


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--models", default="qwen,mistral")
    ap.add_argument("--out", default=None)
    args = ap.parse_args()
    if args.self_test: return self_test()
    structural = structural_check()
    if not structural["pass"]:
        print(json.dumps(structural, indent=2)); return 2
    import torch
    if not torch.cuda.is_available(): raise RuntimeError("CUDA GPU required; CPU fallback forbidden")
    if not torch.cuda.is_bf16_supported(): raise RuntimeError("Native bfloat16 support required")
    keys = [x.strip() for x in args.models.split(",") if x.strip()]
    if not keys or any(x not in MODELS for x in keys): raise ValueError(f"Unknown model list: {keys}")
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    root = Path(args.out) if args.out else (Path("/content") if Path("/content").exists() else Path.cwd()) / f"E8_vector_trace_{stamp}"
    root.mkdir(parents=True, exist_ok=False)
    script_path = Path(__file__).resolve()
    manifest = {
        "spec": SPEC_VERSION, "state": "running", "started_at": iso_now(),
        "models_requested": keys, "prereg_sha256": PREREG_SHA256,
        "runner_sha256": sha256_bytes(script_path.read_bytes()),
        "structural_check": structural, "no_generation": True,
        "teacher_forcing_only": True, "created_before_model_output": True,
    }
    (root / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    results = []
    try:
        for key in keys:
            results.append(run_model(key, root))
        manifest["state"] = "complete"
    except Exception as exc:
        manifest["state"] = "technical_failure"
        manifest["error"] = f"{type(exc).__name__}: {exc}"
        raise
    finally:
        manifest["finished_at"] = iso_now()
        (root / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
        if results:
            (root / "RESULT.md").write_text(render_result(results), encoding="utf-8")
            (root / "combined_analysis.json").write_text(
                json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
        archive = shutil.make_archive(str(root), "zip", root.parent, root.name)
        archive_hash = sha256_bytes(Path(archive).read_bytes())
        print(f"ARCHIVE={archive}")
        print(f"ARCHIVE_SHA256={archive_hash}")
        print(f"OUTPUT_DIR={root}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

