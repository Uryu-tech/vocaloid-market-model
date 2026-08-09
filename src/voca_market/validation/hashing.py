from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Iterable


def sha256_file(path: Path, chunk_size: int = 1024 * 1024) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(chunk_size), b""):
            digest.update(chunk)
    return digest.hexdigest()


def duplicate_groups(items: Iterable[tuple[str, Path, str]]) -> list[list[tuple[str, Path]]]:
    by_hash: dict[str, list[tuple[str, Path]]] = {}
    for song_id, path, digest in items:
        by_hash.setdefault(digest, []).append((song_id, path))
    return [group for group in by_hash.values()
            if len(group) > 1 and len({path for _, path in group}) > 1]
