"""Shell, navigation, hero, KPI, and status banner HTML builders."""
from __future__ import annotations

from .icons import icon_svg
from .theme import (
    BORDER,
    CARD,
    CYAN,
    GRAD,
    MUTED,
    PAPER,
    SURFACE,
    VIOLET,
    esc,
)


def top_nav_html(active_view="Overview", show_name=None, promos_count=0):
    show_tag = ""
    if show_name:
        count_tag = f" • {promos_count} promos ready" if promos_count else ""
        show_tag = (
            f'<div style="background:{SURFACE};border:1px solid rgba(139,92,246,0.3);'
            f'padding:4px 12px;border-radius:999px;font-size:0.75rem;color:{CYAN};font-weight:600">'
            f'🎬 {esc(show_name)}{count_tag}</div>'
        )
    return (
        f'<div class="pf-topbar">'
        f'  <div class="pf-breadcrumbs">'
        f'    <span>Promo.Finder</span>'
        f'    <span>/</span>'
        f'    <span>Workspace</span>'
        f'    <span>/</span>'
        f'    <span class="active">{esc(active_view)}</span>'
        f'  </div>'
        f'  <div class="pf-topbar-actions">'
        f'    {show_tag}'
        f'    <div class="pf-search-mock">'
        f'      {icon_svg("search", 14, MUTED)}'
        f'      <span>Search promos, hooks, scenes...</span>'
        f'      <span class="pf-search-badge">⌘K</span>'
        f'    </div>'
        f'    <div class="pf-icon-btn" title="Notifications">'
        f'      {icon_svg("bell", 16, MUTED)}'
        f'      <div class="pf-notif-dot"></div>'
        f'    </div>'
        f'    <div class="pf-icon-btn" title="Help & Docs">'
        f'      {icon_svg("help", 16, MUTED)}'
        f'    </div>'
        f'  </div>'
        f'</div>'
    )


# ── Sidebar Brand ─────────────────────────────────────────────────────────────
def sidebar_brand_html():
    return (
        f'<div class="pf-sidebar-header">'
        f'  <div class="pf-brand-logo">'
        f'    {icon_svg("sparkles", 18, "#FFFFFF")}'
        f'  </div>'
        f'  <div class="pf-brand-info">'
        f'    <div class="pf-brand-title">Promo<span>.Finder</span></div>'
        f'    <div class="pf-brand-badge">Creative AI Studio</div>'
        f'  </div>'
        f'</div>'
    )


# ── Sidebar User Profile ──────────────────────────────────────────────────────
def sidebar_profile_html(user_name="Anshumaan Sharma", role="Lead Creative Editor"):
    initials = "".join([part[0].upper() for part in user_name.split()[:2]]) if " " in user_name else user_name[:2].upper()
    return (
        f'<div class="pf-sidebar-profile">'
        f'  <div class="pf-user-avatar">{esc(initials)}</div>'
        f'  <div class="pf-user-meta">'
        f'    <div class="pf-user-name">{esc(user_name)}</div>'
        f'    <div class="pf-user-role">{esc(role)}</div>'
        f'  </div>'
        f'</div>'
    )


# ── Command Center Hero ───────────────────────────────────────────────────────
def command_center_hero_html(title="Turn your stories into scroll-stopping promos.",
                             subtitle="Discover powerful hooks, emotional moments, and cliffhangers from your Kuku FM episode scripts using AI."):
    chips = ["AI-Powered Discovery", "Precision Timestamps", "20–60 Second Promos", "Vertical 9:16 Ready"]
    chip_html = "".join(f'<span class="pf-hero-chip">{esc(c)}</span>' for c in chips)
    return (
        f'<div class="pf-command-hero">'
        f'  <div class="pf-hero-badge-row">{chip_html}</div>'
        f'  <h1 class="pf-hero-h1">{esc(title)}</h1>'
        f'  <p class="pf-hero-p">{esc(subtitle)}</p>'
        f'</div>'
    )


# ── 4 Compact Analytics Cards ─────────────────────────────────────────────────
def analytics_kpi_cards_html(episodes=0, promos=0, avg_score=0.0, projects=0, is_ready=False):
    ep_val = f"{episodes} Eps" if is_ready else "0"
    ep_sub = "Analyzed in active show" if is_ready else "Ready for upload"
    promo_val = f"{promos}" if is_ready else "0"
    promo_sub = "Launch candidates ranked" if is_ready else "Awaiting discovery"
    score_val = f"{avg_score:.1f}" if is_ready and avg_score > 0 else "—"
    score_sub = "Average hook strength" if is_ready else "Awaiting scoring"
    proj_val = f"{projects}" if projects > 0 else ("1 Active" if is_ready else "0")
    proj_sub = "Active show package" if is_ready else "No shows imported"

    cards = [
        ("Total Episodes Analyzed", ep_val, ep_sub, "film"),
        ("Promos Discovered", promo_val, promo_sub, "hook"),
        ("Average Hook Score", score_val, score_sub, "flame"),
        ("Projects Completed", proj_val, proj_sub, "check_circle"),
    ]
    html_cards = []
    for lbl, val, sub, icon_name in cards:
        html_cards.append(
            f'<div class="pf-kpi-card">'
            f'  <div class="pf-kpi-top">'
            f'    <div class="pf-kpi-label">{lbl}</div>'
            f'    <div class="pf-kpi-icon-wrap">{icon_svg(icon_name, 16, CYAN)}</div>'
            f'  </div>'
            f'  <div class="pf-kpi-val">{val}</div>'
            f'  <div class="pf-kpi-sub">{sub}</div>'
            f'</div>'
        )
    return f'<div class="pf-kpi-grid">{"".join(html_cards)}</div>'


