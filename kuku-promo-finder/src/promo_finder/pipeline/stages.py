"""
Pipeline:  parse -> propose -> check (+1 repair round) -> judge -> stitch -> rank

What the AI does:   choose moments (beat IDs), describe hook/cliffhanger, judge as a stranger.
What code does:     parse, own every timestamp, snap cuts, enforce 20-60s / hook / cliffhanger rules,
                    dedupe, rank with a visible formula.
"""

import re

from ..ingest.parser import compact_transcript, fmt
from ..prompts import legacy as prompts
from .clips import check_promo, duration, make_segment, overlap_ratio, segment_beats

# --------------------------------------------------------------------------- rules baseline
HOOK_WORDS = {
    3: r"slap|strike|struck|punch|kiss|blood|knife|dagger|sword|gun|poison|collaps|faint|shove|seiz|grab|"
    r"throws?|smash|shatter|scream|unmask|reveal|betray|pregnan|arrest|kill|dead|murder|abandon|jilt|"
    r"humiliat|spit|chok|drag|kneel",
    2: r"gasp|shock|stun|furious|rage|tears|sob|cruel|sneer|mock|laugh|threat|guard|duke|divorce|stranger|"
    r"how dare|liar|traitor|disown",
    1: r"cold|glare|stare|freeze|silence|whisper|trembl|angry|bitter",
}
CLIFF_WORDS = {
    4: r"cliffhanger",
    3: r"ominous|sting|freez|door (bursts|flies|slams)|bursts in|who are you|unmask|reveal|halt|stop!",
    2: r"\?|shock|gasp|stun|widen|turns? slowly|stares|silence|hold on|wait",
}


def _score(text, table):
    t = text.lower()
    return sum(w * len(re.findall(p, t)) for w, p in table.items())


def rules_scores(ep):
    """Keyword-based hook and cliffhanger strength for every beat (0..10)."""
    scores = {}
    for b in ep.beats:
        txt = f"{b.emotion} {b.text}"
        hook = _score(txt, HOOK_WORDS) + (2 if b.kind == "DIALOGUE" and "!" in b.text else 0)
        cliff = _score(txt, CLIFF_WORDS)
        if ep.duration - b.end < 12:  # episodes are written to end on a cliffhanger
            cliff += 3
        scores[b.id] = (min(10, hook), min(10, cliff))
    return scores


def propose_rules(ep, lookup, eps_by_num, per_episode=2):
    s = rules_scores(ep)
    beats = [b for b in ep.beats if b.kind != "CAMERA"]
    hooks = sorted(beats, key=lambda b: -s[b.id][0])[:8]
    options = []
    for h in hooks:
        for c in beats:
            span = c.end - h.start
            if 20 <= span <= 58 and s[c.id][1] > 0:
                options.append((s[h.id][0] + s[c.id][1], h, c))
    options.sort(key=lambda o: -o[0])
    picked = []
    for _, h, c in options:
        promo = {
            "segments": [{"start_beat": h.id, "end_beat": c.id}],
            "hook_beat": h.id,
            "cliffhanger_beat": c.id,
            "hook": h.text[:90],
            "cliffhanger": c.text[:90],
            "why": "keyword baseline: strongest hook/cliffhanger signals in range",
        }
        built = build(promo, lookup, eps_by_num)
        if built and not built["problems"] and all(overlap_ratio(built, p) < 0.3 for p in picked):
            picked.append(built)
        if len(picked) >= per_episode:
            break
    return picked


def judge_rules(promo, lookup, eps_by_num):
    beats = [b for seg in promo["segments"] for b in segment_beats(eps_by_num, seg)]
    s = {}
    for e in {seg["episode"] for seg in promo["segments"]}:
        s.update(rules_scores(eps_by_num[e]))
    first, last = promo["segments"][0], promo["segments"][-1]
    hook = max([s[b.id][0] for b in beats if b.start <= first["start"] + 3] or [0])
    cliff = max([s[b.id][1] for b in beats if b.end >= last["end"] - 6] or [0])
    speakers = {b.speaker for b in beats if b.kind == "DIALOGUE"}
    from .ranking import ANGLE_WORDS, CONFIG

    text = " ".join(b.text.lower() for b in beats)
    angle = max(ANGLE_WORDS, key=lambda a: len(re.findall(ANGLE_WORDS[a], text)))
    first_ep = min(seg["episode"] for seg in promo["segments"])
    return {
        "hook_score": hook,
        "cliffhanger_score": cliff,
        "standalone_score": max(1, 10 - 1.5 * max(0, len(speakers) - 2)),
        "resolved_inside": False,
        "angle": angle,
        "spoiler_risk": "low" if first_ep <= CONFIG["free_episodes"] else "medium",
        "ad_angle": "",
        "confusing": "",
        "verdict": "maybe",
    }


