from __future__ import annotations

import json
import math
import subprocess
from pathlib import Path
from typing import Optional


def _run(args: list[str], timeout: float) -> tuple[Optional[subprocess.CompletedProcess], Optional[str]]:
    try:
        return subprocess.run(args, capture_output=True, text=True, timeout=timeout,
                              check=False, shell=False), None
    except subprocess.TimeoutExpired as exc:
        stderr = exc.stderr.decode(errors="replace") if isinstance(exc.stderr, bytes) else (exc.stderr or "")
        return None, f"timed out after {timeout:g}s; stderr: {stderr.strip()}"
    except OSError as exc:
        return None, str(exc)


def inspect_audio(path: Path, timeout: float = 120.0) -> tuple[dict[str, object], list[tuple[str, str]]]:
    result: dict[str, object] = {
        "audio_container": "", "audio_codec": "", "audio_sample_rate": "",
        "audio_channels": "", "audio_duration_sec": "", "audio_stream_count": "",
        "ffprobe_status": "FAILED", "audio_decode_status": "FAILED",
    }
    issues: list[tuple[str, str]] = []
    probe, error = _run([
        "ffprobe", "-v", "error", "-show_entries",
        "format=format_name,duration:stream=codec_type,codec_name,sample_rate,channels",
        "-of", "json", str(path),
    ], timeout)
    if error:
        issues.append(("FFPROBE_FAILED", error))
        return result, issues
    assert probe is not None
    if probe.returncode != 0:
        issues.append(("FFPROBE_FAILED", f"ffprobe exited {probe.returncode}: {probe.stderr.strip()}"))
        return result, issues
    try:
        payload = json.loads(probe.stdout)
    except (json.JSONDecodeError, TypeError) as exc:
        issues.append(("FFPROBE_INVALID_JSON", f"Could not parse ffprobe JSON: {exc}"))
        return result, issues
    result["ffprobe_status"] = "OK"
    fmt = payload.get("format") or {}
    streams = [s for s in payload.get("streams", []) if s.get("codec_type") == "audio"]
    result["audio_container"] = fmt.get("format_name", "")
    result["audio_stream_count"] = len(streams)
    if not streams:
        issues.append(("NO_AUDIO_STREAM", "No audio stream was found"))
    else:
        stream = streams[0]
        codec = str(stream.get("codec_name") or "")
        result["audio_codec"] = codec
        if not codec or codec.lower() == "unknown":
            issues.append(("INVALID_AUDIO_CODEC", "Audio codec is empty or unknown"))
        try:
            sample_rate = int(stream.get("sample_rate"))
            result["audio_sample_rate"] = sample_rate
            if not 8000 <= sample_rate <= 384000:
                raise ValueError
        except (TypeError, ValueError):
            issues.append(("INVALID_SAMPLE_RATE", f"Invalid sample rate: {stream.get('sample_rate')!r}"))
        try:
            channels = int(stream.get("channels"))
            result["audio_channels"] = channels
            if not 1 <= channels <= 8:
                raise ValueError
        except (TypeError, ValueError):
            issues.append(("INVALID_CHANNELS", f"Invalid channel count: {stream.get('channels')!r}"))
    try:
        duration = float(fmt.get("duration"))
        if not math.isfinite(duration) or duration <= 0:
            raise ValueError
        result["audio_duration_sec"] = duration
    except (TypeError, ValueError):
        issues.append(("INVALID_DURATION", f"Invalid duration: {fmt.get('duration')!r}"))
    if path.suffix.lower() == ".wav" and "wav" not in str(result["audio_container"]).lower():
        issues.append(("INVALID_WAV_CONTAINER", f".wav file detected as {result['audio_container']!r}"))

    decode, error = _run(["ffmpeg", "-v", "error", "-xerror", "-i", str(path),
                          "-map", "0:a:0", "-f", "null", "-"], timeout)
    if error:
        issues.append(("AUDIO_DECODE_FAILED", error))
    elif decode is not None and decode.returncode != 0:
        issues.append(("AUDIO_DECODE_FAILED", f"ffmpeg exited {decode.returncode}: {decode.stderr.strip()}"))
    else:
        result["audio_decode_status"] = "OK"
    return result, issues
