"""
Find promos in a microdrama.

  python run.py --input data/show1 --model rules            # no API key, keyword baseline
  python run.py --input data/show1 --model gemini           # free Gemini key in GEMINI_API_KEY
  python run.py --input show.zip  --model groq --episodes 1-5
"""
import argparse, csv, json, time, zipfile, tempfile
from pathlib import Path

from promo_finder.ingest.parser import parse_show, beat_lookup, fmt
from promo_finder.pipeline import ranking as business
from promo_finder.pipeline import stages as pipeline


def load_input(path):
    from promo_finder.ingest.parser import find_episode_folder
    p = Path(path)
    if p.suffix.lower() == ".zip":
        tmp = Path(tempfile.mkdtemp())
        zipfile.ZipFile(p).extractall(tmp)
        p = tmp
    p = find_episode_folder(p)
    return p, p.name


def episode_filter(spec):
    if not spec:
        return None
    a, _, b = spec.partition("-")
    return set(range(int(a), int(b or a) + 1))


def run(input_path, model="rules", episodes=None, out_dir=None, stitch=True, progress=print, api_key=None,
        cache_only=False, cache_dir=None, model_name=None, base_url=None):
    folder, show = load_input(input_path)
    eps = parse_show(folder)
    if Path(input_path).suffix.lower() == ".zip":      # scripts are now in memory: delete the unpacked copy
        import shutil
        tmp_root = Path(tempfile.gettempdir())
        top = folder
        while top.parent != tmp_root and top.parent != top:
            top = top.parent
        if top.parent == tmp_root:
            shutil.rmtree(top, ignore_errors=True)
    keep = episode_filter(episodes)
    if keep:
        eps = [e for e in eps if e.number in keep]
        if not eps:
            raise ValueError(f"No episodes in range {episodes}")
    eps_by_num = {e.number: e for e in eps}
    lookup = beat_lookup(eps)
    log, t0 = [], time.time()
    progress(f"Parsed {len(eps)} episodes, {len(lookup)} beats from '{show}'")

    llm = None
    if model != "rules":
        from promo_finder.llm.client import LLM
        llm = LLM(model, model=model_name or None, api_key=api_key, cache_only=cache_only,
                  cache_dir=cache_dir, base_url=base_url or None)
        if cache_only:
            progress("Cache-only mode: using saved model replies, no API calls")

    # 1. propose (+ automatic checks and one repair round)
    candidates = []
    for ep in eps:
        if llm:
            try:
                built = pipeline.propose_llm(llm, show, ep, lookup, eps_by_num, log)
            except Exception as e:
                log.append({"episode": ep.number, "step": "propose", "error": str(e)[:300]})
                progress(f"  Ep {ep.number:02d}: skipped ({str(e)[:90]})")
                continue
        else:
            built = pipeline.propose_rules(ep, lookup, eps_by_num)
        if llm and not any(not p["problems"] for p in built):
            # AI found nothing usable here: fall back to the keyword picker for one clip.
            # It still goes through the AI judge, and it is flagged for a human check.
            fb = pipeline.propose_rules(ep, lookup, eps_by_num, per_episode=1)
            for p in fb:
                p["proposed_by"] = "keyword fallback (AI found no valid promo)"
            if fb:
                log.append({"episode": ep.number, "step": "fallback", "added": len(fb)})
                progress(f"  Ep {ep.number:02d}: AI found no valid promo, added 1 keyword pick for the AI judge to score")
            built += fb
        candidates += built
        progress(f"  Ep {ep.number:02d}: {sum(not p['problems'] for p in built)} valid / {len(built)} proposed")

    for i, p in enumerate(candidates, 1):
        p["id"] = f"P{i:03d}"
    valid = [p for p in candidates if not p["problems"]]
    rejected = [p for p in candidates if p["problems"]]

    # 2. judge as a stranger (separate prompt, no context)
    progress(f"Judging {len(valid)} valid promos...")
    if llm:
        pipeline.judge_llm(llm, valid, eps_by_num, lookup=lookup, log=log)
    else:
        for p in valid:
            p["judge"] = pipeline.judge_rules(p, lookup, eps_by_num)
            p["judged_by"] = "rules baseline"
    total_eps = max(e.number for e in eps)
    for p in valid:
        p["score"] = pipeline.score(p, total_eps)

    # 3. stitched multi-episode promos (LLM only), judged the same way
    if llm and stitch and len(valid) >= 4:
        try:
            st = pipeline.stitch_llm(llm, show, valid, lookup, eps_by_num)
            for i, p in enumerate(st, 1):
                p["id"] = f"S{i:02d}"
            ok = [p for p in st if not p["problems"]]
            rejected += [p for p in st if p["problems"]]
            pipeline.judge_llm(llm, ok, eps_by_num, lookup=lookup, log=log)
            valid += ok
            progress(f"Stitched: {len(ok)} valid / {len(st)} proposed")
        except Exception as e:
            log.append({"step": "stitch", "error": str(e)})

    # 4. rank
    ranked, dropped = pipeline.rank(valid, total_episodes=total_eps)
    batch = business.select_launch_batch(ranked)
    for i, p in enumerate(batch, 1):
        p["launch_slot"] = i

    # 5. write raw outputs
    stamp = time.strftime("%Y%m%d-%H%M%S")
    out = Path(out_dir or f"outputs/{show[:40].strip()}_{model}_{stamp}")
    out.mkdir(parents=True, exist_ok=True)
    (out / "promos_ranked.json").write_text(json.dumps(ranked, indent=1), encoding="utf-8")
    (out / "rejected_and_duplicates.json").write_text(json.dumps(
        {"failed_checks": rejected, "duplicates": dropped}, indent=1), encoding="utf-8")
    with open(out / "promos_ranked.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["rank", "launch_slot", "id", "score", "segments (episode start-end)", "duration_s", "angle",
                    "ad_angle", "spoiler_risk", "hook", "cliffhanger", "why", "hook_score", "cliff_score",
                    "standalone_score", "verdict", "post_reason", "needs_human_check", "judged_by"])
        for p in ranked:
            j = p.get("judge", {})
            segs = " + ".join(f"Ep{s['episode']} {s['start_ts']}-{s['end_ts']}" for s in p["segments"])
            w.writerow([p["rank"], p.get("launch_slot", ""), p["id"], p["score"], segs, p["duration"],
                        business.angle_of(p), j.get("ad_angle", ""), j.get("spoiler_risk", ""), p.get("hook", ""),
                        p.get("cliffhanger", ""), p.get("why", ""), j.get("hook_score"), j.get("cliffhanger_score"),
                        j.get("standalone_score"), j.get("verdict"), p.get("post_reason"),
                        "; ".join(business.needs_human_check(p)), p.get("judged_by", "")])
    summary = {
        "show": show, "model": llm.name if llm else "rules-baseline", "episodes": len(eps),
        "seconds": round(time.time() - t0, 1), "proposed": len(candidates) + sum(1 for p in rejected if p.get("stitched_from")),
        "valid": len(valid), "failed_checks": len(rejected), "duplicates_dropped": len(dropped),
        "ranked": len(ranked), "llm_stats": llm.stats if llm else {}, "step_log": log,
    }
    from promo_finder.ingest.parser import compact_transcript
    est_in = sum(len(compact_transcript(e)) for e in eps) / 4 * 1.4 + sum(p["duration"] for p in valid) * 12
    effort = business.effort_and_cost(eps, summary["llm_stats"], {"in": est_in if llm else 0,
                                                                  "out": len(candidates) * 250 if llm else 0},
                                      batch_size=len(batch))
    summary["effort_and_cost"] = effort
    summary["launch_batch"] = [p["id"] for p in batch]
    summary["auto_trimmed"] = sum(1 for p in valid if p.get("auto_trimmed"))
    summary["keyword_fallbacks"] = sum(1 for p in valid if p.get("proposed_by"))
    summary["business_config"] = business.CONFIG
    (out / "run_log.json").write_text(json.dumps(summary, indent=1), encoding="utf-8")
    brief = business.editor_brief(show, summary["model"], batch, ranked, rejected, summary, effort)
    (out / "editor_brief.md").write_text(brief, encoding="utf-8")
    progress(f"Done in {summary['seconds']}s -> {out}")
    return ranked, summary, out


