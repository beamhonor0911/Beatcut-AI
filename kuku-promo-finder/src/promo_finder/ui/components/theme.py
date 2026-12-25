"""Design tokens, escaping helpers, and cached CSS loader for Promo.Finder UI."""
from __future__ import annotations

import html
from functools import lru_cache
from pathlib import Path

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


@lru_cache(maxsize=1)
def _load_css() -> str:
    return Path(__file__).with_name("styles.css").read_text(encoding="utf-8")


def theme_css() -> str:
    return f"<style>\n{_load_css()}</style>\n"
