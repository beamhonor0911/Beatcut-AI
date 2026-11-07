"""
Promo Finder web app.   Run locally:  streamlit run app.py
"""
import csv, io, json, os, shutil, tempfile, zipfile
from pathlib import Path
import streamlit as st

from run import run
from promo_finder.parser import fmt
from promo_finder.pipeline import clip_text_for_viewer
from promo_finder.parser import parse_show
from promo_finder.llm import PRESETS

st.set_page_config(page_title="Promo Finder", page_icon="🎬", layout="wide")


def parse_show_from_zip(data: bytes):
    """Unpack to a temp folder, parse, delete the folder straight away."""
    tmp = Path(tempfile.mkdtemp(prefix="promo_view_"))
    try:
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            z.extractall(tmp)
        return parse_show(tmp)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
st.title("Promo Finder")
st.caption("Upload a microdrama's screenplays. Get ranked 20-60s promo clips with exact timestamps, "
           "a hook, a cliffhanger and a reason for each.")

LABELS = {"rules": "rules (keyword baseline, no key)", "gemini": "gemini", "groq": "groq",
          "openrouter": "openrouter", "openai": "openai", "anthropic": "anthropic (Claude)",
          "ollama": "ollama (local only)", "custom": "custom (any OpenAI-compatible API)"}


def secret(name):
    try:
        return st.secrets.get(name, "") if name else ""
    except Exception:
        return ""


with st.sidebar:
    st.header("Settings")
    model = st.selectbox("Model", ["rules"] + list(PRESETS), format_func=lambda m: LABELS.get(m, m),
                         help="'rules' is a keyword baseline that needs no API key. Every other option is an AI model.")
    key, model_name, base_url = "", "", ""
    if model != "rules":
        _, default_url, default_model, env = PRESETS[model]
        if model == "custom":
            base_url = st.text_input("Base URL", placeholder="https://api.example.com/v1",
                                     help="Any OpenAI-compatible endpoint. A full .../chat/completions URL also works.")
        model_name = st.text_input("Model name (optional)" if model != "custom" else "Model name",
                                   placeholder=os.environ.get("LLM_MODEL") or default_model or "e.g. gpt-4.1",
                                   help="Leave empty to use the default shown. Type any model your key can use "
                                        "to swap models without changing code.")
        typed = st.text_input(f"API key ({env})", value="", type="password",
                              help="Used for this session only, never stored. Leave empty to use the app's saved key, if any.")
        key = typed or secret(env)
        st.caption(("Using your key" if typed else ("Using the app's saved key" if key else "No key set")) +
                   f" · model: {model_name or os.environ.get('LLM_MODEL') or default_model or '(enter one)'}")
    episodes = st.text_input("Episodes", placeholder="all, or e.g. 1-10")
    stitch = st.checkbox("Also build multi-episode promos", value=True, disabled=model == "rules")

with st.expander("How to use", expanded="ranked" not in st.session_state):
    st.markdown(
        "1. **Upload** a .zip of the show's episode screenplays (.txt files, any folder layout).\n"
        "2. **Pick a model.** `rules` is an instant keyword baseline with no AI. An AI model gives the real "
        "results: it picks moments, a separate blind judge scores them as a stranger would, and code checks "
        "every timestamp and rule.\n"
        "3. **Start small:** Episodes `1-5` takes about 1-3 minutes on free tiers. A full show takes much "
        "longer; keep the page open while it runs.\n"
        "4. **Read the launch batch first**: 6 varied ads to post in launch week. Open the editor brief for "
        "backups, weak spots and time saved. Approve or reject promos, then download.\n\n"
        "**Swap the model** with the Model dropdown and *Model name* box, or use *custom* for any "
        "OpenAI-compatible API with its base URL and key.")

st.info("Privacy: uploaded scripts are processed in a temporary folder that is deleted when the run ends. "
        "Nothing is stored on the server or in the code repository. With an AI model selected, script text "
        "is sent to that model provider for processing.")
