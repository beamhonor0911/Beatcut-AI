"""
Offline test of the LLM path using a fake model that makes typical model mistakes:
an invented beat ID, a too-short clip, chatter + ```json fences around the JSON.
Run:  python -m tests.test_llm_path data/show1
"""
import json, sys
from promo_finder.ingest.parser import parse_show, beat_lookup
from promo_finder.pipeline import stages as pipeline


class FakeLLM:
    name = "fake"
    stats = {}

    def __init__(self, eps):
        self.eps = {e.number: e for e in eps}
        self.calls = []

    def json(self, system, user, tag=""):
        from promo_finder.llm.client import extract_json
        self.calls.append(tag)
        if tag.startswith("propose"):
            ep = self.eps[int(tag[-2:])]
            b = [x for x in ep.beats if x.kind != "CAMERA"]
            raw = {"promos": [
                {"segments": [{"start_beat": b[0].id, "end_beat": b[3].id}],   # too short
                 "hook_beat": b[0].id, "cliffhanger_beat": b[3].id, "hook": "h", "cliffhanger": "c", "why": "w"},
                {"segments": [{"start_beat": b[0].id, "end_beat": f"E{ep.number:02d}-B999"}],  # invented ID
                 "hook_beat": b[0].id, "cliffhanger_beat": "E99-B001", "hook": "h", "cliffhanger": "c", "why": "w"},
            ]}
            return extract_json("Sure! Here you go:\n```json\n" + json.dumps(raw) + "\n```")
        if tag.startswith("repair"):
            ep = self.eps[int(tag[-2:])]
            b = [x for x in ep.beats if x.kind != "CAMERA"]
            end = next(x for x in b if 25 <= x.end - b[0].start <= 55)
            return {"promos": [{"segments": [{"start_beat": b[0].id, "end_beat": end.id}],
                                "hook_beat": b[0].id, "cliffhanger_beat": end.id,
                                "hook": "fixed hook", "cliffhanger": "fixed cliff", "why": "repaired"}]}
        if tag.startswith("judge"):
            ids = [l.split()[2] for l in user.splitlines() if l.startswith("=== CLIP")]
            return {"ratings": [{"id": i, "hook_score": 7, "cliffhanger_score": 6, "standalone_score": 8,
                                 "resolved_inside": False, "angle": "betrayal & humiliation", "spoiler_risk": "low",
                                 "ad_angle": "Jilted bride fights back", "confusing": "", "verdict": "post"}
                                for i in ids]}
        if tag == "stitch":
            ids = [l.split(" | ")[0] for l in user.splitlines() if l.startswith("P")]
            return {"stitched": [{"clips": ids[:2], "hook": "s", "cliffhanger": "s", "why": "stitched"},
                                 {"clips": ["P999"], "hook": "x", "cliffhanger": "x", "why": "bad id"}]}
        raise AssertionError(tag)


eps = [e for e in parse_show(sys.argv[1]) if e.number <= 3]
assert eps, "no episodes parsed - check the input folder"
by_num, lookup = {e.number: e for e in eps}, beat_lookup(eps)
llm, log, cands = FakeLLM(eps), [], []
for ep in eps:
    cands += pipeline.propose_llm(llm, "test", ep, lookup, by_num, log)
for i, p in enumerate(cands, 1):
    p["id"] = f"P{i:03d}"
assert cands, "no promos produced"
assert all(not p["problems"] for p in cands), [p["problems"] for p in cands]
print("propose+repair log:", json.dumps(log, indent=0)[:700])
pipeline.judge_llm(llm, cands, by_num)
for p in cands:
    p["score"] = pipeline.score(p)
st = pipeline.stitch_llm(llm, "test", cands, lookup, by_num)
print("stitched:", [(p.get("stitched_from"), p["problems"], p.get("duration")) for p in st])
ranked, dropped = pipeline.rank(cands, total_episodes=50)
from promo_finder.pipeline.ranking import select_launch_batch
batch = select_launch_batch(ranked)
assert len(batch) <= 2 or len({b["segments"][0]["episode"] for b in batch}) == len(batch)
print("launch batch:", [b["id"] for b in batch])
print("ranked:", [(p["id"], p["score"], p["segments"][0]["start_ts"], p["segments"][0]["end_ts"]) for p in ranked])
print("calls:", llm.calls)
print("OK")
