"""
Promo.Finder — Premium Dark Cinematic AI Design System & UI Components.
Inspired by Linear, Vercel, Arc Browser, and futuristic AI creative tools.

Design System Palette:
- Main background: #09090F
- Sidebar background: #11111B
- Card background: #171725
- Elevated surface: #1D1B2B
- Primary accent: #8B5CF6 (Vibrant Violet)
- Secondary accent: #38BDF8 (Cyber Sky / Cyan)
- Primary text: #F4F2FF
- Secondary text: #9694A8
- Border: rgba(255, 255, 255, 0.08)
- Border radius: 14-20px
"""
import html
import json
from promo_finder.ingest.parser import fmt

HOOK_SECONDS = 3.0

# ── Color System ──────────────────────────────────────────────────────────────
BG       = "#09090F"
SIDEBAR  = "#11111B"
CARD     = "#171725"
SURFACE  = "#1D1B2B"
VIOLET   = "#8B5CF6"
CYAN     = "#38BDF8"
PAPER    = "#F4F2FF"
MUTED    = "#9694A8"
BORDER   = "rgba(255, 255, 255, 0.08)"
BORDER_GLOW = "rgba(139, 92, 246, 0.28)"
GRAD     = "linear-gradient(135deg, #8B5CF6 0%, #38BDF8 100%)"
GRAD_SUB = "linear-gradient(135deg, rgba(139,92,246,0.18) 0%, rgba(56,189,248,0.12) 100%)"
GLOW_PURPLE = "0 0 24px rgba(139, 92, 246, 0.35)"

# Legacy aliases for compatibility with run.py / app.py
AMBER        = "#8B5CF6"
TALLY        = "#38BDF8"
VELVET       = "#09090F"
BOX          = "#11111B"
BRAND_ACCENT = "#8B5CF6"

ANGLE_COLORS = {
    "betrayal & humiliation": "#EC4899",
    "revenge & comeback":     "#F97316",
    "danger & violence":      "#EF4444",
    "secret & reveal":        "#06B6D4",
    "romance & desire":       "#A855F7",
    "family cruelty":         "#6366F1",
    "mystery & threat":       "#3B82F6",
    "other":                  "#8B5CF6",
}

FONTS = "https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:ital,wght@0,300;0,400;0,500;0,600;0,700;0,800;1,400&family=JetBrains+Mono:wght@400;500;600&display=swap"


def angle_color(angle):
    return ANGLE_COLORS.get(str(angle).lower().strip(), ANGLE_COLORS["other"])


def esc(s):
    return html.escape(str(s or ""))