# --------------------------------------------------------------------------- shared helpers
def build(raw, lookup, eps_by_num):
    """Raw LLM/rules proposal (beat IDs) -> promo with real timestamps + rule problems."""
    try:
        for seg in raw.get("segments", []):
            for k in ("start_beat", "end_beat"):
                if seg.get(k) not in lookup:
                    raise ValueError(f"unknown beat ID {seg.get(k)!r} (model invented it)")
        segs = [make_segment(eps_by_num, lookup, s["start_beat"], s["end_beat"]) for s in raw["segments"]]
        if not segs:
            raise ValueError("no segments")
    except (ValueError, KeyError, TypeError) as e:
        return {**raw, "segments": [], "problems": [str(e)]}
    promo = {**raw, "segments": segs, "duration": duration(segs)}
    promo["problems"] = check_promo(eps_by_num, lookup, promo)
    if promo["problems"] and all(x.startswith("too long") for x in promo["problems"]):
        trimmed = trim_middle(raw, promo, lookup, eps_by_num)
        if trimmed:
            return trimmed
    return promo


TRIM_TARGET = 55.0  # aim a little under 60s so shot-boundary snapping can't push it over


def trim_middle(raw, promo, lookup, eps_by_num):
    """What an editor does with a scene that runs long: keep the opening (hook) and the ending
    (cliffhanger) of the longest segment and cut the middle. Returns a passing promo or None."""
    segs = raw["segments"]
    durs = [s["end"] - s["start"] for s in promo["segments"]]
    k = max(range(len(segs)), key=lambda i: durs[i])
    budget = TRIM_TARGET - (sum(durs) - durs[k])
    if budget < 14:
        return None
    seg = promo["segments"][k]
    ep = eps_by_num[seg["episode"]]
    inner = [
        b
        for b in ep.beats
        if b.kind != "CAMERA" and seg["start"] - 0.05 <= b.start and b.end <= seg["end"] + 0.05
    ]
    head_end = seg["start"] + budget * 0.45
    tail_start = seg["end"] - budget * 0.55
    head = [b for b in inner if b.end <= head_end]
    tail = [b for b in inner if b.start >= tail_start]
    if not head or not tail or head[-1].end >= tail[0].start:
        return None
    new_segs = [
        *segs[:k],
        {"start_beat": segs[k]["start_beat"], "end_beat": head[-1].id},
        {"start_beat": tail[0].id, "end_beat": segs[k]["end_beat"]},
        *segs[k + 1 :],
    ]
    new_raw = {**raw, "segments": new_segs}
    try:
        built = [make_segment(eps_by_num, lookup, x["start_beat"], x["end_beat"]) for x in new_segs]
    except (ValueError, KeyError):
        return None
    out = {
        **new_raw,
        "segments": built,
        "duration": duration(built),
        "auto_trimmed": True,
        "original_duration": promo["duration"],
    }
    out["problems"] = check_promo(eps_by_num, lookup, out)
    return None if out["problems"] else out


def clip_text_for_viewer(promo, eps_by_num):
    """What a stranger 'sees': visuals + lines in order. No IDs, no timestamps, no context."""
    out = []
    for i, seg in enumerate(promo["segments"]):
        if i:
            out.append("[CUT]")
        for b in segment_beats(eps_by_num, seg):
            if b.kind == "DIALOGUE":
                emo = f" ({b.emotion})" if b.emotion else ""
                out.append(f'{b.speaker}{emo}: "{b.text}"')
            else:
                out.append(f"{'VISUAL' if b.kind in ('CAMERA', 'ACTION') else 'SOUND'}: {b.text}")
    return "\n".join(out)


def _problems_text(bad):
    return "\n".join(
        f"- promo starting {p.get('hook_beat', '?')}: {'; '.join(p['problems'])}"
        + (f" (currently {p['duration']:.1f}s)" if p.get("duration") else "")
        for p in bad
    )


# --------------------------------------------------------------------------- LLM steps
def propose_llm(llm, show, ep, lookup, eps_by_num, log):
    user = prompts.PROPOSER_USER.format(
        show=show,
        ep=ep.number,
        length=fmt(ep.duration),
        logline=ep.logline,
        transcript=compact_transcript(ep),
    )
    data = llm.json(prompts.PROPOSER_SYSTEM, user, tag=f"propose-E{ep.number:02d}")
    built = [build(p, lookup, eps_by_num) for p in data.get("promos", [])]
    bad = [p for p in built if p["problems"]]
    log.append(
        {
            "episode": ep.number,
            "step": "propose",
            "proposed": len(built),
            "failed_checks": len(bad),
            "problems": [p["problems"] for p in bad],
        }
    )
    if bad:  # one repair round: show the model exactly what the checker found
        fix = (
            user
            + "\n\nYour previous answer:\n"
            + str(data)
            + "\n\n"
            + prompts.REPAIR_USER.format(problems=_problems_text(bad))
        )
        try:
            data2 = llm.json(prompts.PROPOSER_SYSTEM, fix, tag=f"repair-E{ep.number:02d}")
            built2 = [build(p, lookup, eps_by_num) for p in data2.get("promos", [])]
            bad2 = [p for p in built2 if p["problems"]]
            log.append(
                {
                    "episode": ep.number,
                    "step": "repair",
                    "proposed": len(built2),
                    "failed_checks": len(bad2),
                    "problems": [p["problems"] for p in bad2],
                }
            )
            if sum(not p["problems"] for p in built2) >= sum(not p["problems"] for p in built):
                built = built2
        except Exception as e:
            log.append({"episode": ep.number, "step": "repair", "error": str(e)})
    return built


