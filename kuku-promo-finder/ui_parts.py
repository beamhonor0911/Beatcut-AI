"""
Display layer for the Streamlit app. No pipeline logic here.

Look: a streaming app's home screen (dark page, featured banner, rows of vertical posters, pill buttons).
BRAND_ACCENT is the one brand colour: set it to the exact accent of the target app's site (use the browser's
Inspect tool or a colour picker) and also set primaryColor in .streamlit/config.toml to the same value.
"""
import html
import json
from promo_finder.parser import fmt

HOOK_SECONDS = 3.0

BRAND_ACCENT = "#FF6B35"      # placeholder warm orange: replace with the brand's exact accent colour

VELVET, BOX, PAPER = "#0F0F14", "#1A1A22", "#F5F5F7"   # page, surfaces, text
AMBER, VIOLET, TALLY = BRAND_ACCENT, "#8B5CF6", BRAND_ACCENT   # hook + actions, cliffhanger, clip position

ANGLE_COLORS = {
    "betrayal & humiliation": "#C2416B",
    "revenge & comeback": "#D9822B",
    "danger & violence": "#D4473A",
    "secret & reveal": "#2F8F86",
    "romance & desire": "#B05CC2",
    "family cruelty": "#6567D1",
    "mystery & threat": "#4A7DB8",
    "other": "#7A7385",
}

FONTS = "https://fonts.googleapis.com/css2?family=Poppins:wght@400;500;600;700&display=swap"


def angle_color(angle):
    return ANGLE_COLORS.get(angle, ANGLE_COLORS["other"])


def esc(s):
    return html.escape(str(s or ""))


