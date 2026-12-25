import pytest
from streamlit.testing.v1 import AppTest

from promo_finder.config import get_settings


def test_auth_gate_blocks_then_admits(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("APP_PASSWORD", "test-secret-pw")
    get_settings.cache_clear()

    def _app() -> None:
        import streamlit as st

        from promo_finder.ui.auth import require_password

        require_password()
        st.success("UNLOCKED")

    at = AppTest.from_function(_app).run()
    assert len(at.success) == 0
    assert len(at.text_input) == 1

    at.text_input[0].input("test-secret-pw")
    at.button[0].click().run()
    assert any(s.value == "UNLOCKED" for s in at.success)
    get_settings.cache_clear()
