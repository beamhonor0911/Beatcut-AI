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

with st.sidebar:
    st.header("Settings")
    model = st.selectbox("Model", ["rules"] + list(PRESETS),
                         help="'rules' is a keyword baseline that needs no API key.")
    key = ""
    if model != "rules":
        env = PRESETS[model][3]
        try:
            default = st.secrets.get(env, "") if env else ""
        except Exception:
            default = ""
        key = st.text_input(f"{env}", value="", type="password",
                            help="Stays in this session only. Free keys: Google AI Studio or Groq.") or default
    episodes = st.text_input("Episodes", placeholder="all, or e.g. 1-10")
    stitch = st.checkbox("Also build multi-episode promos", value=True, disabled=model == "rules")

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
                                   cache_dir=work / "cache")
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
    c[3].metric("Duplicates removed", summary["duplicates_dropped"])
    c[4].metric("Model calls", summary["llm_stats"].get("calls", 0))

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
                                         "resolved_inside", "verdict", "confusing")})
    with st.expander("What a viewer sees in this clip"):
        st.text(st.session_state.get("viewer", {}).get(p["id"], ""))

    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["rank", "id", "clip", "duration_s", "hook", "cliffhanger", "why", "score", "editor_decision"])
    for r, p in zip(rows, ranked):
        w.writerow([r["rank"], r["id"], r["clip"], p["duration"], r["hook"], r["cliffhanger"], p.get("why", ""),
                    p["score"], st.session_state.decisions.get(p["id"], "")])
    d1, d2, d3 = st.columns(3)
    if brief_text:
        d3.download_button("Download editor brief (.md)", brief_text, "editor_brief.md", "text/markdown")
    d1.download_button("Download promos (CSV)", buf.getvalue(), "promos_ranked.csv", "text/csv")
    d2.download_button("Download full results (JSON)", json.dumps({"summary": summary, "promos": ranked}, indent=1),
                       "promos_ranked.json", "application/json")
