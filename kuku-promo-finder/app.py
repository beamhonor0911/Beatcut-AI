"""
Promo Finder web app.   Run locally:  streamlit run app.py

Sidebar = control room (model, key, episodes, upload, run). Main area = the stage:
launch board, review queue with a phone preview, all promos, coverage, brief and downloads.
"""
import csv, io, json, os, shutil, tempfile, zipfile
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

from run import run
from promo_finder.parser import parse_show
from promo_finder.llm import PRESETS
from promo_finder import business
import ui_parts as ui

st.set_page_config(page_title="Promo Finder", page_icon="🎬", layout="wide")
st.markdown(ui.theme_css(), unsafe_allow_html=True)

VIEWS = ["Home", "Review", "All promos", "Coverage", "Brief and downloads"]
LABELS = {"rules": "Keyword baseline (no key)", "gemini": "Gemini", "groq": "Groq", "openrouter": "OpenRouter",
          "openai": "OpenAI", "anthropic": "Anthropic (Claude)", "ollama": "Ollama (local only)",
          "custom": "Custom (any OpenAI-compatible API)"}

for k, v in {"decisions": {}, "view": VIEWS[0], "focus": None, "scope": "Launch batch", "toast": None}.items():
    st.session_state.setdefault(k, v)


def parse_show_from_zip(data: bytes):
    """Unpack to a temp folder, parse, delete the folder straight away."""
    tmp = Path(tempfile.mkdtemp(prefix="promo_view_"))
    try:
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            z.extractall(tmp)
        return parse_show(tmp)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def embed_html(html_doc, height):
    """st.iframe on new Streamlit, components.html on older versions. The phone puts all text in with
    textContent (never as HTML), so script lines and model output can't inject markup."""
    if hasattr(st, "iframe"):
        st.iframe(html_doc, height=height)
    else:
        import streamlit.components.v1 as components
        components.html(html_doc, height=height)


def secret(name):
    try:
        return st.secrets.get(name, "") if name else ""
    except Exception:
        return ""


# ============================================================================ sidebar: control room
with st.sidebar:
    st.markdown("### Run")
    model = st.selectbox("Model", ["rules"] + list(PRESETS), format_func=lambda m: LABELS.get(m, m),
                         help="The keyword baseline needs no key. Every other option is an AI model.")
    key, model_name, base_url = "", "", ""
    if model != "rules":
        _, default_url, default_model, env = PRESETS[model]
        if model == "custom":
            base_url = st.text_input("Base URL", placeholder="https://api.example.com/v1",
                                     help="Any OpenAI-compatible endpoint. A full .../chat/completions URL also works.")
        model_name = st.text_input("Model name" + ("" if model == "custom" else " (optional)"),
                                   placeholder=os.environ.get("LLM_MODEL") or default_model or "e.g. gpt-4.1",
                                   help="Leave empty for the default shown. Type any model your key can use to swap "
                                        "models without changing code.")
        typed = st.text_input(f"API key ({env})", type="password",
                              help="Used for this session only, never stored. Empty = the app's saved key, if any.")
        key = typed or secret(env)
        st.caption(("Using your key" if typed else ("Using the app's saved key" if key else "No key set")) +
                   f", model {model_name or os.environ.get('LLM_MODEL') or default_model or '(enter one)'}")
    episodes = st.text_input("Episodes", placeholder="All, or a range like 1-5")
    stitch = st.toggle("Also join clips across episodes", value=True, disabled=model == "rules")
    upload = st.file_uploader("Show scripts (.zip of episode .txt files)", type="zip")
    go = st.button("Find promos", type="primary", disabled=upload is None, width="stretch")
    st.caption("Scripts are processed in a temporary folder that is deleted when the run ends. With an AI model, "
               "script text is sent to that provider.")