# ── Lucide Icon System ────────────────────────────────────────────────────────
LUCIDE_PATHS = {
    "overview": (
        '<rect width="7" height="9" x="3" y="3" rx="1.5"/>'
        '<rect width="7" height="5" x="14" y="3" rx="1.5"/>'
        '<rect width="7" height="9" x="14" y="12" rx="1.5"/>'
        '<rect width="7" height="5" x="3" y="16" rx="1.5"/>'
    ),
    "discover": (
        '<path d="m12 3-1.9 5.8a2 2 0 0 1-1.3 1.3L3 12l5.8 1.9a2 2 0 0 1 1.3 1.3L12 21l1.9-5.8a2 2 0 0 1 1.3-1.3L21 12l-5.8-1.9a2 2 0 0 1-1.3-1.3Z"/>'
        '<path d="M5 3v4"/><path d="M19 17v4"/><path d="M3 5h4"/><path d="M17 19h4"/>'
    ),
    "hook": (
        '<polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"/>'
    ),
    "preview": (
        '<rect width="14" height="20" x="5" y="2" rx="2" ry="2"/>'
        '<path d="M12 18h.01"/>'
    ),
    "projects": (
        '<path d="M20 20a2 2 0 0 0 2-2V8a2 2 0 0 0-2-2h-7.9a2 2 0 0 1-1.69-.9L9.6 3.9A2 2 0 0 0 7.93 3H4a2 2 0 0 0-2 2v13a2 2 0 0 0 2 2Z"/>'
    ),
    "history": (
        '<circle cx="12" cy="12" r="10"/>'
        '<polyline points="12 6 12 12 16 14"/>'
    ),
    "analytics": (
        '<line x1="12" x2="12" y1="20" y2="10"/>'
        '<line x1="18" x2="18" y1="20" y2="4"/>'
        '<line x1="6" x2="6" y1="20" y2="16"/>'
    ),
    "settings": (
        '<circle cx="12" cy="12" r="3"/>'
        '<path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 0 1 0 2.83 2 2 0 0 1-2.83 0l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-2 2 2 2 0 0 1-2-2v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 0 1-2.83 0 2 2 0 0 1 0-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 0 1-2-2 2 2 0 0 1 2-2h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 0 1 0-2.83 2 2 0 0 1 2.83 0l.06.06a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1-1.51V3a2 2 0 0 1 2-2 2 2 0 0 1 2 2v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 0 1 2.83 0 2 2 0 0 1 0 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82V9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 0 1 2 2 2 2 0 0 1-2 2h-.09a1.65 1.65 0 0 0-1.51 1z"/>'
    ),
    "upload": (
        '<path d="M4 14.899A7 7 0 1 1 15.71 8h1.79a4.5 4.5 0 0 1 2.5 8.242"/>'
        '<path d="M12 12v9"/><path d="m16 16-4-4-4 4"/>'
    ),
    "search": (
        '<circle cx="11" cy="11" r="8"/>'
        '<path d="m21 21-4.3-4.3"/>'
    ),
    "bell": (
        '<path d="M6 8a6 6 0 0 1 12 0c0 7 3 9 3 9H3s3-2 3-9"/>'
        '<path d="M10.3 21a1.94 1.94 0 0 0 3.4 0"/>'
    ),
    "help": (
        '<circle cx="12" cy="12" r="10"/>'
        '<path d="M9.09 9a3 3 0 0 1 5.83 1c0 2-3 3-3 3"/>'
        '<path d="M12 17h.01"/>'
    ),
    "check": '<polyline points="20 6 9 17 4 12"/>',
    "x": '<line x1="18" x2="6" y1="6" y2="18"/><line x1="6" x2="18" y1="6" y2="18"/>',
    "film": (
        '<rect width="18" height="18" x="3" y="3" rx="2"/>'
        '<path d="M7 3v18"/><path d="M3 7.5h4"/><path d="M3 12h18"/><path d="M3 16.5h4"/>'
        '<path d="M17 3v18"/><path d="M17 7.5h4"/><path d="M17 16.5h4"/>'
    ),
    "flame": (
        '<path d="M8.5 14.5A2.5 2.5 0 0 0 11 12c0-1.38-.5-2-1-3-1.072-2.143-.224-4.054 2-6 .5 2.5 2 4.9 4 6.5 2 1.6 3 3.5 3 5.5a7 7 0 1 1-14 0c0-1.153.433-2.294 1-3a2.5 2.5 0 0 0 2.5 3.5z"/>'
    ),
    "sparkle_mini": '<path d="m12 3-1.9 5.8a2 2 0 0 1-1.3 1.3L3 12l5.8 1.9a2 2 0 0 1 1.3 1.3L12 21l1.9-5.8a2 2 0 0 1 1.3-1.3L21 12l-5.8-1.9a2 2 0 0 1-1.3-1.3Z"/>',
    "layers": (
        '<polygon points="12 2 2 7 12 12 22 7 12 2"/>'
        '<polyline points="2 17 12 22 22 17"/>'
        '<polyline points="2 12 12 17 22 12"/>'
    ),
    "download": (
        '<path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/>'
        '<polyline points="7 10 12 15 17 10"/>'
        '<line x1="12" x2="12" y1="15" y2="3"/>'
    ),
    "arrow_right": '<line x1="5" x2="19" y1="12" y2="12"/><polyline points="12 5 19 12 12 19"/>',
    "chevron_right": '<polyline points="9 18 15 12 9 6"/>',
    "play": '<polygon points="5 3 19 12 5 21 5 3"/>',
    "check_circle": (
        '<path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/>'
        '<polyline points="22 4 12 14.01 9 11.01"/>'
    ),
    "clock": '<circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/>',
    "shield": (
        '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/>'
    ),
    "cpu": (
        '<rect width="16" height="16" x="4" y="4" rx="2"/>'
        '<rect width="6" height="6" x="9" y="9" rx="1"/>'
        '<path d="M15 2v2"/><path d="M15 20v2"/><path d="M2 15h2"/><path d="M2 9h2"/>'
        '<path d="M20 15h2"/><path d="M20 9h2"/><path d="M9 2v2"/><path d="M9 20v2"/>'
    ),
}


def icon_svg(name, size=18, color="currentColor", extra_style=""):
    path = LUCIDE_PATHS.get(name, LUCIDE_PATHS["sparkle_mini"])
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" '
        f'viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2" '
        f'stroke-linecap="round" stroke-linejoin="round" '
        f'style="display:inline-block;vertical-align:middle;flex-shrink:0;{extra_style}">'
        f'{path}</svg>'
    )