# ── Recent Project Card ───────────────────────────────────────────────────────
def recent_project_card_html(show_name, episodes, promos_count, model_name, status="Ready for Review"):
    return (
        f'<div style="background:{CARD};border:1px solid {BORDER};border-radius:16px;padding:20px;margin-bottom:20px;'
        f'display:flex;align-items:center;justify-content:space-between;gap:16px;flex-wrap:wrap">'
        f'  <div style="display:flex;align-items:center;gap:16px">'
        f'    <div style="width:44px;height:44px;border-radius:12px;background:{GRAD};display:flex;align-items:center;'
        f'         justify-content:center;color:#fff;box-shadow:0 4px 16px rgba(139,92,246,0.3)">'
        f'      {icon_svg("film", 22, "#fff")}'
        f'    </div>'
        f'    <div>'
        f'      <div style="font-weight:800;font-size:1.15rem;color:{PAPER}">{esc(show_name)}</div>'
        f'      <div style="font-size:0.82rem;color:{MUTED};margin-top:2px">'
        f'        {episodes} episodes • {promos_count} promos found • Model: {esc(model_name)}'
        f'      </div>'
        f'    </div>'
        f'  </div>'
        f'  <div style="display:flex;align-items:center;gap:10px">'
        f'    <span style="background:rgba(16,185,129,0.14);border:1px solid rgba(16,185,129,0.3);'
        f'          color:#10B981;font-size:0.75rem;font-weight:700;padding:5px 12px;border-radius:999px">'
        f'      ● {esc(status)}'
        f'    </span>'
        f'  </div>'
        f'</div>'
    )


# ── AI Discovery Overview Insights ────────────────────────────────────────────
def ai_discovery_insights_html(summary, ranked):
    batch_count = sum(1 for p in ranked if p.get("launch_slot"))
    high_hooks = sum(1 for p in ranked if p.get("score_parts", {}).get("thumb_stop", 0) >= 8)
    avg_dur = sum(p.get("duration", 0) for p in ranked) / max(1, len(ranked))
    eff = summary.get("effort_and_cost", {})
    saved_min = eff.get("manual_editor_min", 0) - eff.get("tool_review_min", 0)

    return (
        f'<div style="background:{CARD};border:1px solid {BORDER};border-radius:16px;padding:22px;margin-bottom:20px">'
        f'  <div style="font-size:0.8rem;font-weight:700;color:{MUTED};text-transform:uppercase;letter-spacing:0.05em;'
        f'              margin-bottom:12px;display:flex;align-items:center;gap:8px">'
        f'    {icon_svg("discover", 16, VIOLET)} AI Discovery Intelligence'
        f'  </div>'
        f'  <div style="font-size:0.95rem;color:{PAPER};line-height:1.6">'
        f'    Analyzed <b>{summary.get("episodes", 0)} episodes</b> and surfaced <b>{len(ranked)} high-converting promo clips</b>. '
        f'    <b>{batch_count} launch-ready ads</b> were automatically curated for maximum audience retention. '
        f'    <b>{high_hooks} clips</b> achieve an elite scroll-stopping hook score (8+/10). '
        f'    Average clip length is <b>{avg_dur:.0f} seconds</b> (optimal for 9:16 vertical feeds).'
        f'  </div>'
        f'  <div style="margin-top:14px;padding-top:12px;border-top:1px solid {BORDER};font-size:0.82rem;color:{MUTED};'
        f'              display:flex;align-items:center;gap:16px;flex-wrap:wrap">'
        f'    <span>⚡ Estimated editor time saved: <b style="color:{CYAN}">{max(0, saved_min)} minutes</b></span>'
        f'    <span>•</span>'
        f'    <span>Model: <b>{esc(summary.get("model", "standard"))}</b></span>'
        f'    <span>•</span>'
        f'    <span>Failed rule checks: <b>{summary.get("failed_checks", 0)}</b></span>'
        f'  </div>'
        f'</div>'
    )