# ============================================================================ run
if go and upload:
    work = Path(tempfile.mkdtemp(prefix="promo_"))
    box = st.status("Reading the scripts and finding promos...", expanded=True)
    try:
        zpath = work / "show.zip"
        zpath.write_bytes(upload.getvalue())
        ranked, summary, out = run(zpath, model, episodes.strip() or None, out_dir=work / "out", stitch=stitch,
                                   progress=box.write, api_key=key or None, cache_dir=work / "cache",
                                   model_name=model_name.strip() or None, base_url=base_url.strip() or None)
        brief = (Path(out) / "editor_brief.md").read_text(encoding="utf-8")
        rej = json.loads((Path(out) / "rejected_and_duplicates.json").read_text(encoding="utf-8"))
        eps = {e.number: e for e in parse_show_from_zip(upload.getvalue())}
        show_name = upload.name.rsplit(".", 1)[0].replace("-script", "").strip()
        st.session_state.update(
            ranked=ranked, summary=summary, brief=brief, show_name=show_name,
            rows={p["id"]: ui.clip_rows(p, eps) for p in ranked},
            durations={n: e.duration for n, e in eps.items()},
            rejected=rej.get("failed_checks", []), dropped=rej.get("duplicates", []),
            decisions={}, view=VIEWS[0], focus=None, scope="Launch batch")
        box.update(label=f"Found {len(ranked)} promos", state="complete", expanded=False)
    except Exception as e:
        box.update(label="The run stopped", state="error")
        st.error(f"{e}")
    finally:
        shutil.rmtree(work, ignore_errors=True)

# ============================================================================ helpers
def decide(pid, value, queue_ids=None):
    st.session_state.decisions[pid] = value
    st.session_state.toast = f"{'Approved' if value == 'approved' else 'Rejected'} {pid}"
    if queue_ids and pid in queue_ids:                      # move on to the next promo in the queue
        i = queue_ids.index(pid)
        st.session_state.focus = queue_ids[min(i + 1, len(queue_ids) - 1)]


def open_review(pid, scope=None):
    st.session_state.focus = pid
    st.session_state.view = "Review"
    if scope:
        st.session_state.scope = scope


def go_to(pid):
    st.session_state.focus = pid


# ============================================================================ stage
if "ranked" not in st.session_state:
    st.markdown(ui.app_bar("Promo finder for vertical microdramas"), unsafe_allow_html=True)
    st.markdown(ui.hero_html("Find the clips that sell your show",
                             ["Hook in 3 seconds", "Cliffhanger at the cut", "20-60 second ads"],
                             "Upload a show's episode scripts in the sidebar. Get a ranked launch batch of promo "
                             "clips with exact timestamps, then review each one on a phone preview."),
                unsafe_allow_html=True)
    st.markdown(ui.empty_state(), unsafe_allow_html=True)
    with st.expander("How the tool decides"):
        st.markdown(
            "An AI model picks moments by line number, never by timestamp. Code turns those into exact times, "
            "cuts on shot boundaries, and checks every promo: 20-60 seconds, a hook in the first 3 seconds, and "
            "an ending on the cliffhanger. A second, blind AI judge reads each clip as a stranger would and scores "
            "the hook, the cliffhanger and how clear it is. Code then ranks by a business score and picks a varied "
            "launch batch. You approve or reject.\n\n"
            "**Swap the model** in the sidebar: pick a provider and type any model name, or use *Custom* with any "
            "OpenAI-compatible API.")
    st.stop()

ranked, summary = st.session_state.ranked, st.session_state.summary
decisions = st.session_state.decisions
eff = summary.get("effort_and_cost", {})
by_id = {p["id"]: p for p in ranked}
batch = sorted([p for p in ranked if p.get("launch_slot")], key=lambda x: x["launch_slot"])
tok = eff.get("tokens_in", 0) + eff.get("tokens_out", 0)

show_name = st.session_state.get("show_name", summary.get("show"))
st.markdown(ui.app_bar(f"{summary['model']}, {tok:,} tokens"), unsafe_allow_html=True)

if st.session_state.toast:
    st.toast(st.session_state.toast)
    st.session_state.toast = None

view = st.segmented_control("View", VIEWS, key="view", label_visibility="collapsed") or VIEWS[0]

# ---------------------------------------------------------------------------- 1. home
def poster_row(promos, key_prefix, scope):
    cols = st.columns(6, gap="small")
    for col, p in zip(cols, promos[:6]):
        with col:
            slot = p.get("launch_slot") or p["rank"]
            st.markdown(ui.poster_html(p, slot, business.angle_of(p), decisions.get(p["id"], ""),
                                       label="Ad" if p.get("launch_slot") else "Rank"), unsafe_allow_html=True)
            st.button("Review", key=f"{key_prefix}_{p['id']}", on_click=open_review, args=(p["id"], scope),
                      width="stretch")