# ----------------------------------------------------------------------------- page theme
def theme_css():
    return f"""
<style>
@import url('{FONTS}');
.stApp, .stApp p, .stApp li, .stApp label, .stApp input, .stApp textarea, .stApp button,
.stApp [data-testid="stMarkdownContainer"], .stApp [data-testid="stCaptionContainer"] {{
  font-family: 'Poppins', system-ui, sans-serif;
}}
.stApp h1, .stApp h2, .stApp h3, .stApp h4 {{
  font-family: 'Poppins', system-ui, sans-serif; letter-spacing: -0.01em;
}}
.stApp [data-testid="stSidebar"] {{ background: {BOX}; border-right: 1px solid rgba(243,237,228,0.06); }}
.stApp [data-testid="stBaseButton-primary"] {{ color: #fff; font-weight: 600; border-radius: 999px; }}
.stApp [data-testid="stBaseButton-primary"] p {{ color: #fff; }}
.stApp [data-testid="stBaseButton-secondary"], .stApp [data-testid="stDownloadButton"] button {{ border-radius: 999px; }}
.block-container {{ padding-top: 3.8rem; max-width: 1240px; }}

/* masthead */
.pf-mast {{ display: flex; align-items: flex-end; justify-content: space-between; gap: 12px 32px;
  padding-bottom: 16px; margin-bottom: 18px; border-bottom: 1px solid rgba(243,237,228,0.1); flex-wrap: wrap; }}
.pf-mast > div:first-child {{ flex: 0 1 auto; }}
.pf-word {{ font-family: 'Poppins', system-ui, sans-serif; font-weight: 700; font-size: 2.6rem;
  line-height: 1; letter-spacing: -0.03em; }}
.pf-word span {{ color: {AMBER}; }}
.pf-tag {{ opacity: 0.7; font-size: 0.95rem; margin-top: 8px; max-width: 34ch; line-height: 1.4; }}
.pf-show {{ text-align: right; flex: 1 1 320px; min-width: 0; }}
.pf-show-name {{ font-family: 'Poppins', system-ui, sans-serif; font-size: 1.15rem; font-weight: 500;
  white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }}
.pf-stats {{ display: flex; gap: 18px; justify-content: flex-end; flex-wrap: wrap; margin-top: 6px;
  font-size: 0.86rem; opacity: 0.8; font-variant-numeric: tabular-nums; }}
.pf-stats b {{ font-weight: 600; opacity: 1; }}

/* app bar + featured banner */
.pf-appbar {{ display: flex; align-items: center; justify-content: space-between; margin-bottom: 16px; }}
.pf-appname {{ font-family: 'Poppins', system-ui, sans-serif; font-weight: 700; font-size: 1.25rem; }}
.pf-appname span {{ color: {AMBER}; }}
.pf-appmeta {{ font-size: 0.82rem; opacity: 0.6; }}
.pf-hero {{ position: relative; border-radius: 20px; padding: 34px 36px 30px; overflow: hidden; margin-bottom: 10px;
  background: radial-gradient(90% 140% at 100% 0%, color-mix(in srgb, {AMBER} 55%, transparent) 0%, transparent 55%),
              radial-gradient(70% 120% at 0% 100%, color-mix(in srgb, {VIOLET} 35%, transparent) 0%, transparent 60%),
              linear-gradient(135deg, #1E1E28 0%, {BOX} 100%); }}
.pf-hero-chips {{ display: flex; gap: 8px; flex-wrap: wrap; margin-bottom: 14px; }}
.pf-chip {{ font-size: 0.78rem; font-weight: 500; padding: 4px 11px; border-radius: 999px; background: rgba(255,255,255,0.1); }}
.pf-hero-title {{ font-family: 'Poppins', system-ui, sans-serif; font-weight: 700; font-size: 2.3rem; line-height: 1.12;
  letter-spacing: -0.02em; max-width: 22ch; }}
.pf-hero-sub {{ margin-top: 10px; font-size: 1rem; opacity: 0.82; max-width: 52ch; line-height: 1.5; }}
.pf-row-title {{ display: flex; align-items: baseline; gap: 10px; margin: 26px 0 10px; }}
.pf-row-name {{ font-family: 'Poppins', system-ui, sans-serif; font-size: 1.3rem; font-weight: 600; line-height: 1.2; }}
.pf-row-title span {{ font-size: 0.85rem; opacity: 0.55; }}

/* empty state */
.pf-empty {{ display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 18px; margin: 10px 0 24px; }}
.pf-step {{ background: {BOX}; border-radius: 12px; padding: 18px 18px 16px; }}
.pf-step-n {{ font-family: 'Poppins', system-ui, sans-serif; font-size: 1.6rem; color: {AMBER}; }}
.pf-step-t {{ font-weight: 600; margin: 4px 0 4px; }}
.pf-step-d {{ opacity: 0.72; font-size: 0.9rem; line-height: 1.45; }}
@media (max-width: 800px) {{ .pf-empty {{ grid-template-columns: 1fr; }} }}

/* launch posters (9:16) */
.pf-poster {{ position: relative; aspect-ratio: 9 / 16; border-radius: 14px; overflow: hidden; padding: 14px;
  display: flex; flex-direction: column; justify-content: space-between;
  background: linear-gradient(165deg, var(--ac) 0%, color-mix(in srgb, var(--ac) 35%, {VELVET}) 48%, {VELVET} 100%);
  box-shadow: inset 0 0 0 1px rgba(255,255,255,0.06); transition: transform .15s ease; }}
.pf-poster:hover {{ transform: translateY(-3px); }}
.pf-poster-top {{ display: flex; justify-content: space-between; font-size: 0.78rem; font-weight: 600; }}
.pf-pill {{ background: rgba(0,0,0,0.32); padding: 3px 9px; border-radius: 999px; }}
.pf-poster-hook {{ font-family: 'Poppins', system-ui, sans-serif; font-weight: 600; font-size: 1.02rem;
  line-height: 1.25; display: -webkit-box; -webkit-line-clamp: 6; -webkit-box-orient: vertical; overflow: hidden; }}
.pf-poster-foot {{ font-size: 0.76rem; line-height: 1.4; opacity: 0.88; }}
.pf-poster-score {{ font-family: 'Poppins', system-ui, sans-serif; font-size: 1.5rem; font-weight: 700; line-height: 1; }}
.pf-poster-row {{ display: flex; align-items: flex-end; justify-content: space-between; gap: 8px; }}
.pf-stamp {{ position: absolute; top: 46%; left: -6%; right: -6%; transform: rotate(-8deg); text-align: center;
  letter-spacing: 0.02em;
  font-family: 'Poppins', system-ui, sans-serif; font-weight: 700; font-size: 1.05rem; padding: 6px 0;
  background: rgba(15,15,20,0.85); border-top: 2px solid; border-bottom: 2px solid; }}
.pf-stamp.ok {{ color: #3DDC97; border-color: #3DDC97; }}
.pf-stamp.no {{ color: #FF4D5E; border-color: #FF4D5E; }}

/* episode strip, score bars, flags */
.pf-strip-row {{ display: flex; align-items: center; gap: 10px; margin: 5px 0; font-size: 0.8rem; }}
.pf-strip-label {{ opacity: 0.7; min-width: 74px; font-variant-numeric: tabular-nums; }}
.pf-strip-bar {{ position: relative; flex: 1; height: 10px; border-radius: 5px; background: rgba(243,237,228,0.1); }}
.pf-strip-clip {{ position: absolute; top: 0; height: 10px; border-radius: 5px; background: {TALLY}; }}
.pf-bars {{ display: grid; grid-template-columns: 136px 1fr 26px; gap: 8px 10px; align-items: center; font-size: 0.86rem; }}
.pf-bar {{ height: 8px; border-radius: 4px; background: rgba(243,237,228,0.1); overflow: hidden; }}
.pf-bar > div {{ height: 8px; border-radius: 4px; background: {PAPER}; }}
.pf-num {{ text-align: right; font-variant-numeric: tabular-nums; }}
.pf-score {{ display: flex; align-items: baseline; gap: 10px; margin: 12px 0 2px; }}
.pf-score-n {{ font-family: 'Poppins', system-ui, sans-serif; font-size: 2.2rem; font-weight: 700; line-height: 1; }}
.pf-score-note {{ font-size: 0.85rem; opacity: 0.72; }}
.pf-flag {{ border-left: 3px solid {AMBER}; background: color-mix(in srgb, {AMBER} 10%, transparent); padding: 8px 12px;
  border-radius: 0 8px 8px 0; font-size: 0.86rem; margin: 6px 0; }}
.pf-kv {{ margin: 6px 0; line-height: 1.5; }}
.pf-kv {{ display: grid; grid-template-columns: 112px 1fr; gap: 12px; }}
.pf-kv b {{ opacity: 0.65; font-weight: 500; }}
.pf-angle {{ display: inline-block; padding: 3px 10px; border-radius: 999px; font-size: 0.8rem; font-weight: 600;
  background: color-mix(in srgb, var(--ac) 30%, transparent); box-shadow: inset 0 0 0 1px var(--ac); }}
.pf-title {{ font-family: 'Poppins', system-ui, sans-serif; font-size: 1.55rem; font-weight: 600; line-height: 1.2;
  margin: 8px 0 4px; }}

/* script reader */
.pf-legend {{ display: flex; gap: 18px; font-size: 0.8rem; margin: 2px 0 8px; opacity: 0.85; }}
.pf-key {{ display: inline-block; width: 10px; height: 10px; border-radius: 2px; margin-right: 6px; }}
.pf-reader {{ font-size: 0.92rem; line-height: 1.5; max-height: 420px; overflow-y: auto; border-radius: 10px;
  background: rgba(0,0,0,0.18); padding: 6px 0; }}
.pf-line {{ display: grid; grid-template-columns: 52px 1fr; gap: 10px; padding: 4px 14px; border-left: 3px solid transparent; }}
.pf-line.hook {{ background: color-mix(in srgb, {AMBER} 14%, transparent); border-left-color: {AMBER}; }}
.pf-line.cliff {{ background: color-mix(in srgb, {VIOLET} 16%, transparent); border-left-color: {VIOLET}; }}
.pf-time {{ font-size: 0.78rem; opacity: 0.55; padding-top: 2px; font-variant-numeric: tabular-nums; }}
.pf-speaker {{ font-weight: 600; }}
.pf-emotion {{ opacity: 0.55; font-size: 0.82rem; }}
.pf-visual {{ font-style: italic; opacity: 0.78; }}
.pf-cut {{ text-align: center; font-size: 0.76rem; opacity: 0.7; padding: 4px 0; margin: 4px 14px;
  border-top: 1px dashed rgba(245,245,247,0.4); }}
@media (prefers-reduced-motion: reduce) {{ * {{ transition: none !important; animation: none !important; }} }}
</style>"""


