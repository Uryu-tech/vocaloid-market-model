from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Optional


@dataclass
class Issue:
    song_id: str = ""
    rank: str = ""
    title: str = ""
    media_type: str = "metadata"
    path: str = ""
    severity: str = "ERROR"
    issue_code: str = ""
    message: str = ""


@dataclass
class SongRecord:
    song_id: str
    rank: str
    title: str
    audio_path: str
    thumbnail_path: str
    resolved_audio: Optional[Path] = field(default=None, repr=False)
    resolved_thumbnail: Optional[Path] = field(default=None, repr=False)
    values: dict[str, Any] = field(default_factory=dict)
    issues: list[Issue] = field(default_factory=list, repr=False)

    def add_issue(self, media_type: str, path: str, code: str, message: str) -> None:
        self.issues.append(Issue(self.song_id, self.rank, self.title, media_type, path,
                                 "ERROR", code, message))


def file_size_status(path: Optional[Path], minimum_bytes: int) -> tuple[str, Optional[int]]:
    if path is None or not path.is_file():
        return "MISSING", None
    size = path.stat().st_size
    if size == 0:
        return "ZERO_BYTE", 0
    if size < minimum_bytes:
        return "TOO_SMALL", size
    return "OK", size
