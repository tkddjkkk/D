#!/usr/bin/env python3
"""일레븐랩스 목소리 고르기: 목록 보기 + 후보별 샘플 만들기.

    python3 factory/eleven_voices.py list
    python3 factory/eleven_voices.py sample <voice_id> [<voice_id> ...]   # → factory/voice-samples/<이름>.mp3
"""
import json
import sys
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import make  # noqa: E402

TEXT = "조별과제 시간. 네 명이 한 팀이 됐습니다. 이러한 현상을, 사회적 태만이라고 해요."


def api(path):
    req = urllib.request.Request("https://api.elevenlabs.io" + path, headers={"xi-api-key": "x"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)


if __name__ == "__main__":
    if sys.argv[1] == "list":
        for v in api("/v1/voices")["voices"]:
            labels = v.get("labels", {})
            print(v["voice_id"], v["name"], labels.get("gender", ""), labels.get("age", ""), labels.get("accent", ""), labels.get("description", ""))
    else:
        out = Path(__file__).resolve().parent / "voice-samples"
        out.mkdir(exist_ok=True)
        for vid in sys.argv[2:]:
            make.ELEVEN_VOICE_ID = vid
            raw = out / f"{vid}.wav"
            make.gen_tts_eleven(TEXT, raw)
            import subprocess
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(raw), str(raw.with_suffix(".mp3"))], check=True)
            raw.unlink()
            print("✓", raw.with_suffix(".mp3"))