def app_bar(right=""):
    return f'<div class="pf-appbar"><div class="pf-appname">Promo<span>.</span>Finder</div><div class="pf-appmeta">{esc(right)}</div></div>'


def hero_html(title, chips, sub):
    chip_html = "".join(f'<span class="pf-chip">{esc(c)}</span>' for c in chips)
    return (f'<div class="pf-hero"><div class="pf-hero-chips">{chip_html}</div>'
            f'<div class="pf-hero-title">{esc(title)}</div><div class="pf-hero-sub">{esc(sub)}</div></div>')


def row_title(title, note=""):
    return f'<div class="pf-row-title"><div class="pf-row-name">{esc(title)}</div><span>{esc(note)}</span></div>'


def masthead(show=None, stats=None):
    right = ""
    if show:
        bits = "".join(f"<span><b>{esc(v)}</b> {esc(k)}</span>" for k, v in (stats or []))
        right = f'<div class="pf-show"><div class="pf-show-name">{esc(show)}</div><div class="pf-stats">{bits}</div></div>'
    return (f'<div class="pf-mast"><div><div class="pf-word">Promo<span>.</span>Finder</div>'
            f'<div class="pf-tag">Clips that sell a microdrama: a hook in the first 3 seconds, '
            f'a cliffhanger at the cut.</div></div>{right}</div>')


