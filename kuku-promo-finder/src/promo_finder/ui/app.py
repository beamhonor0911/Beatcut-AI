"""
Promo.Finder — Premium Dark Cinematic AI Creator Intelligence Platform.
World-class SaaS redesign inspired by Linear, Vercel, Arc Browser, and futuristic AI creative tools.
"""
import csv
import io
import json
import os
import shutil
import tempfile
import zipfile
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

from run import run
from promo_finder.ingest.parser import parse_show
from promo_finder.llm.client import PRESETS
from promo_finder.pipeline import ranking as business
from . import ui_parts as ui


def main() -> None:
    # ── Page Configuration ────────────────────────────────────────────────────────
    st.set_page_config(
        page_title="Promo.Finder — AI Creator Intelligence",
        page_icon="🎬",
        layout="wide",
        initial_sidebar_state="expanded",
    )

    # Apply Dark Cinematic AI Theme CSS
    st.markdown(ui.theme_css(), unsafe_allow_html=True)

    # ── Views & Presets ───────────────────────────────────────────────────────────
    VIEWS = [
        "Overview",
        "Discover Promos",
        "Hook Intelligence",
        "Promo Preview Lab",
        "Analytics",
        "Projects",
        "History",
        "Settings",
    ]

    VIEW_LABELS = {
        "Overview": "⊞  Overview",
        "Discover Promos": "✦  Discover Promos",
        "Hook Intelligence": "⚡ Hook Intelligence",
        "Promo Preview Lab": "📱 Promo Preview Lab",
        "Analytics": "📊 Analytics",
        "Projects": "📁 Projects",
        "History": "⏱ History",
        "Settings": "⚙  Settings",
    }

    MODEL_LABELS = {
        "rules": "Keyword baseline (no key required)",
        "gemini": "Gemini 2.0 / 1.5 (Google)",
        "groq": "Groq Llama 3.3 (Ultra Fast)",
        "openrouter": "OpenRouter (Multi-model)",
        "openai": "OpenAI (GPT-4o / mini)",
        "anthropic": "Anthropic (Claude 3.5)",
        "ollama": "Ollama (Local offline)",
        "custom": "Custom (Any OpenAI-compatible API)",
    }

    # ── Session State Defaults ────────────────────────────────────────────────────
    for k, v in {
        "decisions": {},
        "view": VIEWS[0],
        "nav_radio": VIEWS[0],
        "pending_view": None,
        "focus": None,
        "scope": "Launch batch",
        "toast": None,
        "selected_model": "rules",
        "episodes_input": "",
        "stitch_toggle": True,
        "just_completed_discovery": False,
    }.items():
        st.session_state.setdefault(k, v)

    # Process any queued navigation change BEFORE any widget is created
    if st.session_state.get("pending_view"):
        st.session_state["nav_radio"] = st.session_state["pending_view"]
        st.session_state["view"] = st.session_state["pending_view"]
        st.session_state["pending_view"] = None


    # ── Navigation & Helper Functions ─────────────────────────────────────────────
    def set_view(page, focus_id=None):
        """Safely queue a navigation transition to be applied before widget creation."""
        st.session_state["view"] = page
        st.session_state["pending_view"] = page
        if focus_id:
            st.session_state["focus"] = focus_id


    def navigate_to(page, focus_id=None):
        set_view(page, focus_id)
        st.rerun()


    def open_preview(pid, scope=None):
        set_view("Promo Preview Lab", pid)
        if scope:
            st.session_state.scope = scope
        st.rerun()


    def decide(pid, value, queue_ids=None):
        st.session_state.decisions[pid] = value
        st.session_state.toast = f"{'✓ Approved' if value == 'approved' else '✕ Rejected'} {pid}"
        if queue_ids and pid in queue_ids:
            i = queue_ids.index(pid)
            st.session_state.focus = queue_ids[min(i + 1, len(queue_ids) - 1)]


    def parse_show_from_zip(data: bytes):
        """Unpack to a temp folder, parse episode text files, then delete."""
        tmp = Path(tempfile.mkdtemp(prefix="promo_view_"))
        try:
            with zipfile.ZipFile(io.BytesIO(data)) as z:
                z.extractall(tmp)
            return parse_show(tmp)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


    def embed_html(html_doc, height):
        """Embed interactive HTML (phone simulation) safely."""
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


    def load_sample_show():
        """Load the included sample show (Show 1, 10 episodes) for instant evaluation."""
        sample_path = Path(__file__).resolve().parents[3] / "data" / "show1_sample.zip"
        if not sample_path.exists():
            st.error("Sample show zip file not found in data/show1_sample.zip.")
            return

        with tempfile.TemporaryDirectory(prefix="sample_eval_") as tmp_dir:
            work = Path(tmp_dir)
            ranked, summary, out = run(
                sample_path,
                "rules",
                None,
                out_dir=work / "out",
                stitch=True
            )
            brief = (Path(out) / "editor_brief.md").read_text(encoding="utf-8")
            rej = json.loads((Path(out) / "rejected_and_duplicates.json").read_text(encoding="utf-8"))
            eps = {e.number: e for e in parse_show_from_zip(sample_path.read_bytes())}

            st.session_state.update(
                ranked=ranked,
                summary=summary,
                brief=brief,
                show_name="Show 1 (Sample Microdrama)",
                rows={p["id"]: ui.clip_rows(p, eps) for p in ranked},
                durations={n: e.duration for n, e in eps.items()},
                rejected=rej.get("failed_checks", []),
                dropped=rej.get("duplicates", []),
                decisions={},
                focus=ranked[0]["id"] if ranked else None,
                scope="Launch batch",
                toast="Loaded Show 1 sample package (10 episodes, 18 promos discovered)!"
            )
            st.session_state.just_completed_discovery = True
            set_view("Hook Intelligence")
            st.rerun()


    # ── Left Sidebar Navigation (Linear / Arc Inspired) ───────────────────────────
    with st.sidebar:
        st.markdown(ui.sidebar_brand_html(), unsafe_allow_html=True)

        def _on_radio_change():
            st.session_state.view = st.session_state.nav_radio

        selected_view = st.radio(
            "Navigation",
            VIEWS,
            key="nav_radio",
            format_func=lambda v: VIEW_LABELS.get(v, v),
            label_visibility="collapsed",
            on_change=_on_radio_change
        )
        if st.session_state.view != st.session_state.nav_radio:
            st.session_state.view = st.session_state.nav_radio

        st.markdown('<div style="margin: 18px 0 10px; border-bottom: 1px solid rgba(255,255,255,0.08);"></div>', unsafe_allow_html=True)

        # Active Project & Model Pill
        if "ranked" in st.session_state:
            show_title = st.session_state.get("show_name", "Current Show")
            total_p = len(st.session_state.ranked)
            batch_p = sum(1 for p in st.session_state.ranked if p.get("launch_slot"))
            st.markdown(
                f'<div style="background:{ui.SURFACE};border:1px solid rgba(139,92,246,0.3);border-radius:12px;padding:12px;margin-bottom:12px">'
                f'  <div style="font-size:0.7rem;text-transform:uppercase;color:{ui.CYAN};font-weight:700;letter-spacing:0.06em">Active Project</div>'
                f'  <div style="font-size:0.92rem;font-weight:800;color:#fff;margin-top:2px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis">🎬 {ui.esc(show_title)}</div>'
                f'  <div style="font-size:0.75rem;color:{ui.MUTED};margin-top:4px">{total_p} promos • {batch_p} in launch batch</div>'
                f'</div>',
                unsafe_allow_html=True
            )
        else:
            st.markdown(
                f'<div style="background:{ui.CARD};border:1px solid {ui.BORDER};border-radius:12px;padding:12px;margin-bottom:12px">'
                f'  <div style="font-size:0.7rem;text-transform:uppercase;color:{ui.MUTED};font-weight:700">Project Status</div>'
                f'  <div style="font-size:0.85rem;color:{ui.PAPER};margin-top:2px">No show loaded yet</div>'
                f'  <div style="font-size:0.75rem;color:{ui.MUTED};margin-top:4px">Upload scripts in Studio</div>'
                f'</div>',
                unsafe_allow_html=True
            )

        # User Profile Section at Bottom
        st.markdown(
            f'<div class="pf-sidebar-profile">'
            f'  <div class="pf-user-avatar">AS</div>'
            f'  <div class="pf-user-meta">'
            f'    <div class="pf-user-name">Anshumaan Sharma</div>'
            f'    <div class="pf-user-role">Lead Creative Editor</div>'
            f'  </div>'
            f'</div>',
            unsafe_allow_html=True
        )

    # ── Notifications / Toasts ────────────────────────────────────────────────────
    if st.session_state.toast:
        st.toast(st.session_state.toast)
        st.session_state.toast = None

    # Active show metadata if available
    has_data = "ranked" in st.session_state
    ranked = st.session_state.get("ranked", [])
    summary = st.session_state.get("summary", {})
    decisions = st.session_state.get("decisions", {})
    show_name = st.session_state.get("show_name", summary.get("show", ""))
    batch = sorted([p for p in ranked if p.get("launch_slot")], key=lambda x: x["launch_slot"]) if has_data else []
    by_id = {p["id"]: p for p in ranked} if has_data else {}

    # ── Top Navigation Bar & Quick Jump Pills ──────────────────────────────────────
    top_col1, top_col2 = st.columns([7, 5], vertical_alignment="center")
    with top_col1:
        st.markdown(ui.top_nav_html(st.session_state.view, show_name if has_data else None, len(ranked)), unsafe_allow_html=True)
    with top_col2:
        if has_data:
            qj1, qj2, qj3 = st.columns([1.3, 1.3, 1.4])
            if qj1.button(f"⚡ {len(ranked)} Promos", key="tb_hooks", use_container_width=True):
                navigate_to("Hook Intelligence")
            if qj2.button("📱 9:16 Lab", key="tb_lab", use_container_width=True):
                navigate_to("Promo Preview Lab")
            if qj3.button("⊞ Overview", key="tb_ov", use_container_width=True):
                navigate_to("Overview")


    # ==============================================================================
    # 1. MAIN DASHBOARD — COMMAND CENTER (OVERVIEW)
    # ==============================================================================
    if st.session_state.view == "Overview":
        # Hero Section
        st.markdown(ui.command_center_hero_html(
            "Turn your stories into scroll-stopping promos.",
            "Discover powerful hooks, emotional moments, and cliffhangers from your Kuku FM episode scripts using AI."
        ), unsafe_allow_html=True)

        # Hero CTA Buttons
        cta1, cta2, _ = st.columns([1.5, 1.4, 4], vertical_alignment="center")
        cta1.button("✦ Discover New Promos", type="primary", use_container_width=True,
                    on_click=navigate_to, args=("Discover Promos",))
        cta2.button("📁 View Projects", use_container_width=True,
                    on_click=navigate_to, args=("Projects",))

        st.markdown("<div style='height: 12px;'></div>", unsafe_allow_html=True)

        # Four Compact Analytics Cards
        ep_count = summary.get("episodes", 0) if has_data else 0
        promo_count = len(ranked) if has_data else 0
        avg_hook = (sum(p.get("score_parts", {}).get("thumb_stop", 0) for p in ranked) / max(1, len(ranked))) if has_data else 0.0
        st.markdown(ui.analytics_kpi_cards_html(ep_count, promo_count, avg_hook, 1 if has_data else 0, is_ready=has_data), unsafe_allow_html=True)

        if has_data:
            # Active Project & AI Discovery Overview
            st.markdown(ui.recent_project_card_html(show_name, summary.get("episodes", 0), len(ranked), summary.get("model", "Rules Baseline")), unsafe_allow_html=True)
            st.markdown(ui.ai_discovery_insights_html(summary, ranked), unsafe_allow_html=True)

            # Launch Batch Spotlight (Top 6 ads for launch week)
            reviewed = sum(1 for p in batch if decisions.get(p["id"]))
            st.markdown(
                f'<div style="display:flex;align-items:center;justify-content:space-between;margin:28px 0 14px">'
                f'  <div>'
                f'    <div style="font-size:1.3rem;font-weight:800;color:#fff">Launch Batch Spotlight</div>'
                f'    <div style="font-size:0.85rem;color:{ui.MUTED}">Top-performing ad moments selected for launch week ({reviewed}/{len(batch)} reviewed)</div>'
                f'  </div>'
                f'</div>',
                unsafe_allow_html=True
            )

            if batch:
                st.progress(reviewed / max(1, len(batch)), text=f"{reviewed} of {len(batch)} launch ads reviewed")
                cols = st.columns(min(6, len(batch)), gap="small")
                for col, p in zip(cols, batch[:6]):
                    with col:
                        slot = p.get("launch_slot") or p["rank"]
                        st.markdown(ui.poster_html(p, slot, business.angle_of(p), decisions.get(p["id"], ""), label="Ad"), unsafe_allow_html=True)
                        st.button("Review in Lab", key=f"ov_btn_{p['id']}", on_click=open_preview, args=(p["id"], "Launch batch"), use_container_width=True)

            # Quick Actions Row
            st.markdown("<div style='height: 16px;'></div>", unsafe_allow_html=True)
            qa1, qa2, qa3, qa4 = st.columns(4)
            qa1.button("⚡ Review All Promos", use_container_width=True, on_click=navigate_to, args=("Hook Intelligence",))
            qa2.button("📱 Open 9:16 Preview Lab", use_container_width=True, on_click=navigate_to, args=("Promo Preview Lab",))
            qa3.button("📊 View Deep Analytics", use_container_width=True, on_click=navigate_to, args=("Analytics",))
            qa4.button("⏱ Export & History", use_container_width=True, on_click=navigate_to, args=("History",))

        else:
            # Realistic empty state with instant sample loading
            st.markdown(ui.empty_state(), unsafe_allow_html=True)
            e1, e2, _ = st.columns([2.0, 1.8, 3])
            e1.button("⚡ Load Sample Microdrama (10 Episodes)", type="primary", use_container_width=True,
                      on_click=load_sample_show)
            e2.button("✦ Upload Custom Scripts", use_container_width=True,
                      on_click=navigate_to, args=("Discover Promos",))


    # ==============================================================================
    # 2. PROMO DISCOVERY STUDIO
    # ==============================================================================
    elif st.session_state.view == "Discover Promos":
        st.markdown(
            f'<div style="margin-bottom:24px">'
            f'  <div style="font-size:1.8rem;font-weight:800;letter-spacing:-0.03em;color:#fff">Promo Discovery Studio</div>'
            f'  <div style="font-size:0.95rem;color:{ui.MUTED};margin-top:4px">'
            f'    Upload episode screenplays (.zip), select your AI intelligence engine, and detect scroll-stopping promo moments.'
            f'  </div>'
            f'</div>',
            unsafe_allow_html=True
        )

        # If a show is ALREADY loaded, show a prominent banner to jump straight to review!
        if has_data:
            st.markdown(ui.active_show_banner_html(show_name, len(ranked)), unsafe_allow_html=True)
            ab1, ab2, _ = st.columns([1.6, 1.6, 3])
            ab1.button("⚡ Jump to Hook Intelligence & Review", type="primary", use_container_width=True,
                       on_click=navigate_to, args=("Hook Intelligence",))
            ab2.button("📱 Open 9:16 Preview Lab", use_container_width=True,
                       on_click=navigate_to, args=("Promo Preview Lab",))
            st.markdown("<div style='height: 18px; border-bottom: 1px solid rgba(255,255,255,0.08); margin-bottom: 22px;'></div>", unsafe_allow_html=True)

        studio_col1, studio_col2 = st.columns([7, 5], gap="large")

        with studio_col1:
            st.markdown(
                f'<div style="font-size:1.05rem;font-weight:700;color:{ui.PAPER};margin-bottom:10px;display:flex;align-items:center;gap:8px">'
                f'  {ui.icon_svg("upload", 18, ui.VIOLET)} Script Upload Workspace'
                f'</div>',
                unsafe_allow_html=True
            )
            upload = st.file_uploader(
                "Upload Show Scripts (.zip archive containing episode .txt files)",
                type="zip",
                help="Upload a .zip file with episode scripts. Each .txt file represents an episode screenplay with dialogue and action beats."
            )

            if upload:
                st.markdown(
                    f'<div style="background:{ui.CARD};border:1px solid rgba(139,92,246,0.3);border-radius:14px;padding:14px 18px;margin-top:12px;'
                    f'     display:flex;align-items:center;justify-content:space-between">'
                    f'  <div style="display:flex;align-items:center;gap:12px">'
                    f'    <div style="color:{ui.CYAN}">{ui.icon_svg("film", 20, ui.CYAN)}</div>'
                    f'    <div>'
                    f'      <div style="font-weight:700;color:#fff;font-size:0.9rem">{ui.esc(upload.name)}</div>'
                    f'      <div style="font-size:0.75rem;color:{ui.MUTED}">{upload.size / 1024:.1f} KB • ZIP archive loaded</div>'
                    f'    </div>'
                    f'  </div>'
                    f'  <span style="background:rgba(16,185,129,0.15);color:#10B981;padding:4px 10px;border-radius:999px;font-size:0.72rem;font-weight:700">Ready to Analyze</span>'
                    f'</div>',
                    unsafe_allow_html=True
                )
            else:
                st.markdown(
                    f'<div style="background:rgba(139,92,246,0.06);border:1px dashed rgba(139,92,246,0.25);border-radius:14px;padding:16px 20px;margin-top:12px;'
                    f'     display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:12px">'
                    f'  <div>'
                    f'    <div style="font-weight:700;color:{ui.PAPER};font-size:0.9rem">No custom script uploaded yet?</div>'
                    f'    <div style="font-size:0.8rem;color:{ui.MUTED}">Load our included sample microdrama package to test the pipeline immediately.</div>'
                    f'  </div>'
                    f'</div>',
                    unsafe_allow_html=True
                )
                st.button("⚡ Load Sample Script Package (10 Episodes)", use_container_width=True, on_click=load_sample_show)

        with studio_col2:
            st.markdown(
                f'<div style="font-size:1.05rem;font-weight:700;color:{ui.PAPER};margin-bottom:10px;display:flex;align-items:center;gap:8px">'
                f'  {ui.icon_svg("settings", 18, ui.CYAN)} Engine Configuration'
                f'</div>',
                unsafe_allow_html=True
            )

            model = st.selectbox(
                "AI Intelligence Engine",
                ["rules"] + list(PRESETS),
                format_func=lambda m: MODEL_LABELS.get(m, m),
                index=0,
                help="Keyword baseline requires no API key. Advanced models leverage LLMs to detect emotional hooks and cliffhangers."
            )

            key, model_name, base_url = "", "", ""
            if model != "rules":
                _, default_url, default_model, env = PRESETS[model]
                with st.expander(f"Model Credentials & Endpoints ({env})", expanded=True):
                    if model == "custom":
                        base_url = st.text_input("Base URL", placeholder="https://api.example.com/v1")
                    model_name = st.text_input(
                        "Model Name" + ("" if model == "custom" else " (optional override)"),
                        placeholder=os.environ.get("LLM_MODEL") or default_model or "e.g. gpt-4o-mini"
                    )
                    typed_key = st.text_input(f"API Key ({env})", type="password", help="Entered key is used for this session only.")
                    key = typed_key or secret(env)
                    st.caption("Key status: " + ("Custom key provided" if typed_key else ("Environment secret loaded" if key else "No API key configured")))

            episodes = st.text_input("Episode Filter (Optional)", placeholder="All episodes, or a range like 1-5")
            stitch = st.toggle("Join clips across episodes (Multi-episode arc)", value=True, disabled=model == "rules")

            st.markdown("<div style='height: 12px;'></div>", unsafe_allow_html=True)
            go = st.button("🚀 Discover Promos & Jump to Results", type="primary", use_container_width=True, disabled=upload is None)

        # Execution Progress & Pipeline Runner
        if go and upload:
            work = Path(tempfile.mkdtemp(prefix="promo_run_"))
            progress_box = st.status("🎬 Starting Promo Discovery...", expanded=True)
            try:
                progress_box.update(label="📂 Stage 1/5: Reading episode scripts...")
                zpath = work / "show.zip"
                zpath.write_bytes(upload.getvalue())

                progress_box.update(label="🧠 Stage 2/5: Analyzing story structure & narrative beats...")

                def _progress(msg):
                    progress_box.write(f"⚙️ {msg}")

                progress_box.update(label="⚡ Stage 3/5: Discovering scroll-stopping hooks...")
                ranked_res, summary_res, out_res = run(
                    zpath, model, episodes.strip() or None, out_dir=work / "out", stitch=stitch,
                    progress=_progress, api_key=key or None, cache_dir=work / "cache",
                    model_name=model_name.strip() or None, base_url=base_url.strip() or None
                )

                progress_box.update(label="🎭 Stage 4/5: Scoring cliffhangers & emotional suspense...")
                brief_text = (Path(out_res) / "editor_brief.md").read_text(encoding="utf-8")
                rej_data = json.loads((Path(out_res) / "rejected_and_duplicates.json").read_text(encoding="utf-8"))

                progress_box.update(label="🎬 Stage 5/5: Building 9:16 phone previews & ranking...")
                parsed_eps = {e.number: e for e in parse_show_from_zip(upload.getvalue())}
                show_lbl = upload.name.rsplit(".", 1)[0].replace("-script", "").strip()

                st.session_state.update(
                    ranked=ranked_res,
                    summary=summary_res,
                    brief=brief_text,
                    show_name=show_lbl,
                    rows={p["id"]: ui.clip_rows(p, parsed_eps) for p in ranked_res},
                    durations={n: e.duration for n, e in parsed_eps.items()},
                    rejected=rej_data.get("failed_checks", []),
                    dropped=rej_data.get("duplicates", []),
                    decisions={},
                    focus=ranked_res[0]["id"] if ranked_res else None,
                    scope="Launch batch",
                    toast=f"Discovery complete! Ranked {len(ranked_res)} promos for {show_lbl}."
                )
                progress_box.update(label=f"✅ Discovery Complete: {len(ranked_res)} Promos Ready! Jumping to Hook Intelligence...", state="complete", expanded=False)

                # AUTOMATIC JUMP TO RESULTS SCREEN (Hook Intelligence)
                set_view("Hook Intelligence")
                st.session_state.just_completed_discovery = True
                st.rerun()

            except Exception as err:
                progress_box.update(label="❌ Discovery Stopped with Error", state="error")
                st.error(f"Error during discovery run: {err}")
            finally:
                shutil.rmtree(work, ignore_errors=True)


    # ==============================================================================
    # 3. HOOK INTELLIGENCE
    # ==============================================================================
    elif st.session_state.view == "Hook Intelligence":
        if not has_data:
            st.info("No promo discoveries available yet. Run a discovery in the Studio or load our sample microdrama.")
            if st.button("⚡ Load Sample Microdrama", type="primary"):
                load_sample_show()
            st.stop()

        # Celebratory Completion Banner (shows when discovery just finished or jumped)
        if st.session_state.get("just_completed_discovery"):
            st.markdown(ui.discovery_complete_banner_html(show_name, len(ranked), len(batch)), unsafe_allow_html=True)
            jb1, jb2, jb3, _ = st.columns([1.5, 1.5, 1.5, 2.5])
            jb1.button("📱 Open 9:16 Preview Lab", type="primary", use_container_width=True,
                       on_click=navigate_to, args=("Promo Preview Lab",))
            jb2.button("⊞ View Command Center", use_container_width=True,
                       on_click=navigate_to, args=("Overview",))
            jb3.button("📥 Export Results & Brief", use_container_width=True,
                       on_click=navigate_to, args=("History",))
            st.markdown("<div style='height: 14px;'></div>", unsafe_allow_html=True)
            st.session_state.just_completed_discovery = False

        st.markdown(
            f'<div style="margin-bottom:20px">'
            f'  <div style="font-size:1.8rem;font-weight:800;letter-spacing:-0.03em;color:#fff">Hook Intelligence</div>'
            f'  <div style="font-size:0.95rem;color:{ui.MUTED};margin-top:4px">'
            f'    Review AI-discovered hooks, emotional suspense moments, and editorial scores across all episodes.'
            f'  </div>'
            f'</div>',
            unsafe_allow_html=True
        )

        # Filter Bar
        angles_all = sorted({business.angle_of(p) for p in ranked})
        ep_nums_all = sorted({s["episode"] for p in ranked for s in p["segments"]}) or [1]

        f_col1, f_col2, f_col3, f_col4 = st.columns([3, 2, 2, 2], vertical_alignment="bottom")
        sel_angles = f_col1.multiselect("Story Angle", angles_all, default=angles_all)
        lo_ep, hi_ep = (
            f_col2.slider("Episode Range", min(ep_nums_all), max(ep_nums_all), (min(ep_nums_all), max(ep_nums_all)))
            if len(ep_nums_all) > 1 else (ep_nums_all[0], ep_nums_all[0])
        )
        min_score = f_col3.slider("Minimum Score", 0.0, 10.0, 0.0, step=0.5)
        filter_status = f_col4.selectbox("Review Status", ["All", "Pending", "Approved", "Rejected"])

        # Search filter
        search_q = st.text_input("Filter by keyword, dialogue, or character", placeholder="e.g. bride, father, revenge...").strip().lower()

        # Filter calculation
        filtered = []
        for p in ranked:
            angle_p = business.angle_of(p)
            ep_p = p["segments"][0]["episode"]
            dec_p = decisions.get(p["id"], "pending")
            score_p = p.get("score", 0)

            if angle_p not in sel_angles:
                continue
            if not (lo_ep <= ep_p <= hi_ep):
                continue
            if score_p < min_score:
                continue
            if filter_status == "Approved" and dec_p != "approved":
                continue
            if filter_status == "Rejected" and dec_p != "rejected":
                continue
            if filter_status == "Pending" and dec_p in ("approved", "rejected"):
                continue
            if search_q:
                text_corpus = (p.get("hook", "") + " " + p.get("cliffhanger", "") + " " + p.get("why", "")).lower()
                if search_q not in text_corpus:
                    continue
            filtered.append(p)

        st.caption(f"Showing **{len(filtered)}** of **{len(ranked)}** discovered promos")

        # Grid of Cards
        if filtered:
            card_cols = st.columns(2, gap="medium")
            for i, p in enumerate(filtered):
                with card_cols[i % 2]:
                    slot = p.get("launch_slot")
                    dec = decisions.get(p["id"], "")
                    st.markdown(ui.hook_card_html(p, slot=slot, decision=dec), unsafe_allow_html=True)

                    # Interactive Action Bar for each card
                    b1, b2, b3 = st.columns([1, 1, 1.4])
                    b1.button("✓ Approve", key=f"hk_ap_{p['id']}", on_click=decide, args=(p["id"], "approved"), use_container_width=True)
                    b2.button("✕ Reject", key=f"hk_rj_{p['id']}", on_click=decide, args=(p["id"], "rejected"), use_container_width=True)
                    b3.button("📱 Preview in Lab", key=f"hk_pv_{p['id']}", on_click=open_preview, args=(p["id"], "All promos"), use_container_width=True)
                    st.markdown("<div style='height: 8px;'></div>", unsafe_allow_html=True)
        else:
            st.info("No promo moments match your current filter criteria.")


    # ==============================================================================
    # 4. PROMO PREVIEW LAB (9:16 VERTICAL PHONE STUDIO)
    # ==============================================================================
    elif st.session_state.view == "Promo Preview Lab":
        if not has_data:
            st.info("No promo discoveries available to preview. Run a discovery in the Studio or load our sample microdrama.")
            if st.button("⚡ Load Sample Microdrama", type="primary"):
                load_sample_show()
            st.stop()

        scopes = ["Launch batch", "All promos", "Not reviewed"]
        scope = st.segmented_control("Queue", scopes, key="scope") or "Launch batch"
        queue = {
            "Launch batch": batch,
            "All promos": ranked,
            "Not reviewed": [p for p in ranked if not decisions.get(p["id"])]
        }.get(scope, batch)

        if not queue:
            st.success("All promos in this queue have been reviewed! Switch queue above.")
            st.stop()

        ids = [p["id"] for p in queue]
        if st.session_state.focus not in ids:
            st.session_state.focus = ids[0]

        curr_idx = ids.index(st.session_state.focus)
        p = by_id[ids[curr_idx]]
        j = p.get("judge", {})
        angle = business.angle_of(p)

        # Queue Navigator
        slot_desc = f" • <b>Launch Ad {p['launch_slot']}</b>" if p.get("launch_slot") else f" • Rank #{p['rank']}"
        nav1, nav2, nav3 = st.columns([1, 1, 4], vertical_alignment="center")
        nav1.button("← Previous", disabled=curr_idx == 0, on_click=navigate_to, args=("Promo Preview Lab", ids[max(0, curr_idx - 1)]), use_container_width=True)
        nav2.button("Next →", disabled=curr_idx == len(ids) - 1, on_click=navigate_to, args=("Promo Preview Lab", ids[min(len(ids) - 1, curr_idx + 1)]), use_container_width=True)
        nav3.markdown(
            f'<span style="font-size:0.95rem;color:{ui.PAPER}">'
            f'Promo <b>{curr_idx + 1}</b> of <b>{len(ids)}</b> in queue'
            f'{slot_desc}'
            f'</span>',
            unsafe_allow_html=True
        )

        st.markdown("<div style='height: 12px;'></div>", unsafe_allow_html=True)

        # Split Studio Layout
        phone_col, info_col = st.columns([5, 7], gap="large")

        with phone_col:
            embed_html(ui.phone_html(p, st.session_state.rows.get(p["id"], []), show_name, angle), height=640)

        with info_col:
            st.markdown(
                f'<div style="margin-bottom:12px">'
                f'  <span class="pf-angle" style="--ac:{ui.angle_color(angle)}">{ui.esc(angle.capitalize())}</span>'
                f'  <div style="font-size:1.5rem;font-weight:800;color:#fff;margin-top:8px">{ui.esc(j.get("ad_angle") or p.get("hook", ""))}</div>'
                f'</div>',
                unsafe_allow_html=True
            )

            st.markdown(ui.strip_html(p, st.session_state.durations), unsafe_allow_html=True)

            st.markdown(
                f'<div style="background:{ui.CARD};border:1px solid {ui.BORDER};border-radius:14px;padding:16px;margin:14px 0">'
                f'  <div class="pf-kv"><b>Opening Hook</b><span>{ui.esc(p.get("hook", ""))}</span></div>'
                f'  <div class="pf-kv"><b>Cliffhanger</b><span>{ui.esc(p.get("cliffhanger", ""))}</span></div>'
                f'  <div class="pf-kv"><b>Why It Works</b><span>{ui.esc(p.get("why", ""))}</span></div>'
                f'</div>',
                unsafe_allow_html=True
            )

            st.markdown(ui.score_html(p), unsafe_allow_html=True)
            st.markdown(ui.flags_html(business.needs_human_check(p)), unsafe_allow_html=True)

            # Decision Buttons
            curr_decision = decisions.get(p["id"], "")
            dec_col1, dec_col2, dec_col3 = st.columns([1.2, 1.2, 1.6], vertical_alignment="center")
            dec_col1.button("✓ Approve", type="primary", on_click=decide, args=(p["id"], "approved", ids), use_container_width=True, key=f"lab_ap_{p['id']}")
            dec_col2.button("✕ Reject", on_click=decide, args=(p["id"], "rejected", ids), use_container_width=True, key=f"lab_rj_{p['id']}")
            dec_col3.markdown(
                f'<span style="font-size:0.9rem;font-weight:700;color:{"#10B981" if curr_decision == "approved" else ("#EF4444" if curr_decision == "rejected" else ui.MUTED)}">'
                f'{curr_decision.capitalize() if curr_decision else "No decision yet"}'
                f'</span>',
                unsafe_allow_html=True
            )

        # Script Reader Expander
        with st.expander("Synchronized Script Line Inspector"):
            st.markdown(ui.reader_html(st.session_state.rows.get(p["id"], [])), unsafe_allow_html=True)


    # ==============================================================================
    # 5. ANALYTICS
    # ==============================================================================
    elif st.session_state.view == "Analytics":
        if not has_data:
            st.info("No analytics data available yet. Run a discovery in the Studio or load our sample microdrama.")
            if st.button("⚡ Load Sample Microdrama", type="primary"):
                load_sample_show()
            st.stop()

        st.markdown(
            f'<div style="margin-bottom:24px">'
            f'  <div style="font-size:1.8rem;font-weight:800;letter-spacing:-0.03em;color:#fff">Performance & Discovery Analytics</div>'
            f'  <div style="font-size:0.95rem;color:{ui.MUTED};margin-top:4px">'
            f'    Comprehensive metrics on hook distributions, episode coverage, story angles, and editor efficiency.'
            f'  </div>'
            f'</div>',
            unsafe_allow_html=True
        )

        eff = summary.get("effort_and_cost", {})
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Episodes Processed", summary.get("episodes", 0))
        m2.metric("Promos Ranked", len(ranked))
        m3.metric("Rule Pass Rate", f"{100 * summary.get('ranked', 0) / max(1, summary.get('proposed', 1)):.0f}%")
        m4.metric("Est. Editor Time Saved", f"{max(0, eff.get('manual_editor_min', 0) - eff.get('tool_review_min', 0))} mins")

        st.markdown("<div style='height: 16px;'></div>", unsafe_allow_html=True)

        # Chart 1: Promos Per Episode (Altair)
        durs = st.session_state.durations
        ep_range = sorted(durs) if durs else list(range(1, summary.get("episodes", 1) + 1))
        recs = []
        for e in ep_range:
            l_cnt = sum(1 for p in batch if p["segments"][0]["episode"] == e)
            o_cnt = sum(1 for p in ranked if not p.get("launch_slot") and p["segments"][0]["episode"] == e)
            recs += [
                {"Episode": f"Ep {e}", "Kind": "Launch Batch", "Promos": l_cnt},
                {"Episode": f"Ep {e}", "Kind": "Other Promos", "Promos": o_cnt}
            ]
        cdf = pd.DataFrame(recs)
        chart1 = (
            alt.Chart(cdf).mark_bar(cornerRadiusTopLeft=4, cornerRadiusTopRight=4).encode(
                x=alt.X("Episode:N", axis=alt.Axis(labelAngle=0, title=None, labelColor=ui.PAPER)),
                y=alt.Y("Promos:Q", axis=alt.Axis(tickMinStep=1, title=None, labelColor=ui.PAPER)),
                color=alt.Color("Kind:N", scale=alt.Scale(domain=["Launch Batch", "Other Promos"], range=[ui.VIOLET, ui.CYAN]),
                                legend=alt.Legend(orient="top", title=None, labelColor=ui.PAPER)),
                tooltip=["Episode", "Kind", "Promos"]
            ).properties(height=260)
            .configure_view(strokeWidth=0)
            .configure_axis(grid=False, domainColor="rgba(255,255,255,0.1)")
            .configure_legend(labelColor=ui.PAPER)
        )

        # Chart 2: Story Angles
        by_angle = {}
        for p in ranked:
            ang = business.angle_of(p)
            by_angle[ang] = by_angle.get(ang, 0) + 1
        adf = pd.DataFrame([{"Angle": k.capitalize(), "Count": v} for k, v in by_angle.items()])
        chart2 = (
            alt.Chart(adf).mark_bar(cornerRadiusTopLeft=4, cornerRadiusTopRight=4).encode(
                x=alt.X("Angle:N", axis=alt.Axis(labelAngle=-25, title=None, labelColor=ui.PAPER)),
                y=alt.Y("Count:Q", axis=alt.Axis(tickMinStep=1, title=None, labelColor=ui.PAPER)),
                color=alt.value(ui.CYAN),
                tooltip=["Angle", "Count"]
            ).properties(height=260)
            .configure_view(strokeWidth=0)
            .configure_axis(grid=False, domainColor="rgba(255,255,255,0.1)")
        )

        c_left, c_right = st.columns(2, gap="large")
        with c_left:
            st.markdown("#### Promos Per Episode (Coverage)")
            st.altair_chart(chart1, use_container_width=True)
        with c_right:
            st.markdown("#### Story Angle Distribution")
            st.altair_chart(chart2, use_container_width=True)

        # Failure Inspection
        rejected = st.session_state.get("rejected", [])
        if rejected:
            st.markdown("#### Rejected Proposals (Rule Check Failures)")
            st.caption("Proposals that violated 20–60s duration rules, hook placement, or cut boundary constraints.")
            st.dataframe(
                pd.DataFrame([{
                    "Clip": ui.clip_label(p) if p.get("segments") else "Invalid Beat ID",
                    "Hook Excerpt": p.get("hook", ""),
                    "Validation Error": "; ".join(p.get("problems", []))
                } for p in rejected]),
                hide_index=True,
                use_container_width=True
            )


    # ==============================================================================
    # 6. PROJECTS
    # ==============================================================================
    elif st.session_state.view == "Projects":
        st.markdown(
            f'<div style="margin-bottom:24px">'
            f'  <div style="font-size:1.8rem;font-weight:800;letter-spacing:-0.03em;color:#fff">Project Library</div>'
            f'  <div style="font-size:0.95rem;color:{ui.MUTED};margin-top:4px">'
            f'    Manage your audio drama shows, episode archives, and promo discovery datasets.'
            f'  </div>'
            f'</div>',
            unsafe_allow_html=True
        )

        if has_data:
            st.markdown(ui.recent_project_card_html(show_name, summary.get("episodes", 0), len(ranked), summary.get("model", "Rules Baseline")), unsafe_allow_html=True)

            # Episode Breakdown Table
            ep_recs = []
            for ep_num in sorted(st.session_state.durations.keys()):
                dur = st.session_state.durations[ep_num]
                p_count = sum(1 for p in ranked if any(s["episode"] == ep_num for s in p["segments"]))
                ep_recs.append({
                    "Episode": f"Episode {ep_num}",
                    "Runtime": f"{dur // 60:.0f}m {dur % 60:.0f}s",
                    "Promos Extracted": p_count,
                    "Status": "Analyzed & Ranked"
                })
            st.dataframe(pd.DataFrame(ep_recs), hide_index=True, use_container_width=True)

        else:
            st.markdown(
                f'<div style="background:{ui.CARD};border:1px solid {ui.BORDER};border-radius:18px;padding:36px;text-align:center;margin:24px 0">'
                f'  <div style="font-size:2.5rem;margin-bottom:12px">📁</div>'
                f'  <div style="font-size:1.2rem;font-weight:800;color:#fff">No Projects Imported Yet</div>'
                f'  <div style="font-size:0.9rem;color:{ui.MUTED};max-width:44ch;margin:6px auto 20px">'
                f'    Import a screenplay ZIP archive in the Discovery Studio, or load our sample package.'
                f'  </div>'
                f'</div>',
                unsafe_allow_html=True
            )
            p1, p2, _ = st.columns([2, 2, 3])
            p1.button("⚡ Load Sample Show", type="primary", use_container_width=True, on_click=load_sample_show)
            p2.button("✦ Go to Studio", use_container_width=True, on_click=navigate_to, args=("Discover Promos",))


    # ==============================================================================
    # 7. HISTORY & EXPORTS
    # ==============================================================================
    elif st.session_state.view == "History":
        st.markdown(
            f'<div style="margin-bottom:24px">'
            f'  <div style="font-size:1.8rem;font-weight:800;letter-spacing:-0.03em;color:#fff">Run History & Downloads</div>'
            f'  <div style="font-size:0.95rem;color:{ui.MUTED};margin-top:4px">'
            f'    Export production briefs, video editor cut lists, and AI discovery logs.'
            f'  </div>'
            f'</div>',
            unsafe_allow_html=True
        )

        if not has_data:
            st.info("No runs completed yet. Load our sample show or run discovery to export production assets.")
            if st.button("⚡ Load Sample Microdrama", type="primary"):
                load_sample_show()
            st.stop()

        brief_text = st.session_state.get("brief", "")
        approved = [p for p in ranked if decisions.get(p["id"]) == "approved"]

        # CSV Buffer
        buf = io.StringIO()
        w = csv.writer(buf)
        w.writerow(["rank", "launch_slot", "id", "clip", "duration_s", "angle", "ad_angle", "hook", "cliffhanger", "why", "score", "editor_decision"])
        for p in ranked:
            w.writerow([
                p["rank"], p.get("launch_slot", ""), p["id"], ui.clip_label(p), p["duration"],
                business.angle_of(p), p.get("judge", {}).get("ad_angle", ""), p.get("hook", ""),
                p.get("cliffhanger", ""), p.get("why", ""), p["score"], decisions.get(p["id"], "")
            ])

        # Gold CSV
        gold = io.StringIO()
        gw = csv.writer(gold)
        gw.writerow(["episode", "start", "end", "note"])
        for p in approved:
            for seg in p["segments"]:
                gw.writerow([seg["episode"], seg["start_ts"], seg["end_ts"], f"{p['id']}: {p.get('hook', '')[:60]}"])

        # Download Buttons Bar
        d1, d2, d3, d4 = st.columns(4)
        d1.download_button("📥 Promos (CSV)", buf.getvalue(), "promos_ranked.csv", "text/csv", use_container_width=True)
        d2.download_button("📥 Full Results (JSON)", json.dumps({"summary": summary, "promos": ranked}, indent=2), "promos_ranked.json", "application/json", use_container_width=True)
        d3.download_button("📥 Editor Brief (MD)", brief_text, "editor_brief.md", "text/markdown", use_container_width=True, disabled=not brief_text)
        d4.download_button(f"📥 Gold CSV ({len(approved)})", gold.getvalue(), "gold.csv", "text/csv", use_container_width=True, disabled=not approved)

        st.markdown("<div style='height: 20px;'></div>", unsafe_allow_html=True)
        st.markdown("#### Formatted Production Brief")
        st.markdown(brief_text)


    # ==============================================================================
    # 8. SETTINGS
    # ==============================================================================
    elif st.session_state.view == "Settings":
        st.markdown(
            f'<div style="margin-bottom:24px">'
            f'  <div style="font-size:1.8rem;font-weight:800;letter-spacing:-0.03em;color:#fff">Platform & Engine Settings</div>'
            f'  <div style="font-size:0.95rem;color:{ui.MUTED};margin-top:4px">'
            f'    Configure model presets, business scoring weights, and studio preferences.'
            f'  </div>'
            f'</div>',
            unsafe_allow_html=True
        )

        s_col1, s_col2 = st.columns(2, gap="large")

        with s_col1:
            st.markdown("#### AI Model Presets")
            for k, v in PRESETS.items():
                st.markdown(
                    f'<div style="background:{ui.CARD};border:1px solid {ui.BORDER};border-radius:12px;padding:12px 16px;margin-bottom:8px;'
                    f'     display:flex;align-items:center;justify-content:space-between">'
                    f'  <div>'
                    f'    <div style="font-weight:700;color:{ui.PAPER}">{MODEL_LABELS.get(k, k)}</div>'
                    f'    <div style="font-size:0.75rem;color:{ui.MUTED}">{v[1] or "Custom URL"} • {v[2] or "Default Model"}</div>'
                    f'  </div>'
                    f'  <span style="font-size:0.72rem;background:{ui.SURFACE};color:{ui.CYAN};padding:3px 8px;border-radius:6px;font-family:\'JetBrains Mono\',monospace">{v[3] or "NO KEY"}</span>'
                    f'</div>',
                    unsafe_allow_html=True
                )

        with s_col2:
            st.markdown("#### Business Scoring Weights")
            st.markdown(
                f'<div style="background:{ui.CARD};border:1px solid {ui.BORDER};border-radius:14px;padding:18px">'
                f'  <div class="pf-kv"><b>Thumb-Stop (Hook)</b><span>35% weight</span></div>'
                f'  <div class="pf-kv"><b>Need-to-Continue</b><span>35% weight</span></div>'
                f'  <div class="pf-kv"><b>Standalone Clarity</b><span>15% weight</span></div>'
                f'  <div class="pf-kv"><b>Funnel Fit</b><span>15% weight</span></div>'
                f'  <div style="border-top:1px solid {ui.BORDER};margin-top:12px;padding-top:12px;font-size:0.8rem;color:{ui.MUTED}">'
                f'    Target duration: <b>20–60s</b> • Max hook window: <b>3.0s</b> • Cliffhanger cut: <b>On climax</b>'
                f'  </div>'
                f'</div>',
                unsafe_allow_html=True
            )

            st.markdown("<div style='height: 16px;'></div>", unsafe_allow_html=True)
            st.markdown("#### System & Environment")
            st.markdown(
                f'<div style="background:{ui.CARD};border:1px solid {ui.BORDER};border-radius:14px;padding:18px;font-size:0.85rem;color:{ui.MUTED}">'
                f'  <div>Theme: <b>Dark Cinematic AI (Linear/Arc Inspired)</b></div>'
                f'  <div style="margin-top:4px">Primary Accent: <b style="color:{ui.VIOLET}">#8B5CF6</b> • Secondary: <b style="color:{ui.CYAN}">#38BDF8</b></div>'
                f'  <div style="margin-top:4px">Platform: <b>Promo.Finder Pro v2.5</b></div>'
                f'</div>',
                unsafe_allow_html=True
            )