if view == "Home":
    reviewed = sum(1 for p in batch if decisions.get(p["id"]))
    st.markdown(ui.hero_html(
        show_name,
        [f"{summary['episodes']} episodes", f"{summary['ranked']} promos found", f"{len(batch)} in launch batch",
         f"{summary['failed_checks']} failed checks"],
        f"{len(batch)} ads are ready for launch week, picked for the highest business score with varied story "
        f"angles. {reviewed} of {len(batch)} reviewed so far."), unsafe_allow_html=True)
    h1, h2, _ = st.columns([1.3, 1.1, 3], vertical_alignment="center")
    h1.button("Review launch batch", type="primary", width="stretch", disabled=not batch,
              on_click=open_review, args=(batch[0]["id"] if batch else None, "Launch batch"))
    h2.download_button("Download brief", st.session_state.get("brief", ""), "editor_brief.md", "text/markdown",
                       width="stretch")
    if batch:
        st.progress(reviewed / len(batch), text=f"{reviewed} of {len(batch)} launch ads reviewed")
        st.markdown(ui.row_title("Launch batch", "post these first"), unsafe_allow_html=True)
        poster_row(batch, "rev", "Launch batch")
    else:
        st.info("No promo passed every check on this run. Open Coverage to see what went wrong.")
    by_angle = {}
    for p in ranked:
        by_angle.setdefault(business.angle_of(p), []).append(p)
    for angle, items in sorted(by_angle.items(), key=lambda kv: -kv[1][0]["score"]):
        st.markdown(ui.row_title(angle[0].upper() + angle[1:], f"{len(items)} promo{'s' if len(items) != 1 else ''}"),
                    unsafe_allow_html=True)
        poster_row(items, f"ang_{angle[:4]}", "All promos")
    if eff:
        st.caption(f"Finding these by hand: about {eff['manual_editor_min']} minutes of watching. Reviewing the launch "
                   f"batch here: about {eff['tool_review_min']} minutes. Both are estimates; see the brief.")

# ---------------------------------------------------------------------------- 2. review queue
elif view == "Review":
    scopes = ["Launch batch", "All promos", "Not reviewed"]
    scope = st.segmented_control("Queue", scopes, key="scope") or "Launch batch"
    queue = {"Launch batch": batch, "All promos": ranked,
             "Not reviewed": [p for p in ranked if not decisions.get(p["id"])]}[scope]
    if not queue:
        st.success("Nothing left in this queue. Every promo here has a decision.") if scope == "Not reviewed" \
            else st.info("This queue is empty.")
        st.stop()
    ids = [p["id"] for p in queue]
    if st.session_state.focus not in ids:
        st.session_state.focus = ids[0]
    i = ids.index(st.session_state.focus)
    p = by_id[ids[i]]
    j = p.get("judge", {})
    angle = business.angle_of(p)

    nav = st.columns([1, 1, 4], vertical_alignment="center")
    nav[0].button("Previous", on_click=go_to, args=(ids[max(i - 1, 0)],), disabled=i == 0, width="stretch")
    nav[1].button("Next", on_click=go_to, args=(ids[min(i + 1, len(ids) - 1)],), disabled=i == len(ids) - 1,
                  width="stretch")
    nav[2].markdown(f"Promo **{i + 1}** of **{len(ids)}** in this queue"
                    + (f", launch ad {p['launch_slot']}" if p.get("launch_slot") else f", rank {p['rank']}"))

    phone_col, info_col = st.columns([5, 7], gap="large")
    with phone_col:
        embed_html(ui.phone_html(p, st.session_state.rows.get(p["id"], []),
                                 st.session_state.get("show_name", ""), angle), height=630)
    with info_col:
        st.markdown(f'<span class="pf-angle" style="--ac:{ui.angle_color(angle)}">{ui.esc(angle.capitalize())}</span>'
                    f'<div class="pf-title">{ui.esc(j.get("ad_angle") or p.get("hook", ""))}</div>',
                    unsafe_allow_html=True)
        st.markdown(ui.strip_html(p, st.session_state.durations), unsafe_allow_html=True)
        st.markdown(f'<div class="pf-kv"><b>Hook</b><span>{ui.esc(p.get("hook", ""))}</span></div>'
                    f'<div class="pf-kv"><b>Cliffhanger</b><span>{ui.esc(p.get("cliffhanger", ""))}</span></div>'
                    f'<div class="pf-kv"><b>Why it works</b><span>{ui.esc(p.get("why", ""))}</span></div>',
                    unsafe_allow_html=True)
        st.markdown(ui.score_html(p), unsafe_allow_html=True)
        st.caption(f"Scored by {p.get('judged_by', 'unknown')}"
                   + (f". Picked by {p['proposed_by']}" if p.get("proposed_by") else ""))
        st.markdown(ui.flags_html(business.needs_human_check(p)), unsafe_allow_html=True)
        decision = decisions.get(p["id"], "")
        a, r, s = st.columns([1, 1, 1.3], vertical_alignment="center")
        a.button("Approve", type="primary", on_click=decide, args=(p["id"], "approved", ids), width="stretch",
                 key=f"ap_{p['id']}")
        r.button("Reject", on_click=decide, args=(p["id"], "rejected", ids), width="stretch", key=f"rj_{p['id']}")
        s.markdown({"approved": "Approved", "rejected": "Rejected"}.get(decision, "No decision yet"))
    with st.expander("Read the script for this clip"):
        st.markdown(ui.reader_html(st.session_state.rows.get(p["id"], [])), unsafe_allow_html=True)

