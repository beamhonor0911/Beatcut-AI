"""
Business layer: turns judged clips into what a growth / promo team actually uses.

Promos are paid user-acquisition ads. Every week a new show needs a BATCH of varied ads on day one,
because ad platforms reward testing several angles and single ads go stale fast.

All business assumptions live in CONFIG so they can be argued with and changed in one place.
"""

from collections import Counter

CONFIG = {
    # How much each signal matters (sums to 1). Hook and cliffhanger dominate: they are the brief's
    # definition of a promo and map to thumb-stop rate and click-through.
    "weights": {"thumb_stop": 0.35, "need_to_continue": 0.35, "standalone": 0.15, "funnel_fit": 0.15},
    # Assumption: the first N episodes are free. A viewer acquired by a promo from a free episode
    # reaches the payoff before the paywall; a promo from episode 45 makes them pay through 44 episodes.
    "free_episodes": 10,
    "spoiler_penalty": {"low": 0.0, "medium": 0.5, "high": 1.5},
    "resolved_penalty": 2.0,  # tension resolved inside the clip kills the urge to click
    "skip_penalty": 1.0,  # blind judge would scroll past
    "launch_batch_size": 6,  # ads to test in launch week
    "max_per_angle": 2,  # variety: no more than 2 ads selling the same story angle
    "max_per_episode": 1,
    # Effort assumptions for the editor-time estimate (labelled as assumptions in the brief)
    "manual_minutes_per_runtime_minute": 2.0,  # watch + scrub + log timestamps
    "review_minutes_per_promo": 2.0,  # editor checks one suggested clip
    # Optional prices (USD per 1M tokens) for the cost line; 0 = free tier
    "price_in_per_m": 0.0,
    "price_out_per_m": 0.0,
}

ANGLES = [
    "betrayal & humiliation",
    "revenge & comeback",
    "danger & violence",
    "secret & reveal",
    "romance & desire",
    "family cruelty",
    "mystery & threat",
]

ANGLE_WORDS = {  # fallback when the LLM judge is unavailable
    "betrayal & humiliation": r"cannot marry|abandon|humiliat|jilt|betray|beneath|plain|shame|disown|cast",
    "revenge & comeback": r"dignity|regret|you will pay|never again|how dare|stand tall|ashamed",
    "danger & violence": r"strike|punch|blood|knife|sword|fire|flame|guard|collaps|iron|burn|attack",
    "secret & reveal": r"duke|ring|signet|secret|truth|who are you|identity|unmask|reveal",
    "romance & desire": r"kiss|love|touch|husband|wife|marry me|accept my hand|hold",
    "family cruelty": r"mother|father|sister|stepmother|family|daughter|matriarch",
    "mystery & threat": r"poison|someone is|footsteps|door|intruder|who did|dying|illness",
}


def funnel_fit(first_episode, total_episodes):
    """10 for free episodes, sliding down to 3 at the last episode."""
    free = CONFIG["free_episodes"]
    if first_episode <= free:
        return 10.0
    span = max(1, total_episodes - free)
    return round(10.0 - 7.0 * (first_episode - free) / span, 2)


def business_score(p, total_episodes):
    j = p.get("judge", {})
    if not j or "error" in j:
        return 0.0
    w = CONFIG["weights"]
    first_ep = min(s["episode"] for s in p["segments"])
    parts = {
        "thumb_stop": j.get("hook_score", 0),
        "need_to_continue": j.get("cliffhanger_score", 0),
        "standalone": j.get("standalone_score", 0),
        "funnel_fit": funnel_fit(first_ep, total_episodes),
    }
    s = sum(w[k] * parts[k] for k in w)
    s -= CONFIG["spoiler_penalty"].get(str(j.get("spoiler_risk", "low")).lower(), 0.0)
    if j.get("resolved_inside"):
        s -= CONFIG["resolved_penalty"]
    if j.get("verdict") == "skip":
        s -= CONFIG["skip_penalty"]
    p["score_parts"] = parts
    return round(s, 2)


def angle_of(p):
    a = str(p.get("judge", {}).get("angle", "")).lower().strip()
    return a if a in ANGLES else "other"


def select_launch_batch(ranked):
    """Best promos subject to variety rules: max 2 per angle, max 1 per episode."""
    n, per_angle, per_ep = CONFIG["launch_batch_size"], CONFIG["max_per_angle"], CONFIG["max_per_episode"]
    batch, angles, eps = [], Counter(), Counter()
    for p in ranked:
        a, e = angle_of(p), p["segments"][0]["episode"]
        if p.get("judge", {}).get("verdict") == "skip":
            continue
        if angles[a] >= per_angle or eps[e] >= per_ep:
            continue
        batch.append(p)
        angles[a] += 1
        eps[e] += 1
        if len(batch) >= n:
            break
    return batch


def needs_human_check(p):
    """Reasons an editor should look closely before this goes live."""
    flags = []
    j = p.get("judge", {})
    if str(p.get("judged_by", "")).startswith("rules"):
        flags.append("scored by keyword fallback, not the AI judge")
    if p.get("stitched_from"):
        flags.append("joined from several clips: check the cuts flow")
    if p.get("proposed_by"):
        flags.append("picked by keyword fallback because the AI found no valid promo in this episode")
    if p.get("auto_trimmed"):
        flags.append("middle cut out automatically: check it still makes sense")
    if str(j.get("spoiler_risk", "")).lower() == "high":
        flags.append("may spoil a major twist")
    if j.get("confusing"):
        flags.append(f"judge found confusing: {j['confusing']}")
    return flags