upload = st.file_uploader("Show screenplays (.zip of episode .txt files)", type="zip")
go = st.button("Find promos", type="primary", disabled=upload is None)

if go and upload:
    # Privacy: the scripts, model replies and outputs live in one throwaway folder that is deleted
    # as soon as the run ends. Results are kept only in this browser session's memory.
    work = Path(tempfile.mkdtemp(prefix="promo_"))
    box = st.status("Running...", expanded=True)
    try:
        zpath = work / "show.zip"
        zpath.write_bytes(upload.getvalue())
        ranked, summary, out = run(zpath, model, episodes.strip() or None, out_dir=work / "out",
                                   stitch=stitch, progress=box.write, api_key=key or None,
                                   cache_dir=work / "cache", model_name=model_name.strip() or None,
                                   base_url=base_url.strip() or None)
        brief = (Path(out) / "editor_brief.md").read_text(encoding="utf-8")
        eps = {e.number: e for e in parse_show_from_zip(upload.getvalue())}
        viewer = {p["id"]: clip_text_for_viewer(p, eps) for p in ranked}
        box.update(label=f"Found {len(ranked)} promos", state="complete", expanded=False)
        st.session_state.update(ranked=ranked, summary=summary, brief=brief, viewer=viewer, decisions={})
    except Exception as e:
        box.update(label="Run failed", state="error")
        st.error(f"{e}")
    finally:
        shutil.rmtree(work, ignore_errors=True)

