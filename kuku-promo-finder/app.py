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
from promo_finder import business
import ui_parts as ui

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
        rej = json.loads((Path(out) / "rejected_and_duplicates.json").read_text(encoding="utf-8"))
        eps = {e.number: e for e in parse_show_from_zip(upload.getvalue())}
        rows = {p["id"]: ui.clip_rows(p, eps) for p in ranked}
        durations = {n: e.duration for n, e in eps.items()}
        box.update(label=f"Found {len(ranked)} promos", state="complete", expanded=False)
        st.session_state.update(ranked=ranked, summary=summary, brief=brief, rows=rows, durations=durations,
                                rejected=rej.get("failed_checks", []), dropped=rej.get("duplicates", []),
                                decisions={})
    except Exception as e:
        box.update(label="Run failed", state="error")
        st.error(f"{e}")
    finally:
        shutil.rmtree(work, ignore_errors=True)

# ----------------------------------------------------------------------------- results
def set_decision(pid, value):
    st.session_state.decisions[pid] = value


def promo_card(p, where, slot=None):
    """One promo: where it sits, what it says, why it scored, what to check, approve/reject."""
    j = p.get("judge", {})
    decision = st.session_state.decisions.get(p["id"], "")
    with st.container(border=True):
        title = f"Ad {slot}: " if slot else f"Rank {p['rank']}: "
        st.markdown(f"#### {title}{ui.clip_label(p)}, {p['duration']:.0f} seconds")
        left, right = st.columns([3, 2], gap="large")
        with left:
            angle = business.angle_of(p)
            if j.get("ad_angle"):
                st.markdown(f"**{j['ad_angle']}**  \n{angle.capitalize()}")
            else:
                st.markdown(angle.capitalize())
            st.markdown(f"**Hook:** {p.get('hook', '')}  \n**Cliffhanger:** {p.get('cliffhanger', '')}  \n"
                        f"**Why it works:** {p.get('why', '')}")
            st.markdown(ui.strip_html(p, st.session_state.durations), unsafe_allow_html=True)
        with right:
            st.markdown(ui.score_bars_html(p.get("score_parts", {})), unsafe_allow_html=True)
            penalties = []
            if str(j.get("spoiler_risk", "")).lower() in ("medium", "high"):
                penalties.append(f"{j['spoiler_risk']} spoiler risk")
            if j.get("resolved_inside"):
                penalties.append("tension resolves inside the clip")
            st.markdown(f"**Score {p['score']}**" + (f", lowered for {' and '.join(penalties)}" if penalties else ""))
            st.caption(f"Scored by {p.get('judged_by', 'unknown')}")
            flags = business.needs_human_check(p)
            if flags:
                st.warning("Check before posting: " + "; ".join(flags))
            b1, b2, b3 = st.columns([1, 1, 1.4])
            b1.button("Approve", key=f"ok_{where}_{p['id']}", on_click=set_decision, args=(p["id"], "approved"),
                      type="primary" if decision == "approved" else "secondary", width="stretch")
            b2.button("Reject", key=f"no_{where}_{p['id']}", on_click=set_decision, args=(p["id"], "rejected"),
                      width="stretch")
            b3.markdown({"approved": "Approved", "rejected": "Rejected"}.get(decision, "Not reviewed yet"))
        with st.expander("Read the clip"):
            st.markdown(ui.reader_html(st.session_state.rows.get(p["id"], [])), unsafe_allow_html=True)