def judge_llm(llm, promos, eps_by_num, batch=6, lookup=None, log=None):
    """Judge in batches. If a batch fails (quota, outage, cache miss), fall back to the rules judge
    for that batch so the run still finishes; each promo records which judge scored it."""
    for i in range(0, len(promos), batch):
        chunk = promos[i : i + batch]
        clips = "\n\n".join(
            f"=== CLIP {p['id']} ({p['duration']:.0f}s) ===\n{clip_text_for_viewer(p, eps_by_num)}"
            for p in chunk
        )
        try:
            data = llm.json(
                prompts.JUDGE_SYSTEM, prompts.JUDGE_USER.format(clips=clips), tag=f"judge-{chunk[0]['id']}"
            )
            by_id = {r.get("id"): r for r in data.get("ratings", [])}
        except Exception as e:
            by_id = {}
            if log is not None:
                log.append(
                    {
                        "step": "judge",
                        "batch": [p["id"] for p in chunk],
                        "error": str(e)[:200],
                        "fallback": "rules judge",
                    }
                )
        for p in chunk:
            r = by_id.get(p["id"])
            if r:
                p["judge"], p["judged_by"] = r, llm.name
            elif lookup is not None:
                p["judge"], p["judged_by"] = (
                    judge_rules(p, lookup, eps_by_num),
                    "rules (LLM judge unavailable)",
                )
            else:
                p["judge"] = {"error": "judge returned no rating"}


def stitch_llm(llm, show, promos, lookup, eps_by_num, top=15):
    pool = sorted(promos, key=lambda p: -p["score"])[:top]
    lines = "\n".join(
        f"{p['id']} | Ep {p['segments'][0]['episode']} | {p['duration']:.0f}s | "
        f"{p.get('hook', '')} -> {p.get('cliffhanger', '')}"
        for p in pool
    )
    data = llm.json(prompts.STITCH_SYSTEM, prompts.STITCH_USER.format(show=show, clips=lines), tag="stitch")
    by_id = {p["id"]: p for p in pool}
    out = []
    for s in data.get("stitched", []):
        parts = [by_id[c] for c in s.get("clips", []) if c in by_id]
        if len(parts) < 2:
            continue
        # keep story order: a stranger can't follow clips that jump backwards in time
        parts.sort(key=lambda p: (p["segments"][0]["episode"], p["segments"][0]["start"]))
        raw = {
            "segments": [
                {"start_beat": seg["start_beat"], "end_beat": seg["end_beat"]}
                for p in parts
                for seg in p["segments"]
            ],
            "hook_beat": parts[0]["hook_beat"],
            "cliffhanger_beat": parts[-1]["cliffhanger_beat"],
            "hook": s.get("hook", ""),
            "cliffhanger": s.get("cliffhanger", ""),
            "why": s.get("why", ""),
            "stitched_from": [p["id"] for p in parts],
            "note": "clips re-ordered into story order by code",
        }
        out.append(build(raw, lookup, eps_by_num))
    return out


# --------------------------------------------------------------------------- ranking
def score(p, total_episodes=50):
    """Business score (see business.py). Kept as a thin wrapper for older callers."""
    from .ranking import business_score

    return business_score(p, total_episodes)


def post_reason(p):
    from .ranking import CONFIG

    j = p.get("judge", {})
    bits = []
    if j.get("hook_score", 0) >= 8:
        bits.append("stops the scroll")
    if j.get("cliffhanger_score", 0) >= 8:
        bits.append("strong need to continue")
    if j.get("standalone_score", 0) >= 8:
        bits.append("clear to strangers")
    if min(seg["episode"] for seg in p["segments"]) <= CONFIG["free_episodes"]:
        bits.append("from a free episode (fast payoff before the paywall)")
    if str(j.get("spoiler_risk", "")).lower() == "high":
        bits.append("WARNING: may spoil a major twist")
    if j.get("resolved_inside"):
        bits.append("WARNING: tension resolves inside the clip")
    if j.get("confusing"):
        bits.append(f"risk: {j['confusing']}")
    return "; ".join(bits) or "average on all criteria"


def rank(promos, max_overlap=0.5, total_episodes=None):
    from .ranking import business_score

    total = total_episodes or max(seg["episode"] for p in promos for seg in p["segments"]) if promos else 1
    for p in promos:
        p["score"] = business_score(p, total)
    ranked, dropped = [], []
    for p in sorted(promos, key=lambda p: -p["score"]):
        dup = next((q for q in ranked if overlap_ratio(p, q) > max_overlap), None)
        if dup:
            p["dropped_reason"] = f"overlaps {dup['id']} (ranked higher)"
            dropped.append(p)
        else:
            p["post_reason"] = post_reason(p)
            ranked.append(p)
    for i, p in enumerate(ranked, 1):
        p["rank"] = i
    return ranked, dropped
