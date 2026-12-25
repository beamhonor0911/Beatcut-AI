"""Constant-time password gate with exponential backoff for shared demo credentials."""

from __future__ import annotations

import hmac
import time

import streamlit as st

from promo_finder.config import get_settings


def require_password(*, allow_byok: bool = True) -> None:
    """Block access until valid APP_PASSWORD is entered (unless visitor uses own API key)."""
    if st.session_state.get("auth_ok"):
        return
    if allow_byok and st.session_state.get("using_byok"):
        return

    expected = get_settings().app_password.get_secret_value()
    with st.form("login"):
        pw = st.text_input("Demo password", type="password")
        ok = st.form_submit_button("Enter")
    if ok:
        if expected and hmac.compare_digest(pw.encode("utf-8"), expected.encode("utf-8")):
            st.session_state["auth_ok"] = True
            st.session_state["auth_fails"] = 0
            st.rerun()
        fails = int(st.session_state.get("auth_fails", 0)) + 1
        st.session_state["auth_fails"] = fails
        time.sleep(min(2**fails, 8))
        st.error("Wrong password.")
    st.stop()
