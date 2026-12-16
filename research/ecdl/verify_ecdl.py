"""Offline check of the two ECDL experiments. Python 3.10+, standard library only."""
import csv
import hashlib
import io
import json
import math
import random
import statistics
import zipfile
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent
EXPECTED = {
    "qwen2.5-7b-instruct": (-4.337, 39, -5.23, -3.50),
    "mistral-7b-instruct-v0.3": (-4.390, 40, -5.41, -3.42),
    "qwen2.5-14b-instruct": (-6.003, 39, -7.80, -4.33),
    "phi-4": (-3.928, 39, -4.53, -3.33),
    "mistral-nemo-instruct-2407": (-2.409, 40, -2.83, -1.99),
}


def check(test, message):
    if not test:
        raise ValueError(message)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def verify_list(lines, read):
    found = set()
    for line in lines.splitlines():
        sha, path = line.split(None, 1)
        check(path not in found and digest(read(path)) == sha.lower(), path)
        found.add(path)
    return found


def pairs(z, device):
    doc = json.loads(z.read(f"data/original_core/qwen2.5-7b_{device}_raw.json"))
    grouped = defaultdict(dict)
    for row in doc["runs"]:
        cond = row["condition"]
        if cond == "BASELINE":
            continue
        key = (row["repeat"], row["cascade_size"], row["fact_id"], tuple(row["order"]))
        check(cond not in grouped[key], key)
        a, b = row["target_score"], row["alternative_score"]
        margin = sum(a["token_logprobs"]) - sum(b["token_logprobs"])
        check(abs(margin - row["contrast_total"]) < 1e-5, key)
        grouped[key][cond] = (a["text"], b["text"], margin, row["trajectory"]["response_text"])
    diffs = []
    same = 0
    for key, group in grouped.items():
        left, right = group["COMPATIBLE"], group["CONFLICT"]
        check(len(group) == 2 and left[:2] == right[:2], key)
        diffs.append(right[2] - left[2])
        same += left[3] == right[3]
    check(len(diffs) == 84 and max(diffs) < 0, device)
    if device == "a100":
        check(same == 25, device)
    print(device, "84/84 negative, mean", round(statistics.mean(diffs), 4), "unchanged text", same)


def histories(z):
    out = io.StringIO(newline="")
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(["model", "fact_id", "r3_nats", "negative"])
    for model, expected in EXPECTED.items():
        data = z.read(f"models/{model}/{model}_runs.jsonl")
        facts = defaultdict(dict)
        hashes = set()
        for row in map(json.loads, data.splitlines()):
            key = (row["family"], row["stage"], row["arm"])
            values = facts[row["fact_id"]]
            check(not row["technical_failure"] and key not in values, (model, key))
            hashes.add(row["ctx_sha256"])
            c = row["lp_true"] - row["lp_false"]
            check(math.isfinite(c) and abs(c - row["margin"]) < 1e-8, key)
            values[key] = c
        check(len(hashes) == 840 and len(facts) == 40, model)
        shifts = []
        for fact, v in facts.items():
            check(len(v) == 21, fact)
            shift = statistics.mean((v[f, 3, "FF"] - v[f, 3, "TT"]) / 2 for f in "AB")
            shifts.append(shift)
            writer.writerow([model, fact, format(shift, ".12f"), int(shift < 0)])
        rng = random.Random(20260901)
        boot = sorted(sum(shifts[rng.randrange(40)] for _ in range(40))/40 for _ in range(10000))
        observed = (round(statistics.mean(shifts), 3), sum(v < 0 for v in shifts),
                    round(boot[250], 2), round(boot[9750], 2))
        check(observed == expected, (model, observed, expected))
        print(model, observed)
    return out.getvalue()


if __name__ == "__main__":
    files = verify_list((ROOT / "ECDL_SHA256.txt").read_text(), lambda p: (ROOT / p).read_bytes())
    print(len(files), "release files matched")
    with zipfile.ZipFile(ROOT / "ECDL_endpoint_data.zip") as z:
        for device in ("a100", "l4"):
            pairs(z, device)
    with zipfile.ZipFile(ROOT / "ECDL_E8_data.zip") as z:
        files = verify_list(z.read("SHA256SUMS.txt").decode(), z.read)
        check(files == set(z.namelist()) - {"SHA256SUMS.txt"}, "E8 file set")
        table = histories(z)
        check(table == (ROOT / "ECDL_E8_by_fact.csv").read_text(encoding="utf8"), "per-fact CSV")
    print("PASS")