def empty_state():
    steps = [("1", "Upload the scripts", "A .zip of the show's episode screenplays, in the sidebar."),
             ("2", "Pick a model and run", "Start with episodes 1-5. The keyword baseline needs no key."),
             ("3", "Review the launch batch", "Play each ad on the phone, check the hook and cliffhanger, "
                                              "approve or reject, then download.")]
    cells = "".join(f'<div class="pf-step"><div class="pf-step-n">{n}</div><div class="pf-step-t">{t}</div>'
                    f'<div class="pf-step-d">{d}</div></div>' for n, t, d in steps)
    return f'<div class="pf-empty">{cells}</div>'


# ----------------------------------------------------------------------------- clip data
def clip_rows(promo, eps):
    """Beats of the clip in play order, with clip-relative time and a zone tag (hook / cliff / '')."""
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
            rows.append({"cut_before": bool(i) and k == 0, "rel": round(rel, 2), "ep": seg["episode"],
                         "ts": fmt(b.start), "kind": b.kind, "speaker": b.speaker, "emotion": b.emotion,
                         "text": b.text, "zone": zone})
        clip_t += seg["end"] - seg["start"]
    return rows


def clip_label(p, short=False):
    if short:
        s = p["segments"][0]
        more = f" +{len(p['segments']) - 1}" if len(p["segments"]) > 1 else ""
        return f"Ep {s['episode']}, {s['start_ts'][:5]}{more}"
    return " + ".join(f"Ep {s['episode']}, {s['start_ts']}-{s['end_ts']}" for s in p["segments"])


# ----------------------------------------------------------------------------- pieces
def poster_html(p, slot, angle, decision="", label="Ad"):
    j = p.get("judge", {})
    stamp = {"approved": '<div class="pf-stamp ok">Approved</div>',
             "rejected": '<div class="pf-stamp no">Rejected</div>'}.get(decision, "")
    pitch = j.get("ad_angle") or angle.capitalize()
    return (f'<div class="pf-poster" style="--ac:{angle_color(angle)}">'
            f'<div class="pf-poster-top"><span class="pf-pill">{label} {slot}</span>'
            f'<span class="pf-pill">{p["duration"]:.0f}s</span></div>'
            f'<div class="pf-poster-hook">{esc(p.get("hook", ""))}</div>'
            f'<div class="pf-poster-row"><div class="pf-poster-foot">{esc(pitch)}<br>{esc(clip_label(p, True))}</div>'
            f'<div class="pf-poster-score">{p["score"]:.1f}</div></div>{stamp}</div>')


