"""
Display helpers for the Streamlit app. No pipeline logic here.

The clip reader marks the two things the brief asks a promo to have:
the hook (first 3 seconds) and the cliffhanger (the end), so a reviewer can check them at a glance.
"""
import html
from promo_finder.parser import fmt

HOOK_SECONDS = 3.0

CSS = """
<style>
.pf-strip {margin: 2px 0 10px 0;}
.pf-strip-row {display: flex; align-items: center; gap: 10px; margin: 4px 0;}
.pf-strip-label {font-size: 0.8rem; opacity: 0.75; min-width: 92px;}
.pf-strip-bar {position: relative; flex: 1; height: 12px; border-radius: 6px;
  background: rgba(128,128,128,0.18);}
.pf-strip-clip {position: absolute; top: 0; height: 12px; border-radius: 6px; background: #e11d48;}
.pf-reader {font-size: 0.92rem; line-height: 1.45; max-height: 460px; overflow-y: auto;
  border: 1px solid rgba(128,128,128,0.25); border-radius: 8px; padding: 6px 0;}
.pf-line {display: grid; grid-template-columns: 54px 1fr; gap: 10px; padding: 4px 12px;
  border-left: 4px solid transparent;}
.pf-line.hook {background: rgba(245,158,11,0.14); border-left-color: #d97706;}
.pf-line.cliff {background: rgba(124,58,237,0.14); border-left-color: #7c3aed;}
.pf-time {font-size: 0.78rem; opacity: 0.6; padding-top: 2px; font-variant-numeric: tabular-nums;}
.pf-speaker {font-weight: 600;}
.pf-emotion {opacity: 0.6; font-size: 0.82rem;}
.pf-visual {font-style: italic; opacity: 0.8;}
.pf-cut {text-align: center; font-size: 0.78rem; opacity: 0.6; padding: 4px 0;
  border-top: 1px dashed rgba(128,128,128,0.5); margin: 4px 12px;}
.pf-legend {display: flex; gap: 16px; font-size: 0.8rem; margin: 4px 0 8px 0;}
.pf-key {display: inline-block; width: 12px; height: 12px; border-radius: 3px; vertical-align: -1px;
  margin-right: 6px;}
.pf-bars {display: grid; grid-template-columns: 128px 1fr 32px; gap: 6px 10px; align-items: center;
  font-size: 0.85rem;}
.pf-bar {height: 8px; border-radius: 4px; background: rgba(128,128,128,0.18); overflow: hidden;}
.pf-bar > div {height: 8px; background: #2563eb;}
.pf-num {text-align: right; font-variant-numeric: tabular-nums;}
</style>
"""


def clip_rows(promo, eps):
    """Beats of the clip in play order, with clip-relative time and a zone tag (hook / cliff / '')."""
    rows, clip_t = [], 0.0
    cliff_id = promo.get("cliffhanger_beat")
    last = len(promo["segments"]) - 1
    cliff_start = None
    for i, seg in enumerate(promo["segments"]):
        ep = eps[seg["episode"]]
        beats = [b for b in ep.beats if b.kind != "CAMERA"
                 and b.start >= seg["start"] - 0.05 and b.end <= seg["end"] + 0.05]
        if i == last:
            cb = next((b for b in beats if b.id == cliff_id), None)
            cliff_start = cb.start if cb else (beats[-1].start if beats else None)
        for b in beats:
            rel = clip_t + (b.start - seg["start"])
            zone = "hook" if rel < HOOK_SECONDS else ""
            if i == last and cliff_start is not None and b.start >= cliff_start - 0.05:
                zone = "cliff"
            rows.append({"cut_before": bool(i) and b is beats[0], "rel": rel, "ep": seg["episode"],
                         "ts": fmt(b.start), "kind": b.kind, "speaker": b.speaker,
                         "emotion": b.emotion, "text": b.text, "zone": zone})
        clip_t += seg["end"] - seg["start"]
    return rows


def reader_html(rows):
    out = [CSS, '<div class="pf-legend">'
           '<span><span class="pf-key" style="background:#d97706"></span>First 3 seconds (hook)</span>'
           '<span><span class="pf-key" style="background:#7c3aed"></span>Ending (cliffhanger)</span></div>',
           '<div class="pf-reader">']
    for r in rows:
        if r["cut_before"]:
            out.append(f'<div class="pf-cut">cut to episode {r["ep"]}, {r["ts"]}</div>')
        t = f'{int(r["rel"] // 60)}:{r["rel"] % 60:04.1f}'
        if r["kind"] == "DIALOGUE":
            emo = f' <span class="pf-emotion">({html.escape(r["emotion"])})</span>' if r["emotion"] else ""
            body = (f'<span class="pf-speaker">{html.escape(r["speaker"].title())}</span>{emo}: '
                    f'{html.escape(r["text"])}')
        else:
            body = f'<span class="pf-visual">{html.escape(r["text"])}</span>'
        out.append(f'<div class="pf-line {r["zone"]}"><span class="pf-time">{t}</span><span>{body}</span></div>')
    out.append("</div>")
    return "".join(out)


def strip_html(promo, durations):
    """Where each segment sits inside its episode."""
    out = [CSS, '<div class="pf-strip">']
    for seg in promo["segments"]:
        dur = max(durations.get(seg["episode"], seg["end"]), seg["end"], 1)
        left, width = seg["start"] / dur * 100, max(1.5, (seg["end"] - seg["start"]) / dur * 100)
        out.append(f'<div class="pf-strip-row"><span class="pf-strip-label">Episode {seg["episode"]}</span>'
                   f'<div class="pf-strip-bar" title="{seg["start_ts"]} to {seg["end_ts"]} of {fmt(dur)}">'
                   f'<div class="pf-strip-clip" style="left:{left:.1f}%;width:{width:.1f}%"></div></div>'
                   f'<span class="pf-strip-label" style="min-width:0">{seg["start_ts"]}-{seg["end_ts"]}</span></div>')
    out.append("</div>")
    return "".join(out)


def score_bars_html(parts):
    names = [("thumb_stop", "Stops the scroll"), ("need_to_continue", "Need to continue"),
             ("standalone", "Clear to strangers"), ("funnel_fit", "Funnel fit")]
    out = [CSS, '<div class="pf-bars">']
    for key, label in names:
        v = float(parts.get(key, 0) or 0)
        out.append(f'<span>{label}</span><div class="pf-bar"><div style="width:{min(100, v * 10):.0f}%"></div></div>'
                   f'<span class="pf-num">{v:.0f}</span>')
    out.append("</div>")
    return "".join(out)


def clip_label(p):
    return " + ".join(f"Ep {s['episode']}, {s['start_ts']}-{s['end_ts']}" for s in p["segments"])