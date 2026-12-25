"""Promo hook cards, poster thumbnails, clip reader, and score widgets."""
from __future__ import annotations

from promo_finder.ingest.parser import fmt

from .theme import (
    CYAN,
    GRAD,
    HOOK_SECONDS,
    MUTED,
    PAPER,
    VIOLET,
    angle_color,
    esc,
)


def hook_card_html(p, slot=None, decision="", label="Ad"):
    j = p.get("judge", {})
    angle = p.get("judge", {}).get("angle") or "other"
    ac = angle_color(angle)
    parts = p.get("score_parts", {})
    t_stop = float(parts.get("thumb_stop", 0) or 0)
    need_cont = float(parts.get("need_to_continue", 0) or 0)

    stamp = {
        "approved": '<span style="background:rgba(16,185,129,0.18);color:#10B981;border:1px solid rgba(16,185,129,0.4);padding:4px 10px;border-radius:999px;font-size:0.75rem;font-weight:700">✓ Approved</span>',
        "rejected": '<span style="background:rgba(239,68,68,0.18);color:#EF4444;border:1px solid rgba(239,68,68,0.4);padding:4px 10px;border-radius:999px;font-size:0.75rem;font-weight:700">✕ Rejected</span>',
    }.get(decision, '<span style="background:rgba(255,255,255,0.06);color:#9694A8;border:1px solid rgba(255,255,255,0.1);padding:4px 10px;border-radius:999px;font-size:0.75rem;font-weight:600">Pending Review</span>')

    title = j.get("ad_angle") or p.get("hook", "Dramatic Cliffhanger")
    why_text = p.get("why", "") or "High emotional stakes with rapid hook delivery and tension cutoff."

    slot_label = f"{label} {slot}" if slot else f"Rank #{p.get('rank', '-')}"

    return (
        f'<div class="pf-hook-card" style="border-top:3px solid {ac}">'
        f'  <div>'
        f'    <div class="pf-hook-card-top">'
        f'      <div style="display:flex;align-items:center;gap:8px">'
        f'        <span class="pf-angle" style="--ac:{ac}">{esc(angle.capitalize())}</span>'
        f'        <span style="font-size:0.75rem;color:{MUTED};font-weight:600">{slot_label}</span>'
        f'      </div>'
        f'      {stamp}'
        f'    </div>'
        f'    <div style="font-size:0.8rem;color:{CYAN};font-weight:600;margin-bottom:6px;font-family:\'JetBrains Mono\',monospace">'
        f'      {esc(clip_label(p, False))} • {p.get("duration", 0):.0f}s'
        f'    </div>'
        f'    <div class="pf-hook-h3">"{esc(title)}"</div>'
        f'    <div class="pf-hook-cliff">'
        f'      <b>Hook:</b> {esc(p.get("hook", ""))}<br>'
        f'      <b>Cliffhanger:</b> {esc(p.get("cliffhanger", ""))}'
        f'    </div>'
        f'    <div class="pf-hook-why">'
        f'      <b>AI Rationale:</b> {esc(why_text)}'
        f'    </div>'
        f'    <div class="pf-hook-gauges">'
        f'      <div class="pf-gauge-box">'
        f'        <div class="pf-gauge-num">{t_stop:.0f}</div>'
        f'        <div class="pf-gauge-lbl">Hook Score</div>'
        f'      </div>'
        f'      <div class="pf-gauge-box">'
        f'        <div class="pf-gauge-num">{need_cont:.0f}</div>'
        f'        <div class="pf-gauge-lbl">Suspense</div>'
        f'      </div>'
        f'      <div class="pf-gauge-box">'
        f'        <div class="pf-gauge-num">{p.get("score", 0):.1f}</div>'
        f'        <div class="pf-gauge-lbl">Overall</div>'
        f'      </div>'
        f'    </div>'
        f'  </div>'
        f'</div>'
    )