def strip_html(promo, durations):
    out = []
    for seg in promo["segments"]:
        dur = max(durations.get(seg["episode"], seg["end"]), seg["end"], 1)
        left, width = seg["start"] / dur * 100, max(1.5, (seg["end"] - seg["start"]) / dur * 100)
        out.append(f'<div class="pf-strip-row"><span class="pf-strip-label">Episode {seg["episode"]}</span>'
                   f'<div class="pf-strip-bar" title="{seg["start_ts"]} to {seg["end_ts"]} of {fmt(dur)}">'
                   f'<div class="pf-strip-clip" style="left:{left:.1f}%;width:{width:.1f}%"></div></div>'
                   f'<span class="pf-strip-label" style="min-width:0">{seg["start_ts"]}-{seg["end_ts"]}</span></div>')
    return "".join(out)


def score_html(p):
    parts = p.get("score_parts", {})
    j = p.get("judge", {})
    names = [("thumb_stop", "Stops the scroll"), ("need_to_continue", "Need to continue"),
             ("standalone", "Clear to strangers"), ("funnel_fit", "Funnel fit")]
    rows = "".join(f'<span>{label}</span><div class="pf-bar"><div style="width:{min(100, float(parts.get(k, 0) or 0) * 10):.0f}%">'
                   f'</div></div><span class="pf-num">{float(parts.get(k, 0) or 0):.0f}</span>' for k, label in names)
    notes = []
    if str(j.get("spoiler_risk", "")).lower() in ("medium", "high"):
        notes.append(f"{j['spoiler_risk']} spoiler risk")
    if j.get("resolved_inside"):
        notes.append("tension resolves inside the clip")
    note = ("Lowered for " + " and ".join(notes)) if notes else "Business score out of 10"
    return (f'<div class="pf-bars">{rows}</div><div class="pf-score"><span class="pf-score-n">{p["score"]:.1f}</span>'
            f'<span class="pf-score-note">{esc(note)}</span></div>')


def count_bars_html(items):
    """Horizontal bars for (label, count) pairs, scaled to the largest count."""
    top = max((c for _, c in items), default=1) or 1
    rows = "".join(f'<span>{esc(label[0].upper() + label[1:])}</span><div class="pf-bar"><div style="width:{c / top * 100:.0f}%;'
                   f'background:{AMBER}"></div></div><span class="pf-num">{c}</span>' for label, c in items)
    return f'<div class="pf-bars" style="grid-template-columns: minmax(150px, 1.4fr) 1fr 26px">{rows}</div>'


def flags_html(flags):
    return "".join(f'<div class="pf-flag">{esc(f[0].upper() + f[1:])}</div>' for f in flags)


def reader_html(rows):
    out = [f'<div class="pf-legend"><span><span class="pf-key" style="background:{AMBER}"></span>First 3 seconds</span>'
           '<span><span class="pf-key" style="background:{VIOLET}"></span>Cliffhanger</span>'
           '<span><span class="pf-key" style="background:{PAPER}"></span>Cut</span></div><div class="pf-reader">']
    for r in rows:
        if r["cut_before"]:
            out.append(f'<div class="pf-cut">Cut to episode {r["ep"]}, {r["ts"]}</div>')
        t = f'{int(r["rel"] // 60)}:{r["rel"] % 60:04.1f}'
        if r["kind"] == "DIALOGUE":
            emo = f' <span class="pf-emotion">({esc(r["emotion"])})</span>' if r["emotion"] else ""
            body = f'<span class="pf-speaker">{esc(r["speaker"].title())}</span>{emo}: {esc(r["text"])}'
        else:
            body = f'<span class="pf-visual">{esc(r["text"])}</span>'
        out.append(f'<div class="pf-line {r["zone"]}"><span class="pf-time">{t}</span><span>{body}</span></div>')
    out.append("</div>")
    return "".join(out)


