"""Typed Streamlit session-state wrapper."""

from __future__ import annotations

from dataclasses import dataclass, field

import streamlit as st

from promo_finder.domain.models import RunResult

_STATE_KEY = "_promo_finder_app_state"


@dataclass
class AppState:
    auth_ok: bool = False
    auth_fails: int = 0
    using_byok: bool = False
    current_run_id: str | None = None
    runs: dict[str, RunResult] = field(default_factory=dict)
    decisions: dict[str, str] = field(default_factory=dict)

    def reset_current_run(self) -> None:
        if self.current_run_id and self.current_run_id in self.runs:
            del self.runs[self.current_run_id]
        self.current_run_id = None
        self.decisions.clear()


def get_state() -> AppState:
    if _STATE_KEY not in st.session_state:
        st.session_state[_STATE_KEY] = AppState()
    return st.session_state[_STATE_KEY]  # type: ignore[no-any-return]
