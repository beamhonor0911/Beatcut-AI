"""Safe ZIP extraction guarding against zip-slip, symlinks, zip bombs, and bad types."""

from __future__ import annotations

import io
import stat
import zipfile
from pathlib import Path

from promo_finder.config import ALLOWED_UPLOAD_EXTENSIONS


class UnsafeArchiveError(ValueError):
    """Raised when an uploaded archive violates security or size limits."""


def _is_symlink(info: zipfile.ZipInfo) -> bool:
    mode = (info.external_attr >> 16) & 0xFFFF
    return stat.S_ISLNK(mode)


def extract_safe_zip(
    data: bytes | Path,
    dest_dir: Path,
    *,
    max_entries: int = 200,
    max_uncompressed_bytes: int = 25 * 1024 * 1024,
    allowed_extensions: frozenset[str] = ALLOWED_UPLOAD_EXTENSIONS,
    max_episode_chars: int = 40_000,
) -> list[Path]:
    """Validate and extract only safe allowed text files into ``dest_dir``."""
    dest = dest_dir.resolve()
    dest.mkdir(parents=True, exist_ok=True)
    source: io.BytesIO | Path = io.BytesIO(data) if isinstance(data, bytes) else data

    try:
        zf = zipfile.ZipFile(source, "r")
    except zipfile.BadZipFile as exc:
        raise UnsafeArchiveError("Uploaded file is not a valid ZIP archive.") from exc

    extracted: list[Path] = []
    total_bytes = 0

    with zf:
        infos = zf.infolist()
        if len(infos) > max_entries:
            raise UnsafeArchiveError(f"Archive has too many entries ({len(infos)} > {max_entries}).")

        for info in infos:
            if info.is_dir():
                continue
            if _is_symlink(info):
                raise UnsafeArchiveError(f"Archive contains a symlink entry: {info.filename}")

            name = info.filename
            if name.startswith(("/", "\\")) or ".." in Path(name).parts:
                raise UnsafeArchiveError(f"Archive contains an unsafe path (zip-slip): {name}")

            target = (dest / name).resolve()
            try:
                target.relative_to(dest)
            except ValueError as exc:
                raise UnsafeArchiveError(f"Archive entry escapes target directory: {name}") from exc

            suffix = target.suffix.lower()
            if suffix not in allowed_extensions:
                raise UnsafeArchiveError(
                    f"Unsupported file type '{suffix or name}' in archive. "
                    f"Allowed: {', '.join(sorted(allowed_extensions))}."
                )

            if total_bytes + info.file_size > max_uncompressed_bytes:
                raise UnsafeArchiveError(
                    f"Archive exceeds uncompressed limit ({max_uncompressed_bytes} bytes)."
                )

            target.parent.mkdir(parents=True, exist_ok=True)
            chunk_sum = 0
            with zf.open(info, "r") as src_f, target.open("wb") as out_f:
                while True:
                    chunk = src_f.read(65536)
                    if not chunk:
                        break
                    chunk_sum += len(chunk)
                    total_bytes += len(chunk)
                    if total_bytes > max_uncompressed_bytes:
                        raise UnsafeArchiveError(
                            f"Archive exceeds uncompressed limit ({max_uncompressed_bytes} bytes)."
                        )
                    out_f.write(chunk)

            if suffix in {".txt", ".md"} and chunk_sum > max_episode_chars * 4:
                text = target.read_text(encoding="utf-8", errors="replace")[:max_episode_chars]
                target.write_text(text, encoding="utf-8")
            elif suffix in {".txt", ".md"}:
                text = target.read_text(encoding="utf-8", errors="replace")
                if len(text) > max_episode_chars:
                    target.write_text(text[:max_episode_chars], encoding="utf-8")

            extracted.append(target)

    return extracted