# ----------------------------------------------------------------------------- the phone
def phone_html(p, rows, show, angle):
    """A 9:16 phone that plays the promo's lines at their real timing, with the hook window,
    cut points and cliffhanger marked on the progress bar."""
    segs, cuts, t = p["segments"], [], 0.0
    for s in segs[:-1]:
        t += s["end"] - s["start"]
        cuts.append(round(t, 2))
    cliff = next((r["rel"] for r in rows if r["zone"] == "cliff"), p["duration"])
    data = {"dur": round(p["duration"], 2), "cuts": cuts, "cliff": cliff, "hook": HOOK_SECONDS,
            "rows": [{"t": r["rel"], "k": r["kind"], "who": r["speaker"].title(), "emo": r["emotion"],
                      "x": r["text"], "ep": r["ep"]} for r in rows]}
    payload = json.dumps(data).replace("</", "<\\/")
    return f"""<!doctype html><html><head><meta charset="utf-8">
<link rel="stylesheet" href="{FONTS}">
<style>
html,body{{margin:0;background:transparent;color:{PAPER};font-family:'Poppins',system-ui,sans-serif}}
.wrap{{display:flex;justify-content:center;padding:6px 0}}
.phone{{width:300px;height:580px;border-radius:38px;padding:9px;background:#08080B;
  box-shadow:inset 0 0 0 2px #2A2A33, 0 18px 40px rgba(0,0,0,.45)}}
.screen{{position:relative;width:100%;height:100%;border-radius:30px;overflow:hidden;
  background:radial-gradient(120% 70% at 30% 0%, {angle_color(angle)} 0%, transparent 60%),
             linear-gradient(180deg,#1E1E27 0%,{VELVET} 75%)}}
.notch{{position:absolute;top:9px;left:50%;transform:translateX(-50%);width:84px;height:20px;border-radius:12px;background:#08080B}}
.top{{position:absolute;top:40px;left:16px;right:16px;display:flex;justify-content:space-between;align-items:center;font-size:12px}}
.chip{{background:rgba(0,0,0,.35);padding:4px 9px;border-radius:999px;max-width:170px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}}
.badge{{position:absolute;top:76px;left:16px;font-size:12px;font-weight:600;padding:5px 11px;border-radius:999px;
  background:{AMBER};color:#fff;opacity:0;transition:opacity .25s}}
.badge.on{{opacity:1}} .badge.cliff{{background:{VIOLET};color:#fff}}
.stage{{position:absolute;left:20px;right:20px;top:118px;bottom:118px;display:flex;flex-direction:column;justify-content:flex-end;gap:14px}}
.prev{{font-size:13.5px;line-height:1.35;opacity:.42}}
.who{{font-size:12px;opacity:.75;margin-bottom:5px}}
.cur{{font-family:'Poppins',system-ui,sans-serif;font-size:23px;line-height:1.22;font-weight:600;transition:opacity .2s}}
.vis{{font-style:italic;font-size:14.5px;line-height:1.4;opacity:.82}}
.bar{{position:absolute;left:18px;right:18px;bottom:76px;height:6px;border-radius:3px;background:rgba(243,237,228,.16);cursor:pointer}}
.hz{{position:absolute;left:0;top:0;height:6px;border-radius:3px 0 0 3px;background:{AMBER};opacity:.8}}
.cz{{position:absolute;top:0;height:6px;border-radius:0 3px 3px 0;background:{VIOLET};opacity:.85}}
.fill{{position:absolute;left:0;top:-2px;height:10px;width:2px;border-radius:1px;background:{PAPER};box-shadow:0 0 6px rgba(243,237,228,.6)}}
.tick{{position:absolute;top:-4px;width:2px;height:14px;border-radius:1px;background:{PAPER}}}
.ctrl{{position:absolute;bottom:22px;left:16px;right:16px;display:flex;align-items:center;gap:8px}}
button{{font:inherit;font-size:13px;font-weight:600;border:0;border-radius:999px;padding:8px 15px;cursor:pointer;background:{PAPER};color:{VELVET}}}
button.g{{background:rgba(243,237,228,.14);color:{PAPER};padding:8px 12px}}
button:focus-visible{{outline:2px solid {AMBER};outline-offset:2px}}
.time{{margin-left:auto;font-size:12px;font-variant-numeric:tabular-nums;opacity:.85}}
.end{{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;background:rgba(15,15,20,.55);
  opacity:0;pointer-events:none;transition:opacity .3s}}
.end.on{{opacity:1}}
.end span{{font-family:'Poppins',system-ui,sans-serif;font-size:15px;padding:8px 14px;border-radius:999px;
  border:1px solid {PAPER};color:{PAPER};background:rgba(15,15,20,.75)}}
@media (prefers-reduced-motion: reduce){{*{{transition:none!important}}}}
</style></head><body><div class="wrap"><div class="phone"><div class="screen">
<div class="notch"></div>
<div class="top"><span class="chip">{esc(show)}</span><span class="chip" id="ep"></span></div>
<div class="badge" id="badge"></div>
<div class="stage"><div class="prev" id="prev"></div><div><div class="who" id="who"></div><div id="cur" class="cur"></div></div></div>
<div class="bar" id="bar"><div class="hz" id="hz"></div><div class="cz" id="cz"></div><div class="fill" id="fill"></div></div>
<div class="end" id="end"><span>Cut on the cliffhanger</span></div>
<div class="ctrl"><button id="play" aria-label="Play">Play</button><button class="g" id="back" aria-label="Restart">Restart</button>
<button class="g" id="speed" aria-label="Speed">1x</button><span class="time" id="time"></span></div>
</div></div></div>
<script>
const D = {payload};
const $ = id => document.getElementById(id);
let t = 0, playing = false, speed = 1, last = null;
const pct = x => (100 * x / D.dur) + '%';
$('hz').style.width = pct(Math.min(D.hook, D.dur));
$('cz').style.left = pct(D.cliff); $('cz').style.width = pct(Math.max(0, D.dur - D.cliff));
D.cuts.forEach(c => {{ const k = document.createElement('div'); k.className = 'tick'; k.style.left = pct(c); $('bar').appendChild(k); }});
const mm = s => Math.floor(s / 60) + ':' + String(Math.floor(s % 60)).padStart(2, '0');
function render() {{
  let i = -1; for (let k = 0; k < D.rows.length; k++) if (D.rows[k].t <= t + 0.01) i = k;
  const r = D.rows[Math.max(i, 0)] || {{x: '', k: 'ACTION', ep: ''}};
  let pi = -1; for (let k = Math.max(i, 0) - 1; k >= 0; k--) if (D.rows[k].k === 'DIALOGUE') {{ pi = k; break; }}
  $('ep').textContent = 'Episode ' + r.ep;
  if (r.k === 'DIALOGUE') {{ $('who').textContent = r.who + (r.emo ? ' (' + r.emo + ')' : ''); $('cur').className = 'cur'; }}
  else {{ $('who').textContent = ''; $('cur').className = 'vis'; }}
  $('cur').textContent = r.x;
  $('prev').textContent = pi >= 0 && pi !== i ? D.rows[pi].who + ': ' + D.rows[pi].x : '';
  const b = $('badge');
  if (t < D.hook) {{ b.className = 'badge on'; b.textContent = 'Hook window  0:0' + Math.floor(t); }}
  else if (t >= D.cliff) {{ b.className = 'badge cliff on'; b.textContent = 'Cliffhanger'; }}
  else b.className = 'badge';
  $('fill').style.left = 'calc(' + pct(Math.min(t, D.dur)) + ' - 1px)';
  $('time').textContent = mm(t) + ' / ' + mm(D.dur);
  $('end').className = 'end' + (t >= D.dur ? ' on' : '');
}}
function loop(ts) {{
  if (!playing) return;
  if (last !== null) t += (ts - last) / 1000 * speed;
  last = ts;
  if (t >= D.dur) {{ t = D.dur; playing = false; $('play').textContent = 'Replay'; render(); return; }}
  render(); requestAnimationFrame(loop);
}}
$('play').onclick = () => {{
  if (t >= D.dur) t = 0;
  playing = !playing; last = null; $('play').textContent = playing ? 'Pause' : 'Play';
  if (playing) requestAnimationFrame(loop); else render();
}};
$('back').onclick = () => {{ t = 0; last = null; render(); }};
$('speed').onclick = () => {{ speed = speed === 1 ? 2 : 1; $('speed').textContent = speed + 'x'; }};
$('bar').onclick = e => {{ const r = $('bar').getBoundingClientRect(); t = Math.max(0, Math.min(D.dur, (e.clientX - r.left) / r.width * D.dur)); last = null; render(); }};
render();
</script></body></html>"""