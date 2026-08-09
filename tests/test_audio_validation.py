import json
import subprocess

from voca_market.validation.audio import inspect_audio


def test_probe_fields_and_decode_are_checked(monkeypatch, tmp_path):
    path = tmp_path / "sound.wav"
    path.write_bytes(b"RIFF")
    payload = {"format": {"format_name": "wav", "duration": "1.25"}, "streams": [
        {"codec_type": "audio", "codec_name": "pcm_s16le", "sample_rate": "44100", "channels": 2}
    ]}
    calls = []

    def fake_run(args, **kwargs):
        calls.append((args, kwargs))
        return subprocess.CompletedProcess(args, 0, json.dumps(payload) if args[0] == "ffprobe" else "", "")

    monkeypatch.setattr(subprocess, "run", fake_run)
    values, issues = inspect_audio(path)
    assert issues == []
    assert values["audio_duration_sec"] == 1.25
    assert calls[0][1]["shell"] is False and calls[1][1]["shell"] is False
    assert calls[1][0][-3:] == ["-f", "null", "-"]


def test_bad_probe_values_do_not_prevent_decode_check(monkeypatch, tmp_path):
    path = tmp_path / "sound.wav"
    path.write_bytes(b"x")
    payload = {"format": {"format_name": "mp3", "duration": "nan"}, "streams": [
        {"codec_type": "audio", "codec_name": "unknown", "sample_rate": "7", "channels": 9}
    ]}
    monkeypatch.setattr(subprocess, "run", lambda args, **kwargs:
                        subprocess.CompletedProcess(args, 0, json.dumps(payload), ""))
    _, issues = inspect_audio(path)
    codes = {code for code, _ in issues}
    assert {"INVALID_AUDIO_CODEC", "INVALID_SAMPLE_RATE", "INVALID_CHANNELS",
            "INVALID_DURATION", "INVALID_WAV_CONTAINER"} <= codes