# ---------------------------------------------------------------------------- 3. all promos
elif view == "All promos":
    angles = sorted({business.angle_of(p) for p in ranked})
    f1, f2, f3 = st.columns([3, 2, 1], vertical_alignment="bottom")
    pick_angles = f1.multiselect("Story angle", angles, default=angles)
    ep_nums = sorted({s["episode"] for p in ranked for s in p["segments"]}) or [1]
    lo, hi = (f2.slider("Episodes", min(ep_nums), max(ep_nums), (min(ep_nums), max(ep_nums)))
              if len(ep_nums) > 1 else (ep_nums[0], ep_nums[0]))
    only_open = f3.toggle("Not reviewed")
    shown = [p for p in ranked if business.angle_of(p) in pick_angles
             and lo <= p["segments"][0]["episode"] <= hi and not (only_open and decisions.get(p["id"]))]
    df = pd.DataFrame([{
        "Rank": p["rank"], "Launch": f"Ad {p['launch_slot']}" if p.get("launch_slot") else "",
        "Score": p["score"], "Clip": ui.clip_label(p), "Seconds": round(p["duration"]),
        "Angle": business.angle_of(p), "Hook": p.get("hook", ""), "Cliffhanger": p.get("cliffhanger", ""),
        "Decision": decisions.get(p["id"], "").capitalize()} for p in shown])
    st.caption("Select a row to open it in the review queue.")
    if not df.empty:
        event = st.dataframe(df, hide_index=True, width="stretch", on_select="rerun", selection_mode="single-row",
                             key="tbl", column_config={
                                 "Score": st.column_config.ProgressColumn("Score", min_value=0, max_value=10,
                                                                          format="%.1f"),
                                 "Seconds": st.column_config.NumberColumn("Sec", width="small"),
                                 "Hook": st.column_config.TextColumn("Hook", width="large")})
        sel = event.selection.rows if event and hasattr(event, "selection") else []
        if sel:
            p = shown[sel[0]]
            st.button(f"Open rank {p['rank']} in review", type="primary",
                      on_click=open_review, args=(p["id"], "All promos"))
    else:
        st.info("No promos match these filters.")

