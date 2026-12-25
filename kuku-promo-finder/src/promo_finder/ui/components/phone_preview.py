"""Self-contained 9:16 vertical phone preview HTML/JS simulator."""
from __future__ import annotations

import json

from .theme import (
    BG,
    CYAN,
    FONTS,
    HOOK_SECONDS,
    PAPER,
    VIOLET,
    angle_color,
    esc,
)


def phone_html(p, rows, show, angle):
    segs, cuts, t = p["segments"], [], 0.0
    for s in segs[:-1]:
        t += s["end"] - s["start"]
        cuts.append(round(t, 2))
    cliff = next((r["rel"] for r in rows if r["zone"] == "cliff"), p["duration"])
    ac = angle_color(angle)
    data = {
        "dur":  round(p["duration"], 2),
        "cuts": cuts,
        "cliff": cliff,
        "hook":  HOOK_SECONDS,
        "rows": [{"t": r["rel"], "k": r["kind"], "who": r["speaker"].title(),
                  "emo": r["emotion"], "x": r["text"], "ep": r["ep"]} for r in rows],
    }
    payload = json.dumps(data).replace("</", "<\\/")
    return f"""<!doctype html><html><head><meta charset="utf-8">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="{FONTS}">
<style>
html,body{{margin:0;padding:0;background:transparent;color:{PAPER};
  font-family:'Plus Jakarta Sans',system-ui,sans-serif;overflow:hidden}}
*{{box-sizing:border-box}}
.wrap{{display:flex;justify-content:center;align-items:flex-start;padding:6px 0}}
.phone{{
  width:294px;height:588px;border-radius:44px;padding:10px;
  background:linear-gradient(160deg,#1D1B2B 0%,#09090F 100%);
  box-shadow:
    inset 0 0 0 1.5px rgba(255,255,255,0.1),
    inset 0 0 0 3px #09090F,
    0 24px 56px rgba(0,0,0,0.7),
    0 8px 28px rgba(139,92,246,0.15);
}}
.screen{{
  position:relative;width:100%;height:100%;border-radius:34px;overflow:hidden;
  background:
    radial-gradient(ellipse 100% 55% at 20% 0%, {ac} 0%, transparent 55%),
    radial-gradient(ellipse 60% 40% at 90% 90%, rgba(56,189,248,0.2) 0%, transparent 50%),
    linear-gradient(180deg,#171725 0%,{BG} 80%);
}}
.notch{{
  position:absolute;top:10px;left:50%;transform:translateX(-50%);
  width:88px;height:22px;border-radius:12px;
  background:#09090F;
  box-shadow:0 0 0 1px rgba(255,255,255,0.06);
}}
.top{{
  position:absolute;top:40px;left:14px;right:14px;
  display:flex;justify-content:space-between;align-items:center;font-size:11.5px;
}}
.chip{{
  background:rgba(0,0,0,0.5);padding:4px 10px;border-radius:999px;
  max-width:160px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;
  border:1px solid rgba(255,255,255,0.1);backdrop-filter:blur(6px);
  font-weight:600;font-size:11px;
}}
.badge{{
  position:absolute;top:72px;left:14px;font-size:11px;font-weight:700;
  padding:5px 12px;border-radius:999px;
  background:linear-gradient(135deg,{VIOLET} 0%,rgba(139,92,246,0.8) 100%);
  color:#fff;opacity:0;transition:opacity .22s;
  box-shadow:0 4px 14px rgba(139,92,246,0.5);letter-spacing:0.03em;
}}
.badge.on{{opacity:1}}
.badge.cliff{{
  background:linear-gradient(135deg,{CYAN} 0%,rgba(56,189,248,0.8) 100%);
  box-shadow:0 4px 14px rgba(56,189,248,0.5);color:{BG};
}}
.stage{{
  position:absolute;left:18px;right:18px;top:112px;bottom:120px;
  display:flex;flex-direction:column;justify-content:flex-end;gap:12px;
}}
.prev{{font-size:13px;line-height:1.35;opacity:.38;font-weight:500}}
.who{{font-size:11.5px;color:rgba(244,242,255,.7);margin-bottom:4px;font-weight:600}}
.cur{{font-size:21px;line-height:1.24;font-weight:700;transition:opacity .18s;color:#FFFFFF;text-shadow:0 2px 10px rgba(0,0,0,0.8)}}
.vis{{font-style:italic;font-size:14px;line-height:1.42;opacity:.85;font-weight:400;color:#DDD6FE}}
.bar{{
  position:absolute;left:16px;right:16px;bottom:74px;height:5px;
  border-radius:3px;background:rgba(255,255,255,0.12);cursor:pointer;
}}
.hz{{
  position:absolute;left:0;top:0;height:5px;border-radius:3px 0 0 3px;
  background:{VIOLET};opacity:.85;box-shadow:0 0 8px rgba(139,92,246,0.6);
}}
.cz{{
  position:absolute;top:0;height:5px;border-radius:0 3px 3px 0;
  background:{CYAN};opacity:.9;box-shadow:0 0 8px rgba(56,189,248,0.6);
}}
.fill{{
  position:absolute;left:0;top:-3px;height:11px;width:3px;border-radius:2px;
  background:{PAPER};box-shadow:0 0 8px rgba(244,242,255,.9);
}}
.tick{{
  position:absolute;top:-4px;width:2px;height:13px;border-radius:1px;
  background:rgba(255,255,255,0.45);
}}
.ctrl{{
  position:absolute;bottom:16px;left:14px;right:14px;
  display:flex;align-items:center;gap:6px;
}}
button{{
  font-family:'Plus Jakarta Sans',system-ui,sans-serif;
  font-size:12px;font-weight:700;border:0;border-radius:999px;
  padding:8px 16px;cursor:pointer;
  background:linear-gradient(135deg,{VIOLET} 0%,{CYAN} 100%);color:#fff;
  letter-spacing:0.02em;
  box-shadow:0 4px 14px rgba(139,92,246,0.4);
  transition:filter .15s ease,transform .12s ease;
}}
button:hover{{filter:brightness(1.12);transform:scale(1.03)}}
button.g{{
  background:rgba(255,255,255,0.08);color:{PAPER};padding:8px 12px;
  border:1px solid rgba(255,255,255,0.12);box-shadow:none;
}}
button.g:hover{{background:rgba(255,255,255,0.16)}}
.time{{margin-left:auto;font-size:11px;font-family:'JetBrains Mono',monospace;opacity:.8;font-weight:600}}
.end{{
  position:absolute;inset:0;display:flex;align-items:center;justify-content:center;
  background:rgba(9,9,15,.75);opacity:0;pointer-events:none;transition:opacity .3s;
  backdrop-filter:blur(6px);
}}
.end.on{{opacity:1}}
.end span{{
  font-size:14px;padding:10px 18px;border-radius:999px;
  border:1px solid rgba(244,242,255,.3);color:{PAPER};
  background:rgba(17,17,27,.9);font-weight:700;
  box-shadow:0 0 24px rgba(139,92,246,.4);
}}
</style></head><body><div class="wrap"><div class="phone"><div class="screen">
<div class="notch"></div>
<div class="top"><span class="chip">{esc(show)}</span><span class="chip" id="ep"></span></div>
<div class="badge" id="badge"></div>
<div class="stage"><div class="prev" id="prev"></div><div><div class="who" id="who"></div><div id="cur" class="cur"></div></div></div>
<div class="bar" id="bar"><div class="hz" id="hz"></div><div class="cz" id="cz"></div><div class="fill" id="fill"></div></div>
<div class="end" id="end"><span>Cut on the cliffhanger ✦</span></div>
<div class="ctrl"><button id="play" aria-label="Play">Play</button><button class="g" id="back" aria-label="Restart">↺</button>
<button class="g" id="speed" aria-label="Speed">1×</button><span class="time" id="time"></span></div>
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
  $('ep').textContent = 'Ep ' + r.ep;
  if (r.k === 'DIALOGUE') {{ $('who').textContent = r.who + (r.emo ? ' (' + r.emo + ')' : ''); $('cur').className = 'cur'; }}
  else {{ $('who').textContent = ''; $('cur').className = 'vis'; }}
  $('cur').textContent = r.x;
  $('prev').textContent = pi >= 0 && pi !== i ? D.rows[pi].who + ': ' + D.rows[pi].x : '';
  const b = $('badge');
  if (t < D.hook) {{ b.className = 'badge on'; b.textContent = '⚡ Hook 0:0' + Math.floor(t); }}
  else if (t >= D.cliff) {{ b.className = 'badge cliff on'; b.textContent = '✦ Cliffhanger'; }}
  else b.className = 'badge';
  $('fill').style.left = 'calc(' + pct(Math.min(t, D.dur)) + ' - 1.5px)';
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
$('speed').onclick = () => {{ speed = speed === 1 ? 2 : 1; $('speed').textContent = speed + '×'; }};
$('bar').onclick = e => {{ const r = $('bar').getBoundingClientRect(); t = Math.max(0, Math.min(D.dur, (e.clientX - r.left) / r.width * D.dur)); last = null; render(); }};
render();
</script></body></html>"""
