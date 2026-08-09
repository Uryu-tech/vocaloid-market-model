import csv
from pathlib import Path

import pytest

from voca_market.validation.metadata import load_year, resolve_project_path
from voca_market.validation.models import file_size_status


def write_metadata(path: Path, rows: list[dict[str, str]]) -> None:
    fields = ["year", "song_id", "rank", "title", "audio_path", "thumbnail_path"]
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fields)
        writer.writeheader()
        writer.writerows(rows)


def test_paths_are_csv_values_and_cannot_escape_project(tmp_path):
    assert resolve_project_path("media/空 白.wav", tmp_path) == tmp_path / "media/空 白.wav"
    with pytest.raises(ValueError):
        resolve_project_path("../outside.wav", tmp_path)
    with pytest.raises(ValueError):
        resolve_project_path(str(tmp_path / "absolute.wav"), tmp_path)


def test_metadata_uniqueness_and_rank_sequence(tmp_path):
    csv_path = tmp_path / "metadata.csv"
    write_metadata(csv_path, [
        {"year": "2007", "song_id": "1", "rank": "1", "title": "a",
         "audio_path": "a.wav", "thumbnail_path": "a.jpg"},
        {"year": "2007", "song_id": "1", "rank": "3", "title": "b",
         "audio_path": "b.wav", "thumbnail_path": "b.jpg"},
    ])
    songs, issues = load_year(csv_path, 2007, 2, tmp_path)
    assert "DUPLICATE_SONG_ID" in {i.issue_code for s in songs for i in s.issues}
    assert "INCOMPLETE_RANK_SEQUENCE" in {i.issue_code for i in issues}


@pytest.mark.parametrize(("size", "expected"), [(0, "ZERO_BYTE"), (9, "TOO_SMALL"), (10, "OK")])
def test_file_size_boundary(tmp_path, size, expected):
    path = tmp_path / "file"
    path.write_bytes(b"x" * size)
    assert file_size_status(path, 10)[0] == expected