if __name__ == "__main__":
    import sys
    for stream in (sys.stdout, sys.stderr):   # never crash on printing special characters (Windows consoles)
        try:
            stream.reconfigure(errors="replace")
        except Exception:
            pass
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True, help="folder of episode .txt files, or a .zip")
    ap.add_argument("--model", default="rules",
                    help="rules | gemini | groq | openrouter | openai | anthropic | ollama | custom")
    ap.add_argument("--model-name", help="override the provider's default model, e.g. openai/gpt-oss-20b")
    ap.add_argument("--base-url", help="for --model custom: any OpenAI-compatible base URL")
    ap.add_argument("--episodes", help="e.g. 1-10 (default: all)")
    ap.add_argument("--out")
    ap.add_argument("--no-stitch", action="store_true")
    ap.add_argument("--cache-only", action="store_true",
                    help="no API calls: rebuild results from saved model replies (e.g. after quota runs out)")
    a = ap.parse_args()
    ranked, summary, out = run(a.input, a.model, a.episodes, a.out, not a.no_stitch, cache_only=a.cache_only,
                               model_name=a.model_name, base_url=a.base_url)
    print(f"\nLaunch batch ({len(summary['launch_batch'])} ads, varied angles): see {out / 'editor_brief.md'}")
    print("\nTop 10:")
    for p in ranked[:10]:
        segs = " + ".join(f"Ep{s['episode']} {s['start_ts']}-{s['end_ts']}" for s in p["segments"])
        slot = f"L{p['launch_slot']}" if p.get("launch_slot") else "  "
        print(f"{p['rank']:2d}. {slot} [{p['score']:.1f}] {segs} ({p['duration']:.0f}s) "
              f"{business.angle_of(p)[:18]:18s} {p.get('hook', '')[:55]}")