# ── Poster Card (9:16) ────────────────────────────────────────────────────────
def poster_html(p, slot, angle, decision="", label="Ad"):
    j = p.get("judge", {})
    stamp = {
        "approved": '<div class="pf-stamp ok">✓ Approved</div>',
        "rejected": '<div class="pf-stamp no">✕ Rejected</div>',
    }.get(decision, "")
    pitch = j.get("ad_angle") or angle.capitalize()
    glow_cls = " glow" if p.get("score", 0) >= 8.0 else ""
    return (
        f'<div class="pf-poster{glow_cls}" style="--ac:{angle_color(angle)}">'
        f'  <div class="pf-poster-top">'
        f'    <span class="pf-pill">{label} {slot}</span>'
        f'    <span class="pf-pill">{p["duration"]:.0f}s</span>'
        f'  </div>'
        f'  <div class="pf-poster-hook">"{esc(p.get("hook", ""))}"</div>'
        f'  <div class="pf-poster-row">'
        f'    <div class="pf-poster-foot">{esc(pitch)}<br><span style="font-family:\'JetBrains Mono\',monospace;opacity:0.8">{esc(clip_label(p, True))}</span></div>'
        f'    <div class="pf-poster-score">{p["score"]:.1f}</div>'
        f'  </div>'
        f'  {stamp}'
        f'</div>'
    )


# ── Clip rows for Preview ─────────────────────────────────────────────────────
def clip_rows(promo, eps):
    rows, clip_t = [], 0.0
    cliff_id = promo.get("cliffhanger_beat")
    last = len(promo["segments"]) - 1
    for i, seg in enumerate(promo["segments"]):
        ep = eps[seg["episode"]]
        beats = [b for b in ep.beats if b.kind != "CAMERA"
                 and b.start >= seg["start"] - 0.05 and b.end <= seg["end"] + 0.05]
        cliff_start = None
        if i == last:
            cb = next((b for b in beats if b.id == cliff_id), None)
            cliff_start = cb.start if cb else (beats[-1].start if beats else None)
        for k, b in enumerate(beats):
            rel = clip_t + (b.start - seg["start"])
            zone = "hook" if rel < HOOK_SECONDS else ""
            if cliff_start is not None and b.start >= cliff_start - 0.05:
                zone = "cliff"
            rows.append({
                "cut_before": bool(i) and k == 0,
                "rel": round(rel, 2),
                "ep": seg["episode"],
                "ts": fmt(b.start),
                "kind": b.kind,
                "speaker": b.speaker,
                "emotion": b.emotion,
                "text": b.text,
                "zone": zone
            })
        clip_t += seg["end"] - seg["start"]
    return rows


def clip_label(p, short=False):
    if short:
        s = p["segments"][0]
        more = f" +{len(p['segments']) - 1}" if len(p["segments"]) > 1 else ""
        return f"Ep {s['episode']} {s['start_ts'][:5]}{more}"
    return " + ".join(f"Ep {s['episode']} {s['start_ts']}–{s['end_ts']}" for s in p["segments"])


# ── Episode Timeline Strip ────────────────────────────────────────────────────
def strip_html(promo, durations):
    out = []
    for seg in promo["segments"]:
        dur = max(durations.get(seg["episode"], seg["end"]), seg["end"], 1)
        left  = seg["start"] / dur * 100
        width = max(2.0, (seg["end"] - seg["start"]) / dur * 100)
        out.append(
            f'<div style="display:flex;align-items:center;gap:12px;margin:8px 0;font-size:0.82rem">'
            f'  <span style="color:{MUTED};min-width:78px;font-family:\'JetBrains Mono\',monospace">Ep {seg["episode"]}</span>'
            f'  <div style="position:relative;flex:1;height:10px;border-radius:5px;background:rgba(255,255,255,0.08);border:1px solid rgba(255,255,255,0.05)">'
            f'    <div style="position:absolute;top:0;height:10px;border-radius:5px;background:{GRAD};box-shadow:0 0 10px rgba(139,92,246,0.4);left:{left:.1f}%;width:{width:.1f}%"></div>'
            f'  </div>'
            f'  <span style="color:{CYAN};font-family:\'JetBrains Mono\',monospace">{seg["start_ts"]}–{seg["end_ts"]}</span>'
            f'</div>'
        )
    return "".join(out)


