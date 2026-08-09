from __future__ import annotations

import csv
from pathlib import Path

from .models import Issue, SongRecord

REQUIRED_COLUMNS = {"year", "song_id", "rank", "title", "audio_path", "thumbnail_path"}


def resolve_project_path(raw_path: str, project_root: Path) -> Path:
    candidate = Path(raw_path)
    if candidate.is_absolute():
        raise ValueError("absolute paths are not allowed")
    root = project_root.resolve()
    resolved = (root / candidate).resolve()
    try:
        resolved.relative_to(root)
    except ValueError as exc:
        raise ValueError("path resolves outside project-root") from exc
    return resolved


def load_year(csv_path: Path, year: int, expected_count: int, project_root: Path
              ) -> tuple[list[SongRecord], list[Issue]]:
    issues: list[Issue] = []
    with csv_path.open(newline="", encoding="utf-8-sig") as stream:
        reader = csv.DictReader(stream)
        columns = set(reader.fieldnames or [])
        missing = sorted(REQUIRED_COLUMNS - columns)
        if missing:
            issues.append(Issue(issue_code="MISSING_REQUIRED_COLUMNS",
                                message=f"Missing required columns: {', '.join(missing)}"))
            return [], issues
        rows = [row for row in reader if str(row.get("year", "")).strip() == str(year)]
    if len(rows) != expected_count:
        issues.append(Issue(issue_code="UNEXPECTED_ROW_COUNT",
                            message=f"Expected {expected_count} rows for {year}, found {len(rows)}"))

    songs: list[SongRecord] = []
    for row in rows:
        song = SongRecord(str(row.get("song_id", "")).strip(), str(row.get("rank", "")).strip(),
                          str(row.get("title", "")), str(row.get("audio_path", "")).strip(),
                          str(row.get("thumbnail_path", "")).strip())
        for media_type, attr in (("audio", "audio_path"), ("thumbnail", "thumbnail_path")):
            raw = getattr(song, attr)
            if not raw:
                song.add_issue(media_type, raw, "EMPTY_MEDIA_PATH", f"{attr} is empty")
                continue
            try:
                resolved = resolve_project_path(raw, project_root)
                setattr(song, f"resolved_{media_type}", resolved)
            except ValueError as exc:
                song.add_issue(media_type, raw, "UNSAFE_MEDIA_PATH", str(exc))
        songs.append(song)

    for field in ("song_id", "rank"):
        seen: dict[str, list[SongRecord]] = {}
        for song in songs:
            seen.setdefault(getattr(song, field), []).append(song)
        for value, duplicates in seen.items():
            if value and len(duplicates) > 1:
                for song in duplicates:
                    song.add_issue("metadata", "", f"DUPLICATE_{field.upper()}",
                                   f"{field} {value!r} occurs more than once")
    parsed_ranks: set[int] = set()
    invalid_rank = False
    for song in songs:
        try:
            parsed_ranks.add(int(song.rank))
        except ValueError:
            invalid_rank = True
            song.add_issue("metadata", "", "INVALID_RANK", f"Rank is not an integer: {song.rank!r}")
    expected_ranks = set(range(1, expected_count + 1))
    if not invalid_rank and parsed_ranks != expected_ranks:
        issues.append(Issue(issue_code="INCOMPLETE_RANK_SEQUENCE",
                            message=f"Ranks must contain every integer from 1 through {expected_count}"))
    return songs, issues


def check_path_references(songs: list[SongRecord], media_type: str, directory: Path
                          ) -> list[Issue]:
    issues: list[Issue] = []
    attr = f"resolved_{media_type}"
    references: dict[Path, list[SongRecord]] = {}
    for song in songs:
        path = getattr(song, attr)
        if path is not None:
            references.setdefault(path, []).append(song)
    for path, users in references.items():
        if len(users) > 1:
            for song in users:
                song.add_issue(media_type, getattr(song, f"{media_type}_path"),
                               "DUPLICATE_PATH_REFERENCE", "The same file is referenced by multiple songs")
    if not directory.is_dir():
        issues.append(Issue(media_type=media_type, path=str(directory), issue_code="MEDIA_DIR_MISSING",
                            message="Media directory does not exist or is not a directory"))
        return issues
    actual = {path.resolve() for path in directory.iterdir() if path.is_file()}
    for path in sorted(actual - set(references), key=str):
        issues.append(Issue(media_type=media_type, path=str(path), issue_code="UNREFERENCED_FILE",
                            message="File in media directory is not referenced by the CSV"))
    return issues
