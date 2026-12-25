"""
Step 1 of the pipeline: parse screenplay .txt files into structured beats.

No AI here. The screenplay format is regular, so plain code is faster,
free, and never invents anything. Every later step refers to beats by
their ID (e.g. "E07-B034"), and only this module knows the real timestamps.
"""

import re
from dataclasses import dataclass, field
from pathlib import Path

TIME_RE = re.compile(r"Start:\s*\(([\d:.]+)\)\s*\|\s*End:\s*\(([\d:.]+)\)", re.I)
LABEL_RE = re.compile(r"^\*\*(.+?):\*\*\s*$")
EP_NUM_RE = re.compile(r"EPISODE NUMBER:\s*Episode\s*(\d+)", re.I)


def to_seconds(ts: str) -> float:
    """'01:47.40' -> 107.4  (also handles h:mm:ss.ss)."""
    parts = [float(p) for p in ts.strip().split(":")]
    secs = 0.0
    for p in parts:
        secs = secs * 60 + p
    return round(secs, 2)


def fmt(secs: float) -> str:
    """107.4 -> '01:47.40' (same style as the screenplays)."""
    m, s = divmod(secs, 60)
    return f"{int(m):02d}:{s:05.2f}"


@dataclass
class Beat:
    id: str  # "E07-B034"
    episode: int
    index: int
    kind: str  # CAMERA | ACTION | SOUND | DIALOGUE
    start: float
    end: float
    text: str
    speaker: str = ""
    emotion: str = ""
    scene: int = 0


@dataclass
class Episode:
    number: int
    logline: str
    continuity: str
    beats: list = field(default_factory=list)
    file: str = ""

    @property
    def duration(self) -> float:
        return max((b.end for b in self.beats), default=0.0)


def _classify(label: str):
    """'MATRIARCH (Cold, Commanding)' -> ('DIALOGUE', 'MATRIARCH', 'Cold, Commanding')."""
    m = re.match(r"^(.*?)\s*(?:\((.*)\))?\s*$", label.strip())
    name = (m.group(1) or "").strip().upper()
    emotion = (m.group(2) or "").strip()
    if name == "CAMERA":
        return "CAMERA", "", ""
    if name == "ACTION":
        return "ACTION", "", ""
    if name in ("SOUND FX", "SOUND", "SFX", "MUSIC"):
        return "SOUND", "", ""
    return "DIALOGUE", name, emotion


def parse_episode(path: Path) -> Episode:
    text = path.read_text(encoding="utf-8", errors="replace")
    lines = text.splitlines()

    ep_match = EP_NUM_RE.search(text)
    ep_num = int(ep_match.group(1)) if ep_match else int(re.search(r"(\d+)", path.name).group(1))
    logline = re.search(r"EPISODE LOGLINE:\s*(.*)", text, re.I)
    continuity = re.search(r"CONTINUITY NOTES:\s*(.*)", text, re.I)
    ep = Episode(
        ep_num,
        logline.group(1).strip() if logline else "",
        continuity.group(1).strip() if continuity else "",
        file=path.name,
    )

    scene = 0
    i = 0
    while i < len(lines):
        line = lines[i].strip()
        if re.match(r"^SCENE\s+\d+", line, re.I):
            scene = int(re.findall(r"\d+", line)[0])
        label = LABEL_RE.match(line)
        if label and i + 1 < len(lines):
            t = TIME_RE.search(lines[i + 1])
            if t:
                kind, speaker, emotion = _classify(label.group(1))
                # body = following lines until a blank line or the next label
                body, j = [], i + 2
                while j < len(lines) and lines[j].strip() and not LABEL_RE.match(lines[j].strip()):
                    body.append(lines[j].strip())
                    j += 1
                idx = len(ep.beats) + 1
                ep.beats.append(
                    Beat(
                        id=f"E{ep_num:02d}-B{idx:03d}",
                        episode=ep_num,
                        index=idx,
                        kind=kind,
                        start=to_seconds(t.group(1)),
                        end=to_seconds(t.group(2)),
                        text=" ".join(body).strip().strip('"'),
                        speaker=speaker,
                        emotion=emotion,
                        scene=scene,
                    )
                )
                i = j
                continue
        i += 1
    return ep


def find_episode_folder(folder) -> Path:
    """The folder itself, or the sub-folder (any depth) holding the most .txt files."""
    folder = Path(folder)
    if not folder.exists():
        raise FileNotFoundError(f"Input folder not found: {folder.resolve()}")
    dirs = {f.parent for f in folder.rglob("*.txt")}
    if not dirs:
        raise FileNotFoundError(f"No .txt episode files found in {folder.resolve()} (or its sub-folders)")
    return max(dirs, key=lambda d: len(list(d.glob("*.txt"))))


def parse_show(folder) -> list:
    """Parse every episode .txt (searching sub-folders too), sorted by episode number."""
    folder = find_episode_folder(folder)
    eps = [parse_episode(p) for p in folder.glob("*.txt")]
    eps = [e for e in eps if e.beats]
    if not eps:
        raise ValueError(f"Found .txt files in {folder} but none looked like a screenplay (no timed beats)")
    return sorted(eps, key=lambda e: e.number)


def beat_lookup(episodes) -> dict:
    return {b.id: b for e in episodes for b in e.beats}


def compact_transcript(ep: Episode, include_camera=True, beats=None) -> str:
    """One beat per line, with ID and time, for LLM prompts. Keeps tokens low."""
    out = []
    for b in beats if beats is not None else ep.beats:
        if b.kind == "CAMERA" and not include_camera:
            continue
        t = f"[{fmt(b.start)}-{fmt(b.end)}]"
        if b.kind == "DIALOGUE":
            emo = f" ({b.emotion})" if b.emotion else ""
            out.append(f'{b.id} {t} {b.speaker}{emo}: "{b.text}"')
        else:
            out.append(f"{b.id} {t} {b.kind}: {b.text}")
    return "\n".join(out)


if __name__ == "__main__":
    import sys

    eps = parse_show(sys.argv[1])
    for e in eps:
        kinds = {}
        for b in e.beats:
            kinds[b.kind] = kinds.get(b.kind, 0) + 1
        print(f"Ep {e.number:02d}: {len(e.beats):3d} beats, {fmt(e.duration)}  {kinds}")
