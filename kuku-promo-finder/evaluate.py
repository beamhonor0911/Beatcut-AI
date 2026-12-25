"""
Compare one or more runs against YOUR hand-picked promos (the gold set).

gold.csv columns:  episode,start,end,note      (times like 01:24.00, one row per promo you picked)

  python evaluate.py gold.csv outputs/rules_baseline outputs/gemini_run

A gold promo counts as FOUND if a tool promo in the same episode covers >= 50% of it.
"""
import csv, json, sys
from pathlib import Path
from promo_finder.ingest.parser import to_seconds


def load_gold(path):
    rows = list(csv.DictReader(open(path, encoding="utf-8-sig")))
    return [{"episode": int(r["episode"]), "start": to_seconds(r["start"]), "end": to_seconds(r["end"]),
             "note": r.get("note", "")} for r in rows]


def covered(gold, promo):
    inter = sum(max(0.0, min(s["end"], gold["end"]) - max(s["start"], gold["start"]))
                for s in promo["segments"] if s["episode"] == gold["episode"])
    return inter / max(0.1, gold["end"] - gold["start"])


def evaluate(gold, run_dir, top_k=(5, 10, 20)):
    promos = json.loads((Path(run_dir) / "promos_ranked.json").read_text(encoding="utf-8"))
    gold_eps = {g["episode"] for g in gold}
    in_scope = [p for p in promos if p["segments"][0]["episode"] in gold_eps]
    found = [g for g in gold if any(covered(g, p) >= 0.5 for p in promos)]
    matched = [p for p in in_scope if any(covered(g, p) >= 0.5 for g in gold)]
    res = {"run": Path(run_dir).name, "gold": len(gold), "found": len(found),
           "recall": round(len(found) / max(1, len(gold)), 2),
           "tool_promos_in_gold_episodes": len(in_scope),
           "precision": round(len(matched) / max(1, len(in_scope)), 2),
           "missed": [f"Ep{g['episode']} {g['note']}" for g in gold if g not in found]}
    for k in top_k:   # of the top-k ranked promos (gold episodes only), how many did you also pick?
        top = in_scope[:k]
        res[f"hits_in_top{k}"] = sum(any(covered(g, p) >= 0.5 for g in gold) for p in top)
    return res


if __name__ == "__main__":
    gold = load_gold(sys.argv[1])
    for run_dir in sys.argv[2:]:
        print(json.dumps(evaluate(gold, run_dir), indent=1))
