from __future__ import annotations

import argparse
from pathlib import Path
from typing import Optional

from .reporting import ValidationConfig, run_validation


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Validate VOCALOID metadata and collected media")
    parser.add_argument("--year", required=True, type=int)
    parser.add_argument("--metadata-csv", required=True, type=Path)
    parser.add_argument("--project-root", required=True, type=Path)
    parser.add_argument("--thumbnail-dir", required=True, type=Path)
    parser.add_argument("--audio-dir", required=True, type=Path)
    parser.add_argument("--report-dir", required=True, type=Path)
    parser.add_argument("--expected-count", required=True, type=int)
    parser.add_argument("--min-thumbnail-bytes", required=True, type=int)
    parser.add_argument("--min-audio-bytes", required=True, type=int)
    parser.add_argument("--command-timeout", type=float, default=120.0,
                        help="ffprobe/ffmpeg timeout in seconds (default: 120)")
    return parser


def main(argv: Optional[list[str]] = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        return run_validation(ValidationConfig(**vars(args)))
    except (ValueError, OSError) as exc:
        build_parser().error(str(exc))
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