if "ranked" in st.session_state:
    ranked, summary = st.session_state.ranked, st.session_state.summary
    decisions = st.session_state.decisions
    eff = summary.get("effort_and_cost", {})
    batch = sorted([p for p in ranked if p.get("launch_slot")], key=lambda x: x["launch_slot"])

    c = st.columns(5)
    c[0].metric("Episodes", summary["episodes"])
    c[1].metric("Promos found", summary["ranked"])
    c[2].metric("Launch batch", len(batch))
    c[3].metric("Failed rule checks", summary["failed_checks"])
    tok = eff.get("tokens_in", 0) + eff.get("tokens_out", 0)
    c[4].metric("Tokens used", f"{tok:,}", help=(
        f"{eff.get('tokens_in', 0):,} in, {eff.get('tokens_out', 0):,} out "
        f"({'measured' if eff.get('tokens_measured') else 'estimated'}). About "
        f"{eff.get('tokens_in_per_episode', 0):,} in and {eff.get('tokens_out_per_episode', 0):,} out per episode."))

    t1, t2, t3, t4 = st.tabs(["Launch batch", "All promos", "Coverage and failures", "Brief and downloads"])

    # --- 1. launch batch ------------------------------------------------------
    with t1:
        reviewed = sum(1 for p in batch if decisions.get(p["id"]))
        st.markdown(f"The {len(batch)} ads to test in launch week: the highest business scores, with at most "
                    f"{business.CONFIG['max_per_angle']} ads per story angle and one per episode, so the test "
                    "covers different angles.")
        if batch:
            st.progress(reviewed / len(batch), text=f"{reviewed} of {len(batch)} reviewed")
        if eff:
            st.caption(f"Finding these by hand: about {eff['manual_editor_min']} minutes of watching. "
                       f"Reviewing them here: about {eff['tool_review_min']} minutes (estimates, see the brief).")
        for p in batch:
            promo_card(p, "batch", slot=p["launch_slot"])
        if not batch:
            st.info("No promo passed all checks. See Coverage and failures for what went wrong.")

    # --- 2. all promos --------------------------------------------------------
    with t2:
        angles = sorted({business.angle_of(p) for p in ranked})
        f1, f2, f3 = st.columns([2, 2, 1])
        pick_angles = f1.multiselect("Story angle", angles, default=angles)
        ep_nums = sorted({s["episode"] for p in ranked for s in p["segments"]}) or [1]
        lo, hi = (f2.slider("Episodes", min(ep_nums), max(ep_nums), (min(ep_nums), max(ep_nums)))
                  if len(ep_nums) > 1 else (ep_nums[0], ep_nums[0]))
        only_open = f3.checkbox("Not reviewed only")
        shown = [p for p in ranked if business.angle_of(p) in pick_angles
                 and lo <= p["segments"][0]["episode"] <= hi and not (only_open and decisions.get(p["id"]))]
        st.dataframe([{"rank": p["rank"], "launch": str(p.get("launch_slot") or ""), "score": p["score"],
                       "clip": ui.clip_label(p), "sec": round(p["duration"]), "angle": business.angle_of(p),
                       "hook": p.get("hook", ""), "cliffhanger": p.get("cliffhanger", ""),
                       "editor": decisions.get(p["id"], "")} for p in shown],
                     width="stretch", hide_index=True)
        if shown:
            pick = st.selectbox("Open a promo", [p["id"] for p in shown],
                                format_func=lambda pid: next(f"Rank {p['rank']}: {ui.clip_label(p)}, "
                                                             f"{p.get('hook', '')[:60]}" for p in shown if p["id"] == pid))
            promo_card(next(p for p in shown if p["id"] == pick), "all")
        else:
            st.info("No promos match these filters.")

    # --- 3. coverage and failures --------------------------------------------
    with t3:
        import pandas as pd
        n_eps = summary["episodes"]
        first_ep = min(st.session_state.durations) if st.session_state.durations else 1
        ep_range = list(range(first_ep, first_ep + n_eps))
        launch_eps = [p["segments"][0]["episode"] for p in batch]
        other = [s["episode"] for p in ranked if not p.get("launch_slot") for s in p["segments"][:1]]
        df = pd.DataFrame({"Launch batch": [launch_eps.count(e) for e in ep_range],
                           "Other promos": [other.count(e) for e in ep_range]},
                          index=pd.Index(ep_range, name="Episode"))
        st.markdown("**Promos per episode.** Gaps are episodes where nothing passed the checks.")
        st.bar_chart(df, height=220, color=["#e11d48", "#94a3b8"])
        empty = [e for e in ep_range if df.loc[e].sum() == 0]
        st.caption("Episodes with no promo: " + (", ".join(map(str, empty)) if empty else "none"))

        rejected, dropped = st.session_state.get("rejected", []), st.session_state.get("dropped", [])
        m = st.columns(4)
        m[0].metric("Failed rule checks", len(rejected))
        m[1].metric("Rescued by auto-trim", summary.get("auto_trimmed", 0))
        m[2].metric("Keyword fallbacks", summary.get("keyword_fallbacks", 0))
        m[3].metric("Duplicates removed", len(dropped))

        reasons = {}
        for p in rejected:
            for prob in p.get("problems", []):
                key = prob.split(" (")[0]
                reasons[key] = reasons.get(key, 0) + 1
        if reasons:
            st.markdown("**Why proposals failed**")
            st.dataframe([{"reason": k, "count": v} for k, v in sorted(reasons.items(), key=lambda x: -x[1])],
                         hide_index=True)
            st.markdown("**Failed proposals** (the model's own descriptions; the code rejected the timing)")
            st.dataframe([{"clip": ui.clip_label(p) if p.get("segments") else "invalid beat IDs",
                           "hook": p.get("hook", ""), "problems": "; ".join(p.get("problems", []))}
                          for p in rejected], width="stretch", hide_index=True)
        else:
            st.success("Every proposal passed the rule checks on this run.")
        weak = [p for p in ranked if business.needs_human_check(p)]
        st.markdown(f"**Needs a human check: {len(weak)} of {len(ranked)} promos.** "
                    "Reasons include keyword scoring, joined or trimmed clips, spoilers, and anything the judge "
                    "found confusing.")

    # --- 4. brief and downloads -----------------------------------------------
    with t4:
        brief_text = st.session_state.get("brief", "")
        approved = [p for p in ranked if decisions.get(p["id"]) == "approved"]
        buf = io.StringIO()
        w = csv.writer(buf)
        w.writerow(["rank", "launch_slot", "id", "clip", "duration_s", "angle", "ad_angle", "hook", "cliffhanger",
                    "why", "score", "editor_decision"])
        for p in ranked:
            w.writerow([p["rank"], p.get("launch_slot", ""), p["id"], ui.clip_label(p), p["duration"],
                        business.angle_of(p), p.get("judge", {}).get("ad_angle", ""), p.get("hook", ""),
                        p.get("cliffhanger", ""), p.get("why", ""), p["score"], decisions.get(p["id"], "")])
        gold = io.StringIO()
        gw = csv.writer(gold)
        gw.writerow(["episode", "start", "end", "note"])
        for p in approved:
            for seg in p["segments"]:
                gw.writerow([seg["episode"], seg["start_ts"], seg["end_ts"], f"{p['id']}: {p.get('hook', '')[:60]}"])
        d = st.columns(4)
        d[0].download_button("Promos (CSV)", buf.getvalue(), "promos_ranked.csv", "text/csv", width="stretch")
        d[1].download_button("Full results (JSON)", json.dumps({"summary": summary, "promos": ranked}, indent=1),
                             "promos_ranked.json", "application/json", width="stretch")
        d[2].download_button("Editor brief (Markdown)", brief_text, "editor_brief.md", "text/markdown",
                             width="stretch", disabled=not brief_text)
        d[3].download_button(f"Approved as gold.csv ({len(approved)})", gold.getvalue(), "gold.csv", "text/csv",
                             width="stretch", disabled=not approved,
                             help="Approved promos in the format evaluate.py reads.")
        st.markdown(brief_text)