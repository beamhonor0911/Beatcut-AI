"""
Turns beat IDs into real clips with real timestamps, then checks them.

Cut rule: a cut must land on an existing camera-shot boundary and never in the
middle of a spoken line. That's how an editor would cut, and it means the
timestamps we output always exist in the screenplay.
"""

import itertools

from ..ingest.parser import fmt

MIN_PROMO, MAX_PROMO = 20.0, 60.0
HOOK_WINDOW = 3.0  # hook must start within the first 3 seconds
EPS = 0.05


def _inside_dialogue(ep, t):
    return any(b.kind == "DIALOGUE" and b.start + EPS < t < b.end - EPS for b in ep.beats)


MAX_LEAD_IN = 1.5  # never start more than 1.5s before the hook: the hook must land in the first 3s


def snap_start(ep, t):
    """Start on a shot boundary just before the hook if one is close (<=1.5s); otherwise start on
    the hook beat itself. Snapping back to the start of a long shot used to push the hook past 3s."""
    options = [
        b.start
        for b in ep.beats
        if b.kind == "CAMERA"
        and t - MAX_LEAD_IN - EPS <= b.start <= t + EPS
        and not _inside_dialogue(ep, b.start)
    ]
    return max(options) if options else t


def snap_end(ep, t):
    """Earliest shot end >= t that isn't mid-dialogue (fallback: t)."""
    options = [
        b.end for b in ep.beats if b.kind == "CAMERA" and b.end >= t - EPS and not _inside_dialogue(ep, b.end)
    ]
    return min(options) if options else t


def make_segment(episodes_by_num, lookup, start_id, end_id):
    """Beat IDs -> {'episode', 'start', 'end'} snapped to clean cut points."""
    a, b = lookup[start_id], lookup[end_id]
    if a.episode != b.episode:
        raise ValueError(f"segment {start_id}..{end_id} crosses episodes; use two segments")
    ep = episodes_by_num[a.episode]
    start = snap_start(ep, a.start)
    end = snap_end(ep, max(b.end, a.end))
    if end <= start:
        raise ValueError(f"segment {start_id}..{end_id} has end before start")
    return {
        "episode": a.episode,
        "start": start,
        "end": end,
        "start_beat": start_id,
        "end_beat": end_id,
        "start_ts": fmt(start),
        "end_ts": fmt(end),
    }


def segment_beats(episodes_by_num, seg, include_camera=True):
    ep = episodes_by_num[seg["episode"]]
    return [
        b
        for b in ep.beats
        if b.start >= seg["start"] - EPS
        and b.end <= seg["end"] + EPS
        and (include_camera or b.kind != "CAMERA")
    ]


def duration(segments):
    return round(sum(s["end"] - s["start"] for s in segments), 2)


def check_promo(episodes_by_num, lookup, promo):
    """Automatic rule checks. Returns a list of problems (empty = passes)."""
    problems = []
    segs = promo["segments"]
    d = duration(segs)
    if d < MIN_PROMO:
        problems.append(f"too short ({d:.1f}s < {MIN_PROMO:.0f}s)")
    if d > MAX_PROMO:
        problems.append(f"too long ({d:.1f}s > {MAX_PROMO:.0f}s)")
    hook = lookup.get(promo.get("hook_beat", ""))
    if hook is None:
        problems.append("hook beat missing")
    else:
        first = segs[0]
        if hook.episode != first["episode"] or not (
            first["start"] - EPS <= hook.start <= first["start"] + HOOK_WINDOW
        ):
            problems.append(f"hook not in first {HOOK_WINDOW:.0f}s")
    cliff = lookup.get(promo.get("cliffhanger_beat", ""))
    if cliff is None:
        problems.append("cliffhanger beat missing")
    else:
        last = segs[-1]
        if cliff.episode != last["episode"] or not (last["start"] <= cliff.start <= last["end"] + EPS):
            problems.append("cliffhanger not in last segment")
        elif last["end"] - cliff.end > 6:
            problems.append("clip runs >6s past the cliffhanger")
    for a, b in itertools.pairwise(segs):
        if a["episode"] == b["episode"] and b["start"] < a["end"] - EPS:
            problems.append("segments overlap")
    return problems


def overlap_ratio(p, q):
    """Time overlap between two promos (0..1, relative to the shorter one)."""
    inter = 0.0
    for s in p["segments"]:
        for t in q["segments"]:
            if s["episode"] == t["episode"]:
                inter += max(0.0, min(s["end"], t["end"]) - max(s["start"], t["start"]))
    shorter = min(duration(p["segments"]), duration(q["segments"])) or 1
    return inter / shorter