# ── Score Breakdown ───────────────────────────────────────────────────────────
def score_html(p):
    parts = p.get("score_parts", {})
    j = p.get("judge", {})
    names = [
        ("thumb_stop",       "Stops the scroll"),
        ("need_to_continue", "Need to continue"),
        ("standalone",       "Clear to strangers"),
        ("funnel_fit",       "Funnel fit"),
    ]
    rows = "".join(
        f'<span style="color:{MUTED}">{label}</span>'
        f'<div class="pf-bar"><div style="width:{min(100, float(parts.get(k, 0) or 0) * 10):.0f}%">'
        f'</div></div>'
        f'<span class="pf-num">{float(parts.get(k, 0) or 0):.0f}</span>'
        for k, label in names
    )
    notes = []
    if str(j.get("spoiler_risk", "")).lower() in ("medium", "high"):
        notes.append(f"{j['spoiler_risk']} spoiler risk")
    if j.get("resolved_inside"):
        notes.append("tension resolves inside clip")
    note = ("Penalty applied: " + " & ".join(notes)) if notes else "Composite business score out of 10"
    return (
        f'<div class="pf-bars">{rows}</div>'
        f'<div class="pf-score">'
        f'  <span class="pf-score-n">{p["score"]:.1f}</span>'
        f'  <span class="pf-score-note">{esc(note)}</span>'
        f'</div>'
    )


# ── Count Bars (Analytics & Coverage) ─────────────────────────────────────────
def count_bars_html(items):
    top = max((c for _, c in items), default=1) or 1
    rows = "".join(
        f'<span style="color:{PAPER};font-size:0.85rem">{esc(label[0].upper() + label[1:])}</span>'
        f'<div class="pf-bar"><div style="width:{c / top * 100:.0f}%;background:{VIOLET}"></div></div>'
        f'<span class="pf-num">{c}</span>'
        for label, c in items
    )
    return (
        f'<div class="pf-bars" style="grid-template-columns: minmax(160px, 1.4fr) 1fr 28px">'
        f'{rows}</div>'
    )


def flags_html(flags):
    return "".join(
        f'<div class="pf-flag">⚠️ {esc(f[0].upper() + f[1:])}</div>' for f in flags
    )


# ── Synchronized Script Reader ────────────────────────────────────────────────
def reader_html(rows):
    out = [
        f'<div class="pf-legend">'
        f'  <span><span class="pf-key" style="background:{VIOLET}"></span>First 3s Hook</span>'
        f'  <span><span class="pf-key" style="background:{CYAN}"></span>Cliffhanger</span>'
        f'  <span><span class="pf-key" style="background:{MUTED}"></span>Shot Cut</span>'
        f'</div>'
        f'<div class="pf-reader">'
    ]
    for r in rows:
        if r["cut_before"]:
            out.append(f'<div class="pf-cut">— Cut to Episode {r["ep"]}, {r["ts"]} —</div>')
        t = f'{int(r["rel"] // 60)}:{r["rel"] % 60:04.1f}'
        if r["kind"] == "DIALOGUE":
            emo = f' <span class="pf-emotion">({esc(r["emotion"])})</span>' if r["emotion"] else ""
            body = f'<span class="pf-speaker">{esc(r["speaker"].title())}</span>{emo}: {esc(r["text"])}'
        else:
            body = f'<span class="pf-visual">{esc(r["text"])}</span>'
        out.append(
            f'<div class="pf-line {r["zone"]}">'
            f'  <span class="pf-time">{t}</span>'
            f'  <span>{body}</span>'
            f'</div>'
        )
    out.append("</div>")
    return "".join(out)
