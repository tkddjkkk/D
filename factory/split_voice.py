#!/usr/bin/env python3
"""타입캐스트 등에서 받은 '대본 전체를 한 번에 읽은' 음성 파일을 장면별 wav로 자른다.

    python3 factory/split_voice.py episodes/003-red-thread voice.mp3 [--cuts 3.66,7.15,...]

--cuts 없이 실행하면 무음 구간을 찾아 글자 수 비율에 가장 잘 맞는 자리(장면 수-1개)를 고르고
결과를 출력한다. 자른 결과는 build/sNN.wav (24kHz 모노). 잘못 잘렸으면 --cuts로 직접 지정.
"""
import argparse
import json
import re
import subprocess
from functools import lru_cache
from pathlib import Path


def silences(path, db=-40, d=0.25):
    out = subprocess.run(["ffmpeg", "-i", str(path), "-af", f"silencedetect=noise={db}dB:d={d}", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    dur = float(re.search(r"Duration: (\d+):(\d+):([\d.]+)", out).expand(r"\1 \2 \3").split()[2])
    pairs, start = [], None
    for kind, v in re.findall(r"silence_(start|end): ([\d.]+)", out):  # 순서대로 짝짓기
        if kind == "start":
            start = float(v)
        elif start is not None:
            pairs.append((start, float(v)))
            start = None
    if start is not None:
        pairs.append((start, dur))
    return pairs, dur


def auto_cuts(sil, texts, total):
    head = sil[0][1] if sil and sil[0][0] < 0.05 else 0.0
    tail = sil[-1][0] if sil and sil[-1][1] >= total - 0.05 else total
    inner = [s for s in sil if s[0] > head + 0.05 and s[1] < tail - 0.05]
    L = [len(re.sub(r"[^가-힣A-Za-z0-9]", "", t)) for t in texts]
    k_n = len(texts) - 1
    exp = [head + sum(L[:i + 1]) / sum(L) * (tail - head) for i in range(k_n)]

    @lru_cache(None)
    def f(k, j):
        if k == k_n:
            return 0.0, ()
        best = (1e18, ())
        for jj in range(j, len(inner) - (k_n - 1 - k)):
            a, b = inner[jj]
            c, rest = f(k + 1, jj + 1)
            c += ((a + b) / 2 - exp[k]) ** 2 - 2.5 * (b - a)
            if c < best[0]:
                best = (c, (jj,) + rest)
        return best

    _, pick = f(0, 0)
    return head, tail, [inner[j] for j in pick]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("episode_dir")
    ap.add_argument("audio")
    ap.add_argument("--cuts", help="쉼 구간 '시작-끝' 목록, 쉼표 구분 (예: 3.66-4.29,7.14-7.61)")
    a = ap.parse_args()
    ep_dir = Path(a.episode_dir)
    texts = [s["narration"] for s in json.loads((ep_dir / "episode.json").read_text())["scenes"]]
    sil, total = silences(a.audio)
    if a.cuts:
        gaps = [tuple(map(float, c.split("-"))) for c in a.cuts.split(",")]
        head = sil[0][1] if sil and sil[0][0] < 0.05 else 0.0
        tail = total
    else:
        head, tail, gaps = auto_cuts(sil, texts, total)
    bounds = [head] + [x for g in gaps for x in g] + [tail]
    (ep_dir / "build").mkdir(exist_ok=True)
    for i, t in enumerate(texts):
        s, e = bounds[2 * i], bounds[2 * i + 1]
        out = ep_dir / "build" / f"s{i + 1:02}.wav"
        trim = "silenceremove=start_periods=1:start_threshold=-45dB"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", a.audio, "-ss", f"{max(0, s - 0.12):.3f}", "-to", f"{e + 0.08:.3f}",
                        "-af", f"areverse,{trim},areverse,afade=t=in:d=0.03", "-ar", "24000", "-ac", "1", str(out)], check=True)
        print(f"s{i + 1:02} {s:6.2f}–{e:6.2f}  {t}")


if __name__ == "__main__":
    main()