if "ranked" in st.session_state:
    ranked, summary = st.session_state.ranked, st.session_state.summary
    c = st.columns(5)
    c[0].metric("Episodes", summary["episodes"])
    c[1].metric("Promos ranked", summary["ranked"])
    c[2].metric("Failed rule checks", summary["failed_checks"])
    c[3].metric("Model calls", summary["llm_stats"].get("calls", 0))
    eff = summary.get("effort_and_cost", {})
    tok = eff.get("tokens_in", 0) + eff.get("tokens_out", 0)
    c[4].metric("Tokens used", f"{tok:,}" if tok else "0",
                help=(f"{eff.get('tokens_in', 0):,} in / {eff.get('tokens_out', 0):,} out"
                      f" ({'measured' if eff.get('tokens_measured') else 'estimated'}). "
                      f"About {eff.get('tokens_in_per_episode', 0):,} in / {eff.get('tokens_out_per_episode', 0):,} "
                      "out per episode." + (f" Cost: ${eff['cost_usd']}." if eff.get('cost_usd') else
                                            " Free tier: set prices in business.py CONFIG for a cost.")))

    brief_text = st.session_state.get("brief", "")
    batch = [p for p in ranked if p.get("launch_slot")]
    st.subheader("Launch batch: post these first")
    st.caption("Highest business score with variety: max 2 ads per story angle, 1 per episode.")
    st.dataframe([{"slot": p["launch_slot"],
                   "clip": " + ".join(f"Ep{s['episode']} {s['start_ts']}-{s['end_ts']}" for s in p["segments"]),
                   "sec": round(p["duration"]), "angle": p.get("judge", {}).get("angle", ""),
                   "ad angle": p.get("judge", {}).get("ad_angle", ""), "hook": p.get("hook", ""),
                   "score": p["score"]} for p in sorted(batch, key=lambda x: x["launch_slot"])],
                 width="stretch", hide_index=True)
    eff = summary.get("effort_and_cost", {})
    if eff:
        st.caption(f"Manual promo hunt for this show: about {eff['manual_editor_min']} min. "
                   f"Reviewing the launch batch: about {eff['tool_review_min']} min.")
    with st.expander("Editor brief"):
        st.markdown(brief_text)
    st.subheader("All promos")
    rows = []
    for p in ranked:
        j = p.get("judge", {})
        rows.append({"rank": p["rank"], "id": p["id"], "score": p["score"],
                     "clip": " + ".join(f"Ep{s['episode']} {s['start_ts']}-{s['end_ts']}" for s in p["segments"]),
                     "sec": round(p["duration"]), "hook": p.get("hook", ""), "cliffhanger": p.get("cliffhanger", ""),
                     "angle": j.get("angle", ""), "spoiler": j.get("spoiler_risk", ""),
                     "verdict": j.get("verdict", ""),
                     "editor": st.session_state.decisions.get(p["id"], "")})
    st.dataframe(rows, width="stretch", hide_index=True)

    pick = st.selectbox("Review a promo", [f"#{p['rank']}  {p['id']}  {p.get('hook', '')[:60]}" for p in ranked])
    p = ranked[int(pick.split()[0][1:]) - 1]
    j = p.get("judge", {})
    left, right = st.columns([3, 2])
    with left:
        st.subheader(f"#{p['rank']} - {p['duration']:.0f} seconds")
        for s in p["segments"]:
            st.markdown(f"**Episode {s['episode']}**, {s['start_ts']} to {s['end_ts']}  "
                        f"(beats {s['start_beat']} to {s['end_beat']})")
        st.markdown(f"**Hook:** {p.get('hook', '')}")
        st.markdown(f"**Cliffhanger:** {p.get('cliffhanger', '')}")
        st.markdown(f"**Why it works:** {p.get('why', '')}")
        st.markdown(f"**Post-order reason:** {p.get('post_reason', '')}")
        if p.get("stitched_from"):
            st.markdown(f"Joined from: {', '.join(p['stitched_from'])}")
        a, b, _ = st.columns([1, 1, 3])
        if a.button("Approve", key=f"ok{p['id']}"):
            st.session_state.decisions[p["id"]] = "approved"
            st.rerun()
        if b.button("Reject", key=f"no{p['id']}"):
            st.session_state.decisions[p["id"]] = "rejected"
            st.rerun()
    with right:
        st.markdown("**Stranger-test scores**")
        st.write({k: j.get(k) for k in ("hook_score", "cliffhanger_score", "standalone_score",
                                         "resolved_inside", "angle", "spoiler_risk", "ad_angle",
                                         "verdict", "confusing")})
        st.caption(f"Scored by: {p.get('judged_by', '?')}"
                   + (f" · Picked by: {p['proposed_by']}" if p.get("proposed_by") else ""))
        flags = __import__("promo_finder.business", fromlist=["x"]).needs_human_check(p)
        if flags:
            st.warning("Check before posting: " + "; ".join(flags))
    with st.expander("What a viewer sees in this clip"):
        st.text(st.session_state.get("viewer", {}).get(p["id"], ""))

    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["rank", "id", "clip", "duration_s", "hook", "cliffhanger", "why", "score", "editor_decision"])
    for r, p in zip(rows, ranked):
        w.writerow([r["rank"], r["id"], r["clip"], p["duration"], r["hook"], r["cliffhanger"], p.get("why", ""),
                    p["score"], st.session_state.decisions.get(p["id"], "")])
    approved = [p for p in ranked if st.session_state.decisions.get(p["id"]) == "approved"]
    gold = io.StringIO()
    gw = csv.writer(gold)
    gw.writerow(["episode", "start", "end", "note"])
    for p in approved:
        for seg in p["segments"]:        # one row per segment, same format as gold_TEMPLATE.csv
            gw.writerow([seg["episode"], seg["start_ts"], seg["end_ts"], f"{p['id']}: {p.get('hook', '')[:60]}"])
    st.download_button(f"Download approved promos as gold.csv ({len(approved)} approved)", gold.getvalue(),
                       "gold.csv", "text/csv", disabled=not approved,
                       help="Editor-approved promos in the evaluation format. Feed it to evaluate.py to "
                            "measure how well later runs or other models match the editor's choices.")
    d1, d2, d3 = st.columns(3)
    if brief_text:
        d3.download_button("Download editor brief (.md)", brief_text, "editor_brief.md", "text/markdown")
    d1.download_button("Download promos (CSV)", buf.getvalue(), "promos_ranked.csv", "text/csv")
    d2.download_button("Download full results (JSON)", json.dumps({"summary": summary, "promos": ranked}, indent=1),
                       "promos_ranked.json", "application/json")