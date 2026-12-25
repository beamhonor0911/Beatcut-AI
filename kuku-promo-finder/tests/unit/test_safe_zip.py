import io
import zipfile
from pathlib import Path

import pytest

from promo_finder.ingest.safe_zip import UnsafeArchiveError, extract_safe_zip


def _make_zip(entries: list[tuple[str, bytes]]) -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for name, data in entries:
            zf.writestr(name, data)
    return buf.getvalue()


def test_rejects_zip_slip(tmp_path: Path) -> None:
    data = _make_zip([("../evil.txt", b"boom")])
    with pytest.raises(UnsafeArchiveError, match="zip-slip"):
        extract_safe_zip(data, tmp_path / "out")


def test_rejects_30mb_uncompressed_bomb(tmp_path: Path) -> None:
    bomb = b"A" * (30 * 1024 * 1024)
    data = _make_zip([("E01.txt", bomb)])
    with pytest.raises(UnsafeArchiveError, match="uncompressed limit"):
        extract_safe_zip(data, tmp_path / "out")


def test_rejects_disallowed_extension(tmp_path: Path) -> None:
    data = _make_zip([("run.exe", b"MZ")])
    with pytest.raises(UnsafeArchiveError, match="Unsupported file type"):
        extract_safe_zip(data, tmp_path / "out")


def test_extracts_valid_txt(tmp_path: Path) -> None:
    data = _make_zip([("show/E01.txt", b"hello world")])
    out = extract_safe_zip(data, tmp_path / "out")
    assert len(out) == 1
    assert out[0].read_text(encoding="utf-8") == "hello world"
