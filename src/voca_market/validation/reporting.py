from __future__ import annotations

import csv
import json
import platform
import shutil
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path

from .audio import inspect_audio
from .hashing import duplicate_groups, sha256_file
from .image import inspect_jpeg
from .metadata import check_path_references, load_year, resolve_project_path
from .models import Issue, SongRecord, file_size_status


@dataclass(frozen=True)
class ValidationConfig:
    year: int
    metadata_csv: Path
    project_root: Path
    thumbnail_dir: Path
    audio_dir: Path
    report_dir: Path
    expected_count: int
    min_thumbnail_bytes: int
    min_audio_bytes: int
    command_timeout: float = 120.0


SONG_FIELDS = ["song_id", "rank", "title", "audio_path", "thumbnail_path",
               "audio_size_bytes", "audio_size_status", "audio_sha256",
               "thumbnail_size_bytes", "thumbnail_size_status", "thumbnail_sha256",
               "thumbnail_format", "thumbnail_width", "thumbnail_height", "thumbnail_decode_status",
               "audio_container", "audio_codec", "audio_sample_rate", "audio_channels",
               "audio_duration_sec", "audio_stream_count", "ffprobe_status", "audio_decode_status",
               "overall_status", "issue_codes"]
ISSUE_FIELDS = ["song_id", "rank", "title", "media_type", "path", "severity",
                "issue_code", "message"]


def _version(package: str) -> str:
    try:
        return version(package)
    except PackageNotFoundError:
        return "unavailable"


def _tool_version(command: str) -> str:
    executable = shutil.which(command)
    if not executable:
        return "unavailable"
    import subprocess
    result = subprocess.run([executable, "-version"], capture_output=True, text=True, timeout=10,
                            check=False, shell=False)
    return (result.stdout or result.stderr).splitlines()[0] if result.returncode == 0 else "unavailable"


def _write_csv(path: Path, fields: list[str], rows: list[dict[str, object]]) -> None:
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def run_validation(config: ValidationConfig) -> int:
    if config.expected_count < 1 or config.min_audio_bytes < 0 or config.min_thumbnail_bytes < 0:
        raise ValueError("expected-count must be positive and minimum byte sizes must be non-negative")
    root = config.project_root.resolve()
    metadata_csv = resolve_project_path(str(config.metadata_csv), root)
    thumbnail_dir = resolve_project_path(str(config.thumbnail_dir), root)
    audio_dir = resolve_project_path(str(config.audio_dir), root)
    report_dir = resolve_project_path(str(config.report_dir), root)
    if not metadata_csv.is_file():
        raise FileNotFoundError(f"Metadata CSV is not a regular file: {metadata_csv}")
    songs, global_issues = load_year(metadata_csv, config.year, config.expected_count, root)
    global_issues.extend(check_path_references(songs, "thumbnail", thumbnail_dir))
    global_issues.extend(check_path_references(songs, "audio", audio_dir))

    hash_items: dict[str, list[tuple[str, Path, str]]] = {"audio": [], "thumbnail": []}
    for song in songs:
        for media_type, minimum in (("audio", config.min_audio_bytes),
                                    ("thumbnail", config.min_thumbnail_bytes)):
            path = getattr(song, f"resolved_{media_type}")
            status, size = file_size_status(path, minimum)
            song.values[f"{media_type}_size_status"] = status
            song.values[f"{media_type}_size_bytes"] = "" if size is None else size
            if status != "OK":
                song.add_issue(media_type, getattr(song, f"{media_type}_path"), status,
                               f"File size status is {status} (minimum {minimum} bytes)")
            if path is None or not path.is_file():
                continue
            try:
                digest = sha256_file(path)
                song.values[f"{media_type}_sha256"] = digest
                hash_items[media_type].append((song.song_id, path, digest))
            except OSError as exc:
                song.add_issue(media_type, getattr(song, f"{media_type}_path"), "HASH_READ_FAILED", str(exc))
            if media_type == "thumbnail":
                values, found = inspect_jpeg(path)
            else:
                values, found = inspect_audio(path, config.command_timeout)
            song.values.update(values)
            for code, message in found:
                song.add_issue(media_type, getattr(song, f"{media_type}_path"), code, message)

    by_id = {song.song_id: song for song in songs}
    for media_type, items in hash_items.items():
        for group in duplicate_groups(items):
            paths = ", ".join(str(path) for _, path in group)
            for song_id, path in group:
                by_id[song_id].add_issue(media_type, str(path), "DUPLICATE_CONTENT",
                                         f"SHA-256 matches a different path: {paths}")

    song_rows: list[dict[str, object]] = []
    all_issues = global_issues[:]
    for song in songs:
        all_issues.extend(song.issues)
        row: dict[str, object] = {"song_id": song.song_id, "rank": song.rank, "title": song.title,
                                 "audio_path": song.audio_path, "thumbnail_path": song.thumbnail_path}
        row.update(song.values)
        row["overall_status"] = "FAILED" if song.issues else "OK"
        row["issue_codes"] = ";".join(sorted({issue.issue_code for issue in song.issues}))
        song_rows.append(row)
    report_dir.mkdir(parents=True, exist_ok=True)
    _write_csv(report_dir / "songs.csv", SONG_FIELDS, song_rows)
    _write_csv(report_dir / "issues.csv", ISSUE_FIELDS, [asdict(issue) for issue in all_issues])
    summary = {
        "run_at": datetime.now(timezone.utc).isoformat(),
        "status": "FAILED" if all_issues else "OK",
        "song_count": len(songs), "issue_count": len(all_issues),
        "inputs": {"metadata_csv": str(metadata_csv), "project_root": str(root),
                   "thumbnail_dir": str(thumbnail_dir), "audio_dir": str(audio_dir),
                   "report_dir": str(report_dir)},
        "settings": {"year": config.year, "expected_count": config.expected_count,
                     "min_thumbnail_bytes": config.min_thumbnail_bytes,
                     "min_audio_bytes": config.min_audio_bytes, "command_timeout": config.command_timeout},
        "metadata_csv_sha256": sha256_file(metadata_csv),
        "software": {"python": platform.python_version(), "Pillow": _version("Pillow"),
                     "ffprobe": _tool_version("ffprobe"), "ffmpeg": _tool_version("ffmpeg")},
        "issue_counts": {},
    }
    for issue in all_issues:
        summary["issue_counts"][issue.issue_code] = summary["issue_counts"].get(issue.issue_code, 0) + 1
    (report_dir / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n",
                                              encoding="utf-8")
    return 1 if all_issues else 0