# ---------------------------------------------------------------------------- 4. coverage
elif view == "Coverage":
    durs = st.session_state.durations
    ep_range = sorted(durs) if durs else list(range(1, summary["episodes"] + 1))
    recs = []
    for e in ep_range:
        launch = sum(1 for p in batch if p["segments"][0]["episode"] == e)
        other = sum(1 for p in ranked if not p.get("launch_slot") and p["segments"][0]["episode"] == e)
        recs += [{"Episode": e, "Kind": "Launch batch", "Promos": launch},
                 {"Episode": e, "Kind": "Other promos", "Promos": other}]
    cdf = pd.DataFrame(recs)
    pick = alt.selection_point(fields=["Episode"], name="ep")
    chart = (alt.Chart(cdf).mark_bar(cornerRadiusTopLeft=3, cornerRadiusTopRight=3).encode(
        x=alt.X("Episode:O", axis=alt.Axis(labelAngle=0, labelOverlap=True)),
        y=alt.Y("Promos:Q", axis=alt.Axis(tickMinStep=1, title=None)),
        color=alt.Color("Kind:N", scale=alt.Scale(domain=["Launch batch", "Other promos"],
                                                  range=[ui.TALLY, "#6E6478"]),
                        legend=alt.Legend(orient="top", title=None)),
        opacity=alt.condition(pick, alt.value(1), alt.value(0.45)),
        tooltip=["Episode", "Kind", "Promos"]).add_params(pick).properties(height=220)
        .configure_view(strokeWidth=0).configure_axis(grid=False, domainColor="#3A3046", labelColor=ui.PAPER)
        .configure_legend(labelColor=ui.PAPER))
    st.markdown("#### Promos per episode")
    st.caption("Click an episode to list its promos. Gaps are episodes where nothing passed the checks.")
    ev = st.altair_chart(chart, on_select="rerun", key="cov", width="stretch")
    chosen = []
    try:
        chosen = [d["Episode"] for d in ev.selection["ep"]]
    except Exception:
        pass
    if chosen:
        e = chosen[0]
        eps_promos = [p for p in ranked if any(s["episode"] == e for s in p["segments"])]
        st.markdown(f"**Episode {e}:** {len(eps_promos)} promo(s)")
        for p in eps_promos:
            c1, c2 = st.columns([5, 1], vertical_alignment="center")
            c1.markdown(f"Rank {p['rank']}, {ui.clip_label(p)}: {p.get('hook', '')}")
            c2.button("Review", key=f"cov_{p['id']}", on_click=open_review, args=(p["id"], "All promos"),
                      width="stretch")
    empty = [e for e in ep_range if not any(p["segments"][0]["episode"] == e for p in ranked)]
    st.caption("Episodes with no promo: " + (", ".join(map(str, empty)) if empty else "none"))

    rejected, dropped = st.session_state.get("rejected", []), st.session_state.get("dropped", [])
    m = st.columns(4)
    m[0].metric("Failed rule checks", len(rejected))
    m[1].metric("Rescued by auto-trim", summary.get("auto_trimmed", 0))
    m[2].metric("Keyword fallbacks", summary.get("keyword_fallbacks", 0))
    m[3].metric("Duplicates removed", len(dropped))

    left, right = st.columns([2, 3], gap="large")
    reasons = {}
    for p in rejected:
        for prob in p.get("problems", []):
            reasons[prob.split(" (")[0]] = reasons.get(prob.split(" (")[0], 0) + 1
    with left:
        st.markdown("#### Why proposals failed")
        if reasons:
            st.markdown(ui.count_bars_html(sorted(reasons.items(), key=lambda x: -x[1])), unsafe_allow_html=True)
        else:
            st.success("Every proposal passed the rule checks on this run.")
        weak = [p for p in ranked if business.needs_human_check(p)]
        st.markdown(f"**{len(weak)} of {len(ranked)} promos need a human check:** keyword scoring, joined or "
                    "trimmed clips, spoilers, or something the judge found confusing.")
    with right:
        st.markdown("#### Failed proposals")
        if rejected:
            st.caption("The model's own descriptions. Code rejected the timing.")
            st.dataframe(pd.DataFrame([{"Clip": ui.clip_label(p) if p.get("segments") else "invalid line numbers",
                                        "Hook": p.get("hook", ""), "Problem": "; ".join(p.get("problems", []))}
                                       for p in rejected]), hide_index=True, width="stretch")
        else:
            st.caption("None on this run.")

# ---------------------------------------------------------------------------- 5. brief and downloads
else:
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
    d[2].download_button("Editor brief", brief_text, "editor_brief.md", "text/markdown", width="stretch",
                         disabled=not brief_text)
    d[3].download_button(f"Approved as gold.csv ({len(approved)})", gold.getvalue(), "gold.csv", "text/csv",
                         width="stretch", disabled=not approved,
                         help="Approved promos in the format evaluate.py reads.")
    st.markdown(brief_text)