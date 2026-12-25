from __future__ import annotations

from pathlib import Path

import pytest


@pytest.fixture
def synthetic_show_dir() -> Path:
    return Path(__file__).resolve().parents[1] / "samples" / "synthetic_show"