def processing_steps_html(steps_done: int, current_step: str):
    all_steps = [
        ("📂", "Reading episode scripts"),
        ("🧠", "Analyzing story structure"),
        ("⚡", "Discovering powerful hooks"),
        ("🎭", "Detecting suspense and emotional moments"),
        ("🎬", "Generating promo recommendations"),
    ]
    items = []
    for i, (icon, label) in enumerate(all_steps):
        if i < steps_done:
            cls = "done"
            tail = '<span style="color:#10B981;font-size:1.1rem;font-weight:700">✓</span>'
        elif i == steps_done or label.lower().startswith(current_step.lower()[:8]):
            cls = "active"
            tail = '<div class="pf-pstep-spinner"></div>'
        else:
            cls = ""
            tail = '<span style="color:#64748B;font-size:0.8rem">Waiting</span>'
        items.append(
            f'<div class="pf-pstep {cls}">'
            f'  <span class="pf-pstep-icon">{icon}</span>'
            f'  <span class="pf-pstep-label">{label}</span>'
            f'  {tail}'
            f'</div>'
        )
    return f'<div class="pf-process">{"".join(items)}</div>'


# ── Empty State Fallback ──────────────────────────────────────────────────────
def empty_state():
    steps = [
        ("📁", "Upload Script Package",
         "Drop a .zip of episode screenplays (.txt) into the Discovery Studio."),
        ("🧠", "AI Hook Discovery",
         "Select Gemini, Claude, or the keyword baseline to detect scroll-stopping hooks."),
        ("📱", "Review in 9:16 Lab",
         "Simulate mobile video playback, approve launch ads, and export cut lists."),
    ]
    cells = "".join(
        f'<div style="background:{CARD};border:1px solid {BORDER};border-radius:18px;padding:26px 22px;'
        f'     box-shadow:0 4px 24px rgba(0,0,0,0.35);position:relative">'
        f'  <span style="font-size:2rem;line-height:1;margin-bottom:12px;display:block">{icon}</span>'
        f'  <div style="font-weight:700;font-size:1.05rem;margin:4px 0 6px;color:{PAPER}">{t}</div>'
        f'  <div style="color:{MUTED};font-size:0.88rem;line-height:1.55">{d}</div>'
        f'</div>'
        for icon, t, d in steps
    )
    return f'<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:18px;margin:16px 0 28px">{"".join(cells)}</div>'


# ── Discovery Banners ─────────────────────────────────────────────────────────
def discovery_complete_banner_html(show_name, promo_count, launch_count):
    return (
        f'<div style="background:linear-gradient(135deg, rgba(139,92,246,0.18) 0%, rgba(56,189,248,0.12) 100%);'
        f'border:1px solid rgba(139,92,246,0.38);border-radius:16px;padding:20px 24px;margin-bottom:24px;'
        f'display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:16px;'
        f'box-shadow:0 8px 32px rgba(139,92,246,0.18);animation:fadeUp 0.4s ease">'
        f'  <div style="display:flex;align-items:center;gap:16px">'
        f'    <div style="width:44px;height:44px;border-radius:12px;background:{GRAD};display:flex;align-items:center;'
        f'         justify-content:center;color:#fff;box-shadow:0 4px 16px rgba(139,92,246,0.4)">'
        f'      {icon_svg("sparkles", 22, "#fff")}'
        f'    </div>'
        f'    <div>'
        f'      <div style="font-weight:800;font-size:1.15rem;color:#FFFFFF">✨ Discovery Complete: {esc(show_name)}</div>'
        f'      <div style="font-size:0.85rem;color:{MUTED};margin-top:2px">'
        f'        Successfully discovered <b>{promo_count} promos</b> with <b>{launch_count} curated for launch week</b>. All moments are ready for review below.'
        f'      </div>'
        f'    </div>'
        f'  </div>'
        f'</div>'
    )


def active_show_banner_html(show_name, promo_count):
    return (
        f'<div style="background:{CARD};border:1px solid rgba(139,92,246,0.35);border-radius:16px;padding:18px 22px;margin-bottom:20px;'
        f'display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:16px">'
        f'  <div style="display:flex;align-items:center;gap:14px">'
        f'    <div style="width:40px;height:40px;border-radius:10px;background:rgba(139,92,246,0.15);display:flex;align-items:center;'
        f'         justify-content:center;color:{CYAN}">'
        f'      {icon_svg("film", 20, CYAN)}'
        f'    </div>'
        f'    <div>'
        f'      <div style="font-weight:700;font-size:1.0rem;color:#FFFFFF">Active Project: {esc(show_name)}</div>'
        f'      <div style="font-size:0.82rem;color:{MUTED}">{promo_count} promos ready for review in Hook Intelligence or 9:16 Preview Lab</div>'
        f'    </div>'
        f'  </div>'
        f'</div>'
    )