# ── Full Theme CSS ────────────────────────────────────────────────────────────
def theme_css():
    return f"""
<style>
/* ── Typography & Google Fonts ── */
@import url('{FONTS}');

*, *::before, *::after {{
  box-sizing: border-box;
}}

html, body, .stApp {{
  background-color: {BG} !important;
  color: {PAPER} !important;
  font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif !important;
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
}}

/* ── Container Layout ── */
.block-container {{
  padding-top: 1.5rem !important;
  padding-bottom: 4rem !important;
  max-width: 1400px !important;
}}

/* ── Custom Scrollbar ── */
::-webkit-scrollbar {{
  width: 6px;
  height: 6px;
}}
::-webkit-scrollbar-track {{
  background: {BG};
}}
::-webkit-scrollbar-thumb {{
  background: rgba(139, 92, 246, 0.35);
  border-radius: 99px;
}}
::-webkit-scrollbar-thumb:hover {{
  background: rgba(139, 92, 246, 0.65);
}}

/* ── Left Sidebar (Linear/Arc Inspired) ── */
[data-testid="stSidebar"] {{
  background: {SIDEBAR} !important;
  border-right: 1px solid {BORDER} !important;
  box-shadow: 6px 0 36px rgba(0, 0, 0, 0.5) !important;
}}
[data-testid="stSidebar"] > div:first-child {{
  background: {SIDEBAR} !important;
  padding-top: 1rem !important;
  padding-left: 1rem !important;
  padding-right: 1rem !important;
}}

/* Sidebar navigation styling for st.radio */
[data-testid="stSidebar"] [data-testid="stRadio"] div[role="radiogroup"] {{
  gap: 4px !important;
  display: flex !important;
  flex-direction: column !important;
}}
[data-testid="stSidebar"] [data-testid="stRadio"] label {{
  display: flex !important;
  align-items: center !important;
  gap: 12px !important;
  padding: 10px 14px !important;
  border-radius: 12px !important;
  background: transparent !important;
  border: 1px solid transparent !important;
  transition: all 0.16s cubic-bezier(0.4, 0, 0.2, 1) !important;
  cursor: pointer !important;
  color: {MUTED} !important;
  font-size: 0.88rem !important;
  font-weight: 500 !important;
}}
[data-testid="stSidebar"] [data-testid="stRadio"] label:hover {{
  background: rgba(255, 255, 255, 0.04) !important;
  color: {PAPER} !important;
  transform: translateX(2px) !important;
}}
[data-testid="stSidebar"] [data-testid="stRadio"] label:has(input:checked) {{
  background: {SURFACE} !important;
  color: #FFFFFF !important;
  border: 1px solid rgba(139, 92, 246, 0.38) !important;
  box-shadow: 0 4px 20px rgba(139, 92, 246, 0.18), inset 0 1px 0 rgba(255, 255, 255, 0.08) !important;
  font-weight: 600 !important;
}}
[data-testid="stSidebar"] [data-testid="stRadio"] label:has(input:checked) p {{
  color: #FFFFFF !important;
  font-weight: 600 !important;
}}
[data-testid="stSidebar"] [data-testid="stRadio"] div[data-testid="stWidgetLabel"] {{
  display: none !important;
}}
/* Clean modern sidebar navigation tabs (hide radio bullet and ensure labels are 100% visible) */
[data-testid="stSidebar"] [data-testid="stRadio"] input[type="radio"] {{
  display: none !important;
}}
[data-testid="stSidebar"] [data-testid="stRadio"] div[role="radiogroup"] label > div:first-of-type:not(:last-of-type) {{
  display: none !important;
  visibility: hidden !important;
  width: 0 !important;
  height: 0 !important;
  opacity: 0 !important;
}}
[data-testid="stSidebar"] [data-testid="stRadio"] div[role="radiogroup"] label > div:last-of-type {{
  display: flex !important;
  align-items: center !important;
  width: 100% !important;
  visibility: visible !important;
  opacity: 1 !important;
}}
[data-testid="stSidebar"] [data-testid="stRadio"] div[role="radiogroup"] label [data-testid="stMarkdownContainer"] {{
  display: flex !important;
  align-items: center !important;
  width: 100% !important;
  visibility: visible !important;
  opacity: 1 !important;
}}
[data-testid="stSidebar"] [data-testid="stRadio"] div[role="radiogroup"] label [data-testid="stMarkdownContainer"] p {{
  display: block !important;
  visibility: visible !important;
  opacity: 1 !important;
  font-size: 0.92rem !important;
  font-weight: 500 !important;
  color: {MUTED} !important;
  margin: 0 !important;
  line-height: 1.4 !important;
}}
[data-testid="stSidebar"] [data-testid="stRadio"] div[role="radiogroup"] label:hover [data-testid="stMarkdownContainer"] p {{
  color: {PAPER} !important;
}}
[data-testid="stSidebar"] [data-testid="stRadio"] div[role="radiogroup"] label:has(input:checked) [data-testid="stMarkdownContainer"] p {{
  color: #FFFFFF !important;
  font-weight: 700 !important;
}}

/* ── Primary Action Buttons (Cinematic Glow) ── */
.stApp [data-testid="stBaseButton-primary"] button {{
  background: {GRAD} !important;
  border: none !important;
  border-radius: 14px !important;
  font-weight: 700 !important;
  color: #FFFFFF !important;
  letter-spacing: -0.01em !important;
  padding: 10px 22px !important;
  box-shadow: 0 4px 22px rgba(139, 92, 246, 0.4), inset 0 1px 0 rgba(255, 255, 255, 0.25) !important;
  transition: all 0.2s cubic-bezier(0.4, 0, 0.2, 1) !important;
}}
.stApp [data-testid="stBaseButton-primary"] button:hover {{
  filter: brightness(1.12) !important;
  transform: translateY(-2px) scale(1.01) !important;
  box-shadow: 0 8px 32px rgba(139, 92, 246, 0.55), 0 0 16px rgba(56, 189, 248, 0.4) !important;
}}
.stApp [data-testid="stBaseButton-primary"] button:active {{
  transform: translateY(0) scale(0.99) !important;
}}
.stApp [data-testid="stBaseButton-primary"] button p {{
  color: #FFFFFF !important;
  font-weight: 700 !important;
}}

/* ── Secondary & Outline Buttons ── */
.stApp [data-testid="stBaseButton-secondary"] button,
.stApp [data-testid="stDownloadButton"] button {{
  border-radius: 14px !important;
  border: 1px solid {BORDER} !important;
  background: rgba(255, 255, 255, 0.04) !important;
  color: {PAPER} !important;
  font-weight: 600 !important;
  transition: all 0.18s ease !important;
  backdrop-filter: blur(8px) !important;
}}
.stApp [data-testid="stBaseButton-secondary"] button:hover,
.stApp [data-testid="stDownloadButton"] button:hover {{
  background: rgba(139, 92, 246, 0.12) !important;
  border-color: rgba(139, 92, 246, 0.45) !important;
  color: #FFFFFF !important;
  box-shadow: 0 4px 18px rgba(139, 92, 246, 0.2) !important;
  transform: translateY(-1px) !important;
}}

/* ── File Uploader (Creative Studio Zone) ── */
[data-testid="stFileUploadDropzone"] {{
  background: rgba(23, 23, 37, 0.7) !important;
  border: 1.5px dashed rgba(139, 92, 246, 0.35) !important;
  border-radius: 18px !important;
  padding: 32px 24px !important;
  transition: all 0.22s ease !important;
  box-shadow: inset 0 0 32px rgba(139, 92, 246, 0.04) !important;
}}
[data-testid="stFileUploadDropzone"]:hover {{
  border-color: {VIOLET} !important;
  background: rgba(29, 27, 43, 0.9) !important;
  box-shadow: 0 0 32px rgba(139, 92, 246, 0.25), inset 0 0 24px rgba(139, 92, 246, 0.08) !important;
}}
[data-testid="stFileUploadDropzone"] [data-testid="stBaseButton-secondary"] button {{
  background: {VIOLET} !important;
  color: #fff !important;
  border: none !important;
  border-radius: 10px !important;
}}

/* ── Inputs & Selects ── */
.stApp input, .stApp textarea, [data-testid="stSelectbox"] > div > div {{
  background: {CARD} !important;
  border: 1px solid {BORDER} !important;
  border-radius: 12px !important;
  color: {PAPER} !important;
  font-size: 0.9rem !important;
  transition: all 0.18s ease !important;
}}
.stApp input:focus, .stApp textarea:focus, [data-testid="stSelectbox"] > div > div:focus-within {{
  border-color: {VIOLET} !important;
  box-shadow: 0 0 0 3px rgba(139, 92, 246, 0.25) !important;
}}

/* ── Status Widget ── */
.stApp [data-testid="stStatusWidget"], .stApp .stStatus {{
  background: {CARD} !important;
  border: 1px solid rgba(139, 92, 246, 0.3) !important;
  border-radius: 16px !important;
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.5) !important;
}}

/* ── Segmented Control ── */
[data-testid="stSegmentedControl"] {{
  background: {SIDEBAR} !important;
  border: 1px solid {BORDER} !important;
  border-radius: 999px !important;
  padding: 4px !important;
}}
[data-testid="stSegmentedControl"] [aria-selected="true"] {{
  background: {GRAD} !important;
  border-radius: 999px !important;
  color: #fff !important;
  font-weight: 600 !important;
  box-shadow: 0 2px 12px rgba(139, 92, 246, 0.4) !important;
}}

/* ── Metrics ── */
[data-testid="stMetric"] {{
  background: {CARD} !important;
  border: 1px solid {BORDER} !important;
  border-radius: 16px !important;
  padding: 18px 22px !important;
  box-shadow: 0 4px 24px rgba(0, 0, 0, 0.35) !important;
  transition: transform 0.2s ease, border-color 0.2s ease !important;
}}
[data-testid="stMetric"]:hover {{
  border-color: rgba(139, 92, 246, 0.3) !important;
  transform: translateY(-2px) !important;
}}
[data-testid="stMetricValue"] {{
  font-weight: 800 !important;
  background: {GRAD};
  -webkit-background-clip: text !important;
  -webkit-text-fill-color: transparent !important;
  background-clip: text !important;
  font-size: 2rem !important;
}}
[data-testid="stMetricLabel"] {{
  color: {MUTED} !important;
  font-size: 0.82rem !important;
  text-transform: uppercase !important;
  letter-spacing: 0.05em !important;
  font-weight: 600 !important;
}}

/* ── Toggle Switch ── */
[data-testid="stToggle"] [role="switch"][aria-checked="true"] {{
  background: {VIOLET} !important;
}}

/* ── Expander ── */
.stApp .stExpander {{
  border: 1px solid {BORDER} !important;
  border-radius: 14px !important;
  background: {CARD} !important;
}}

/* ── Keyframe Animations ── */
@keyframes pulse-glow {{
  0%, 100% {{ box-shadow: 0 0 10px rgba(139, 92, 246, 0.5), 0 0 20px rgba(56, 189, 248, 0.3); }}
  50%       {{ box-shadow: 0 0 20px rgba(139, 92, 246, 0.8), 0 0 35px rgba(56, 189, 248, 0.6); }}
}}
@keyframes fadeUp {{
  from {{ opacity: 0; transform: translateY(12px); }}
  to   {{ opacity: 1; transform: translateY(0); }}
}}
@keyframes spinSlow {{
  to {{ transform: rotate(360deg); }}
}}

/* ── Top Bar / Header ── */
.pf-topbar {{
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 8px 0 20px 0;
  margin-bottom: 24px;
  border-bottom: 1px solid {BORDER};
  gap: 16px;
  flex-wrap: wrap;
}}
.pf-breadcrumbs {{
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 0.88rem;
  color: {MUTED};
}}
.pf-breadcrumbs span.active {{
  color: {PAPER};
  font-weight: 600;
}}
.pf-topbar-actions {{
  display: flex;
  align-items: center;
  gap: 12px;
}}
.pf-search-mock {{
  display: flex;
  align-items: center;
  gap: 8px;
  background: {CARD};
  border: 1px solid {BORDER};
  border-radius: 999px;
  padding: 6px 14px;
  font-size: 0.82rem;
  color: {MUTED};
  min-width: 260px;
}}
.pf-search-badge {{
  background: rgba(255, 255, 255, 0.08);
  border-radius: 4px;
  padding: 2px 6px;
  font-size: 0.72rem;
  font-family: 'JetBrains Mono', monospace;
  margin-left: auto;
}}
.pf-icon-btn {{
  width: 36px;
  height: 36px;
  border-radius: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: {CARD};
  border: 1px solid {BORDER};
  color: {MUTED};
  cursor: pointer;
  position: relative;
  transition: all 0.15s ease;
}}
.pf-icon-btn:hover {{
  color: {PAPER};
  border-color: rgba(139, 92, 246, 0.4);
}}
.pf-notif-dot {{
  position: absolute;
  top: 7px;
  right: 7px;
  width: 7px;
  height: 7px;
  border-radius: 50%;
  background: {CYAN};
  box-shadow: 0 0 6px {CYAN};
}}

/* ── Sidebar Brand ── */
.pf-sidebar-header {{
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px 6px 20px;
  border-bottom: 1px solid {BORDER};
  margin-bottom: 16px;
}}
.pf-brand-logo {{
  width: 34px;
  height: 34px;
  border-radius: 10px;
  background: {GRAD};
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 4px 16px rgba(139, 92, 246, 0.45);
  animation: pulse-glow 3s infinite ease-in-out;
  flex-shrink: 0;
}}
.pf-brand-info {{
  display: flex;
  flex-direction: column;
}}
.pf-brand-title {{
  font-weight: 800;
  font-size: 1.15rem;
  letter-spacing: -0.03em;
  color: {PAPER};
  line-height: 1.1;
}}
.pf-brand-title span {{
  background: {GRAD};
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
}}
.pf-brand-badge {{
  font-size: 0.68rem;
  font-weight: 700;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  color: {CYAN};
  margin-top: 3px;
}}

/* ── Sidebar User Profile ── */
.pf-sidebar-profile {{
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 14px 10px;
  border-top: 1px solid {BORDER};
  margin-top: 24px;
  background: rgba(23, 23, 37, 0.4);
  border-radius: 14px;
}}
.pf-user-avatar {{
  width: 34px;
  height: 34px;
  border-radius: 50%;
  background: linear-gradient(135deg, #8B5CF6 0%, #EC4899 100%);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 0.8rem;
  font-weight: 700;
  color: #fff;
  flex-shrink: 0;
}}
.pf-user-meta {{
  display: flex;
  flex-direction: column;
  min-width: 0;
  flex: 1;
}}
.pf-user-name {{
  font-size: 0.85rem;
  font-weight: 700;
  color: {PAPER};
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}}
.pf-user-role {{
  font-size: 0.72rem;
  color: {MUTED};
}}
.pf-user-plan {{
  display: none !important;
  visibility: hidden !important;
  opacity: 0 !important;
  width: 0 !important;
  height: 0 !important;
  margin: 0 !important;
  padding: 0 !important;
  font-size: 0 !important;
  pointer-events: none !important;
}}

/* ── Command Center Hero ── */
.pf-command-hero {{
  position: relative;
  border-radius: 20px;
  padding: 44px 44px 40px;
  overflow: hidden;
  margin-bottom: 24px;
  background:
    radial-gradient(ellipse 70% 50% at 88% 0%, rgba(139, 92, 246, 0.28) 0%, transparent 60%),
    radial-gradient(ellipse 50% 50% at 10% 100%, rgba(56, 189, 248, 0.15) 0%, transparent 60%),
    linear-gradient(155deg, #161528 0%, {BG} 100%);
  border: 1px solid rgba(139, 92, 246, 0.2);
  box-shadow: 0 12px 48px rgba(0, 0, 0, 0.55), inset 0 1px 0 rgba(255, 255, 255, 0.08);
  animation: fadeUp 0.45s ease both;
}}
.pf-hero-badge-row {{
  display: flex;
  gap: 8px;
  margin-bottom: 18px;
  flex-wrap: wrap;
}}
.pf-hero-chip {{
  font-size: 0.74rem;
  font-weight: 700;
  padding: 5px 12px;
  border-radius: 999px;
  letter-spacing: 0.02em;
  background: rgba(139, 92, 246, 0.15);
  border: 1px solid rgba(139, 92, 246, 0.3);
  color: #EDE9FE;
  backdrop-filter: blur(4px);
}}
.pf-hero-h1 {{
  font-size: 2.7rem;
  font-weight: 800;
  line-height: 1.12;
  letter-spacing: -0.035em;
  color: #FFFFFF;
  max-width: 22ch;
  margin: 0 0 16px 0;
}}
.pf-hero-p {{
  font-size: 1.05rem;
  color: {MUTED};
  line-height: 1.6;
  max-width: 58ch;
  margin: 0;
}}

/* ── 4 Compact Analytics Cards ── */
.pf-kpi-grid {{
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 16px;
  margin-bottom: 24px;
}}
@media (max-width: 960px) {{
  .pf-kpi-grid {{ grid-template-columns: repeat(2, 1fr); }}
}}
@media (max-width: 540px) {{
  .pf-kpi-grid {{ grid-template-columns: 1fr; }}
}}
.pf-kpi-card {{
  background: {CARD};
  border: 1px solid {BORDER};
  border-radius: 16px;
  padding: 20px 22px;
  position: relative;
  overflow: hidden;
  transition: all 0.2s cubic-bezier(0.4, 0, 0.2, 1);
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.3);
}}
.pf-kpi-card:hover {{
  transform: translateY(-3px);
  border-color: rgba(139, 92, 246, 0.35);
  box-shadow: 0 8px 30px rgba(139, 92, 246, 0.15);
}}
.pf-kpi-card::before {{
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  height: 2px;
  background: {GRAD};
  opacity: 0;
  transition: opacity 0.2s ease;
}}
.pf-kpi-card:hover::before {{
  opacity: 1;
}}
.pf-kpi-top {{
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 12px;
}}
.pf-kpi-label {{
  font-size: 0.78rem;
  font-weight: 700;
  color: {MUTED};
  text-transform: uppercase;
  letter-spacing: 0.06em;
}}
.pf-kpi-icon-wrap {{
  width: 32px;
  height: 32px;
  border-radius: 10px;
  background: rgba(139, 92, 246, 0.12);
  border: 1px solid rgba(139, 92, 246, 0.25);
  display: flex;
  align-items: center;
  justify-content: center;
  color: {CYAN};
}}
.pf-kpi-val {{
  font-size: 2.1rem;
  font-weight: 800;
  line-height: 1;
  letter-spacing: -0.03em;
  color: #FFFFFF;
  margin-bottom: 6px;
}}
.pf-kpi-sub {{
  font-size: 0.8rem;
  color: {MUTED};
}}

/* ── Section Cards & Panels ── */
.pf-panel {{
  background: {CARD};
  border: 1px solid {BORDER};
  border-radius: 18px;
  padding: 24px;
  margin-bottom: 24px;
  box-shadow: 0 4px 24px rgba(0, 0, 0, 0.35);
}}
.pf-panel-header {{
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 18px;
  padding-bottom: 14px;
  border-bottom: 1px solid {BORDER};
}}
.pf-panel-title {{
  font-size: 1.15rem;
  font-weight: 800;
  letter-spacing: -0.02em;
  color: {PAPER};
  display: flex;
  align-items: center;
  gap: 10px;
}}

/* ── Hook Intelligence Cards Grid ── */
.pf-hook-grid {{
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(360px, 1fr));
  gap: 20px;
  margin: 16px 0 28px;
}}
@media (max-width: 600px) {{
  .pf-hook-grid {{ grid-template-columns: 1fr; }}
}}
.pf-hook-card {{
  background: {CARD};
  border: 1px solid {BORDER};
  border-radius: 18px;
  padding: 22px;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  position: relative;
  overflow: hidden;
  transition: all 0.22s cubic-bezier(0.4, 0, 0.2, 1);
  box-shadow: 0 4px 24px rgba(0, 0, 0, 0.35);
}}
.pf-hook-card:hover {{
  transform: translateY(-4px);
  border-color: rgba(139, 92, 246, 0.4);
  box-shadow: 0 14px 40px rgba(0, 0, 0, 0.5), 0 0 20px rgba(139, 92, 246, 0.15);
}}
.pf-hook-card-top {{
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 14px;
}}
.pf-hook-h3 {{
  font-size: 1.1rem;
  font-weight: 700;
  color: #FFFFFF;
  line-height: 1.35;
  margin: 0 0 10px 0;
  letter-spacing: -0.015em;
}}
.pf-hook-cliff {{
  font-size: 0.88rem;
  color: {MUTED};
  line-height: 1.5;
  margin-bottom: 14px;
}}
.pf-hook-cliff b {{
  color: {CYAN};
}}
.pf-hook-why {{
  background: rgba(139, 92, 246, 0.08);
  border: 1px solid rgba(139, 92, 246, 0.2);
  border-radius: 10px;
  padding: 10px 14px;
  font-size: 0.82rem;
  color: #DDD6FE;
  line-height: 1.5;
  margin-bottom: 16px;
}}
.pf-hook-gauges {{
  display: grid;
  grid-template-columns: 1fr 1fr 1fr;
  gap: 8px;
  margin-bottom: 16px;
  padding: 10px 0;
  border-top: 1px solid {BORDER};
  border-bottom: 1px solid {BORDER};
}}
.pf-gauge-box {{
  text-align: center;
}}
.pf-gauge-num {{
  font-size: 1.1rem;
  font-weight: 800;
  color: {CYAN};
  font-family: 'JetBrains Mono', monospace;
}}
.pf-gauge-lbl {{
  font-size: 0.68rem;
  color: {MUTED};
  text-transform: uppercase;
  letter-spacing: 0.04em;
  margin-top: 2px;
}}

/* ── 9:16 Poster Card (Home & Preview) ── */
.pf-poster {{
  position: relative;
  aspect-ratio: 9 / 16;
  border-radius: 16px;
  overflow: hidden;
  padding: 16px;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  background: linear-gradient(
    165deg,
    color-mix(in srgb, var(--ac) 65%, {BG}) 0%,
    color-mix(in srgb, var(--ac) 24%, {BG}) 50%,
    {BG} 100%
  );
  border: 1px solid rgba(255, 255, 255, 0.08);
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.55);
  transition: all 0.2s cubic-bezier(0.4, 0, 0.2, 1);
}}
.pf-poster:hover {{
  transform: translateY(-4px) scale(1.02);
  border-color: rgba(255, 255, 255, 0.18);
  box-shadow: 0 16px 48px rgba(0, 0, 0, 0.65), 0 0 24px rgba(139, 92, 246, 0.25);
}}
.pf-poster.glow {{
  box-shadow: 0 8px 36px color-mix(in srgb, var(--ac) 50%, transparent);
}}
.pf-poster-top {{
  display: flex;
  justify-content: space-between;
  font-size: 0.75rem;
  font-weight: 700;
}}
.pf-pill {{
  background: rgba(0, 0, 0, 0.55);
  padding: 4px 10px;
  border-radius: 999px;
  backdrop-filter: blur(8px);
  border: 1px solid rgba(255, 255, 255, 0.1);
  color: #fff;
}}
.pf-poster-hook {{
  font-weight: 700;
  font-size: 1.05rem;
  line-height: 1.35;
  display: -webkit-box;
  -webkit-line-clamp: 5;
  -webkit-box-orient: vertical;
  overflow: hidden;
  text-shadow: 0 2px 10px rgba(0, 0, 0, 0.8);
  color: #FFFFFF;
}}
.pf-poster-foot {{
  font-size: 0.74rem;
  line-height: 1.4;
  opacity: 0.9;
  color: #EDE9FE;
}}
.pf-poster-score {{
  font-size: 1.6rem;
  font-weight: 800;
  line-height: 1;
  text-shadow: 0 2px 12px rgba(0, 0, 0, 0.7);
  color: {CYAN};
}}
.pf-poster-row {{
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: 8px;
}}
.pf-stamp {{
  position: absolute;
  top: 42%;
  left: -8%;
  right: -8%;
  transform: rotate(-9deg);
  text-align: center;
  letter-spacing: 0.08em;
  font-weight: 800;
  font-size: 1.0rem;
  padding: 8px 0;
  background: rgba(9, 9, 15, 0.92);
  border-top: 2px solid;
  border-bottom: 2px solid;
  backdrop-filter: blur(8px);
}}
.pf-stamp.ok {{
  color: #10B981;
  border-color: #10B981;
  text-shadow: 0 0 12px rgba(16, 185, 129, 0.5);
}}
.pf-stamp.no {{
  color: #EF4444;
  border-color: #EF4444;
  text-shadow: 0 0 12px rgba(239, 68, 68, 0.5);
}}

/* ── Angle Pills ── */
.pf-angle {{
  display: inline-block;
  padding: 4px 12px;
  border-radius: 999px;
  font-size: 0.74rem;
  font-weight: 700;
  letter-spacing: 0.03em;
  background: color-mix(in srgb, var(--ac) 20%, transparent);
  box-shadow: inset 0 0 0 1px var(--ac);
  color: color-mix(in srgb, var(--ac) 85%, #fff);
}}

/* ── Script Reader ── */
.pf-legend {{
  display: flex;
  gap: 20px;
  font-size: 0.78rem;
  margin: 4px 0 12px;
  color: {MUTED};
}}
.pf-key {{
  display: inline-block;
  width: 10px;
  height: 10px;
  border-radius: 3px;
  margin-right: 6px;
}}
.pf-reader {{
  font-size: 0.9rem;
  line-height: 1.6;
  max-height: 480px;
  overflow-y: auto;
  border-radius: 14px;
  background: rgba(0, 0, 0, 0.35);
  border: 1px solid {BORDER};
  padding: 8px 0;
}}
.pf-line {{
  display: grid;
  grid-template-columns: 60px 1fr;
  gap: 12px;
  padding: 6px 18px;
  border-left: 3px solid transparent;
  transition: background 0.12s ease;
}}
.pf-line:hover {{
  background: rgba(255, 255, 255, 0.04);
}}
.pf-line.hook {{
  background: rgba(139, 92, 246, 0.12);
  border-left-color: {VIOLET};
}}
.pf-line.cliff {{
  background: rgba(56, 189, 248, 0.1);
  border-left-color: {CYAN};
}}
.pf-time {{
  font-size: 0.78rem;
  color: {MUTED};
  padding-top: 2px;
  font-family: 'JetBrains Mono', monospace;
}}
.pf-speaker {{
  font-weight: 700;
  color: #FFFFFF;
}}
.pf-emotion {{
  color: {MUTED};
  font-size: 0.82rem;
  font-style: italic;
}}
.pf-visual {{
  font-style: italic;
  color: {MUTED};
}}
.pf-cut {{
  text-align: center;
  font-size: 0.75rem;
  color: {MUTED};
  padding: 8px 0;
  margin: 4px 18px;
  border-top: 1px dashed rgba(255, 255, 255, 0.12);
}}

/* ── Processing Step Visualizer ── */
.pf-process {{
  display: flex;
  flex-direction: column;
  gap: 10px;
  padding: 12px 0;
}}
.pf-pstep {{
  display: flex;
  align-items: center;
  gap: 14px;
  padding: 14px 18px;
  border-radius: 14px;
  background: {CARD};
  border: 1px solid {BORDER};
  font-size: 0.9rem;
  transition: all 0.2s ease;
}}
.pf-pstep.done {{
  border-color: rgba(16, 185, 129, 0.35);
  background: rgba(16, 185, 129, 0.06);
}}
.pf-pstep.active {{
  border-color: rgba(139, 92, 246, 0.5);
  background: rgba(139, 92, 246, 0.1);
  box-shadow: 0 0 24px rgba(139, 92, 246, 0.2);
}}
.pf-pstep-icon {{
  font-size: 1.15rem;
  flex-shrink: 0;
}}
.pf-pstep-label {{
  flex: 1;
  font-weight: 600;
  color: {PAPER};
}}
.pf-pstep-spinner {{
  width: 18px;
  height: 18px;
  border-radius: 50%;
  border: 2px solid rgba(139, 92, 246, 0.3);
  border-top-color: {VIOLET};
  animation: spinSlow 0.8s linear infinite;
  flex-shrink: 0;
}}

/* ── Flags ── */
.pf-flag {{
  border-left: 3px solid {VIOLET};
  background: rgba(139, 92, 246, 0.08);
  padding: 10px 14px;
  border-radius: 0 10px 10px 0;
  font-size: 0.85rem;
  margin: 8px 0;
  border-top: 1px solid rgba(139, 92, 246, 0.14);
  border-bottom: 1px solid rgba(139, 92, 246, 0.14);
  color: #DDD6FE;
}}

/* ── Score Breakdown Bars ── */
.pf-bars {{
  display: grid;
  grid-template-columns: 140px 1fr 32px;
  gap: 10px 14px;
  align-items: center;
  font-size: 0.85rem;
}}
.pf-bar {{
  height: 8px;
  border-radius: 4px;
  background: rgba(255, 255, 255, 0.08);
  overflow: hidden;
  border: 1px solid rgba(255, 255, 255, 0.05);
}}
.pf-bar > div {{
  height: 8px;
  border-radius: 4px;
  background: {GRAD};
  box-shadow: 0 0 10px rgba(139, 92, 246, 0.4);
}}
.pf-num {{
  text-align: right;
  font-family: 'JetBrains Mono', monospace;
  color: {CYAN};
  font-weight: 600;
}}
.pf-score {{
  display: flex;
  align-items: baseline;
  gap: 14px;
  margin: 18px 0 6px;
}}
.pf-score-n {{
  font-size: 2.9rem;
  font-weight: 800;
  line-height: 1;
  background: {GRAD};
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}}
.pf-score-note {{
  font-size: 0.85rem;
  color: {MUTED};
}}

/* ── Responsive rules ── */
@media (max-width: 768px) {{
  .pf-command-hero {{ padding: 26px 20px; }}
  .pf-hero-h1 {{ font-size: 1.85rem; }}
  .pf-search-mock {{ display: none; }}
}}
</style>
"""


# ── Top Navigation Bar ────────────────────────────────────────────────────────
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


# ── Hook Intelligence Card ────────────────────────────────────────────────────
def hook_card_html(p, slot=None, decision="", label="Ad"):
    j = p.get("judge", {})
    angle = p.get("judge", {}).get("angle") or "other"
    ac = angle_color(angle)
    parts = p.get("score_parts", {})
    t_stop = float(parts.get("thumb_stop", 0) or 0)
    need_cont = float(parts.get("need_to_continue", 0) or 0)
    stand = float(parts.get("standalone", 0) or 0)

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


# ── Processing Steps Indicator ────────────────────────────────────────────────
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


# ── Phone Preview (9:16 Studio Simulation) ────────────────────────────────────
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