def effort_and_cost(episodes, llm_stats, est_tokens, batch_size=None):
    runtime_min = sum(e.duration for e in episodes) / 60
    manual = runtime_min * CONFIG["manual_minutes_per_runtime_minute"]
    n = CONFIG["launch_batch_size"] if batch_size is None else batch_size
    review = n * CONFIG["review_minutes_per_promo"]
    tin = llm_stats.get("in_tokens") or est_tokens["in"]
    tout = llm_stats.get("out_tokens") or est_tokens["out"]
    cost = tin / 1e6 * CONFIG["price_in_per_m"] + tout / 1e6 * CONFIG["price_out_per_m"]
    n_eps = max(1, len(episodes))
    return {
        "show_runtime_min": round(runtime_min, 1),
        "manual_editor_min": round(manual),
        "tokens_in_per_episode": int(tin / n_eps),
        "tokens_out_per_episode": int(tout / n_eps),
        "tool_review_min": round(review),
        "tokens_in": int(tin),
        "tokens_out": int(tout),
        "tokens_measured": bool(llm_stats.get("in_tokens")),
        "cost_usd": round(cost, 3),
    }


def editor_brief(show, model_name, batch, ranked, rejected, summary, effort):
    def segs(p):
        return " + ".join(f"Ep{s['episode']} {s['start_ts']}-{s['end_ts']}" for s in p["segments"])

    L = [
        f"# Promo brief: {show}",
        "",
        f"Model: {model_name}. Episodes: {summary['episodes']}. Promos found: {len(ranked)} "
        f"(after {summary['failed_checks']} failed rule checks and "
        f"{summary['duplicates_dropped']} duplicates removed).",
        "",
        "## Launch batch (post these first)",
        "",
        "Picked for the highest business score, with variety: at most "
        f"{CONFIG['max_per_angle']} ads per story angle and {CONFIG['max_per_episode']} per episode, "
        "so launch week tests different angles instead of six versions of one scene.",
        "",
        "| # | Clip | Sec | Angle | Ad angle | Hook | Cliffhanger | Score |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for i, p in enumerate(batch, 1):
        j = p.get("judge", {})
        L.append(
            f"| {i} | {segs(p)} | {p['duration']:.0f} | {angle_of(p)} | {j.get('ad_angle', '')} | "
            f"{p.get('hook', '')} | {p.get('cliffhanger', '')} | {p['score']} |"
        )
    L += ["", "## Why each one", ""]
    for i, p in enumerate(batch, 1):
        flags = needs_human_check(p)
        L.append(
            f"{i}. **{segs(p)}**: {p.get('why', '')} "
            f"({p.get('post_reason', '')})" + (f" Check: {'; '.join(flags)}." if flags else "")
        )
    backups = [p for p in ranked if p not in batch][:6]
    L += ["", "## Backups (swap in when an ad goes stale)", ""]
    for p in backups:
        L.append(f"- {segs(p)} ({p['duration']:.0f}s, {angle_of(p)}): {p.get('hook', '')}")
    covered = {s["episode"] for p in ranked for s in p["segments"]}
    missing = [e for e in range(1, summary["episodes"] + 1) if e not in covered]
    L += [
        "",
        "## Where the tool is weak on this show",
        "",
        f"- {len(rejected)} proposals failed the rule checks (see rejected_and_duplicates.json).",
        f"- Episodes with no usable promo: {', '.join(map(str, missing)) or 'none'}.",
        f"- Promos needing a human check: "
        f"{sum(bool(needs_human_check(p)) for p in ranked)} of {len(ranked)}.",
        "",
        "## Effort and cost",
        "",
        f"- Show runtime: {effort['show_runtime_min']} min. Manual promo hunt (assumed "
        f"{CONFIG['manual_minutes_per_runtime_minute']:.0f} min per runtime minute): "
        f"about {effort['manual_editor_min']} min.",
        f"- With this tool: about {effort['tool_review_min']} min to review the launch batch "
        f"({len(batch)} promos at {CONFIG['review_minutes_per_promo']:.0f} min each).",
        f"- Model tokens: {effort['tokens_in']:,} in / {effort['tokens_out']:,} out "
        f"({'measured' if effort['tokens_measured'] else 'estimated'}). "
        + (
            f"Cost: ${effort['cost_usd']}."
            if effort["cost_usd"]
            else "Cost: free tier (set prices in CONFIG to estimate paid cost)."
        ),
        f"- Per episode: about {effort['tokens_in_per_episode']:,} tokens in / "
        f"{effort['tokens_out_per_episode']:,} out, "
        f"so a 50-episode show needs about {effort['tokens_in_per_episode'] * 50:,} in / "
        f"{effort['tokens_out_per_episode'] * 50:,} out.",
        "",
        "All assumptions (weights, free episodes, effort) are in promo_finder/business.py CONFIG.",
    ]
    return "\n".join(L)
