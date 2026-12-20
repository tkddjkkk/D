#!/usr/bin/env python3
"""숏폼 공장: episode.json 하나로 세로 쇼츠(mp4) + 자막(srt) + 업로드 정보를 만든다.

사용법:
    python3 factory/make.py episodes/001-franklin            # 미리보기 (API 키 없으면 임시 그림/무음)
    python3 factory/make.py episodes/001-franklin --regen    # 이미지·음성을 다시 생성

API 키 (선택):
    GEMINI_API_KEY  있으면 Gemini로 장면 이미지와 TTS 음성을 생성한다.
    모델 이름은 IMAGE_MODEL, TTS_MODEL, TTS_VOICE 환경변수로 바꿀 수 있다.
"""
import argparse
import base64
import json
import os
import subprocess
import sys
import urllib.error
import urllib.request
import wave
from pathlib import Path

from PIL import Image, ImageColor, ImageDraw, ImageFilter, ImageFont

import anim
import stickers as stk

ROOT = Path(__file__).resolve().parent
FONT_BOLD = str(ROOT / "assets/fonts/NotoSansKR-Black.ttf")  # 자모 사이 간격이 넓어 테두리가 깔끔함 (Black Han Sans는 획이 붙어 테두리가 뭉개짐)
FONT_HAND = str(ROOT / "assets/fonts/NanumPenScript-Regular.ttf")
W, H, FPS = 1080, 1920, 30
BLENDER_PY = Path(os.environ.get("BLENDER_PY", "/home/user/.venv-blender/bin/python"))
SAMPLE_RATE = 24000

GEMINI_KEY = os.environ.get("GEMINI_API_KEY", "")
IMAGE_MODEL = os.environ.get("IMAGE_MODEL", "gemini-3.1-flash-image")
TTS_MODEL = os.environ.get("TTS_MODEL", "gemini-3.1-flash-tts-preview")
TTS_VOICE = os.environ.get("TTS_VOICE", "Charon")
TTS_SPEED = os.environ.get("TTS_SPEED", "1.1")
# 최신 TTS 모델은 말투 지시문까지 소리 내어 읽어서 비워 둔다 (필요하면 환경변수로)
TTS_STYLE = os.environ.get("TTS_STYLE", "")


# ---------------------------------------------------------------- Gemini API
def gemini(model, body):
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    req = urllib.request.Request(
        url,
        data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json", "x-goog-api-key": GEMINI_KEY},
    )
    for attempt in range(6):
        try:
            with urllib.request.urlopen(req, timeout=180) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            body = e.read().decode(errors="ignore")
            # 분당 한도는 기다리면 풀리고, 한도 0(요금제에 없음)은 기다려도 안 풀림
            if e.code != 429 or "limit: 0" in body or "per day" in body or attempt == 5:
                raise urllib.error.HTTPError(e.url, e.code, body[:300], e.headers, None)
            wait = 20 * (attempt + 1)
            print(f"    (요청 한도 → {wait}초 기다렸다 다시 시도)")
            import time; time.sleep(wait)


def inline_parts(resp):
    for cand in resp.get("candidates", []):
        for part in cand.get("content", {}).get("parts", []):
            if "inlineData" in part:
                yield part["inlineData"]


def gen_image(prompt, out, ref=None):
    parts = [{"text": prompt}]
    if ref and ref.exists():
        parts.insert(0, {"inlineData": {"mimeType": "image/png", "data": base64.b64encode(ref.read_bytes()).decode()}})
        parts.insert(1, {"text": "Keep the characters exactly consistent with this reference image."})
    resp = gemini(IMAGE_MODEL, {
        "contents": [{"parts": parts}],
        "generationConfig": {"responseModalities": ["IMAGE"], "imageConfig": {"aspectRatio": "9:16"}},
    })
    for data in inline_parts(resp):
        out.write_bytes(base64.b64decode(data["data"]))
        return
    raise RuntimeError(f"이미지가 오지 않았어요: {json.dumps(resp)[:300]}")


TTS_PROVIDER = os.environ.get("TTS_PROVIDER", "elevenlabs" if os.environ.get("ELEVEN_VOICE_ID") else "gemini")
ELEVEN_VOICE_ID = os.environ.get("ELEVEN_VOICE_ID", "")
ELEVEN_MODEL = os.environ.get("ELEVEN_MODEL", "eleven_multilingual_v2")


def gen_tts_eleven(text, raw):
    """일레븐랩스 TTS → 24kHz PCM wav. 키는 프록시가 xi-api-key 헤더로 넣어준다."""
    url = f"https://api.elevenlabs.io/v1/text-to-speech/{ELEVEN_VOICE_ID}?output_format=pcm_24000"
    body = {"text": text, "model_id": ELEVEN_MODEL,
            "voice_settings": {"stability": 0.55, "similarity_boost": 0.75, "style": 0.15}}
    req = urllib.request.Request(url, data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json", "xi-api-key": "x"})
    with urllib.request.urlopen(req, timeout=120) as r:
        write_wav(raw, r.read())


def gen_tts(text, out):
    if TTS_PROVIDER == "elevenlabs":
        raw = out.with_suffix(".raw.wav")
        gen_tts_eleven(text, raw)
        trim = "silenceremove=start_periods=1:start_threshold=-45dB"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(raw), "-af",
                        f"{trim},areverse,{trim},areverse", "-ar", str(SAMPLE_RATE), "-ac", "1", str(out)], check=True)
        raw.unlink()
        return
    resp = gemini(TTS_MODEL, {
        "contents": [{"parts": [{"text": TTS_STYLE + text}]}],
        "generationConfig": {
            "responseModalities": ["AUDIO"],
            "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": TTS_VOICE}}},
        },
    })
    for data in inline_parts(resp):
        raw = out.with_suffix(".raw.wav")
        write_wav(raw, base64.b64decode(data["data"]))
        # 앞뒤 무음 제거 + 살짝 빠르게
        trim = "silenceremove=start_periods=1:start_threshold=-45dB"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(raw), "-af",
                        f"{trim},areverse,{trim},areverse,atempo={TTS_SPEED}", "-ar", str(SAMPLE_RATE), "-ac", "1", str(out)], check=True)
        raw.unlink()
        cuts = 0
        while trim_noise_tail(out) and cuts < 5:  # 잡음이 여러 번 붙어 있을 수 있음
            cuts += 1
        if cuts:
            print(f"    (끝 잡음 {cuts}개 제거)")
        return
    raise RuntimeError(f"음성이 오지 않았어요: {json.dumps(resp)[:300]}")


def trim_noise_tail(path, win=0.01):
    """TTS가 끝에 붙이는 '치익' 잡음(무음 뒤에 오는 짧고 아주 큰 소리)을 잘라낸다."""
    import array
    with wave.open(str(path)) as w:
        rate, data = w.getframerate(), array.array("h", w.readframes(w.getnframes()))
    n = int(rate * win)
    rms = [(sum(x * x for x in data[k:k + n]) / n) ** 0.5 for k in range(0, len(data) - n + 1, n)]
    k = len(rms) - 1
    while k >= 0 and len(rms) - 1 - k < 5 and rms[k] < 3000:   # 잡음 뒤 짧은 꼬리
        k -= 1
    end = k
    while k >= 0 and rms[k] > 8000:   # 끝에서부터 아주 큰 구간
        k -= 1
    loud = end - k
    quiet = 0
    while k >= 0 and rms[k] < 300:    # 그 앞의 무음
        k -= 1
        quiet += 1
    if 0 < loud <= 30 and (quiet >= 2 or len(rms) - 1 - k <= 40):
        cut = (k + 1) * n
        with wave.open(str(path), "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate)
            w.writeframes(data[:cut].tobytes())
        return True
    return False


def write_wav(path, pcm):
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SAMPLE_RATE)
        w.writeframes(pcm)


def wav_seconds(path):
    with wave.open(str(path)) as w:
        return w.getnframes() / w.getframerate()


# ---------------------------------------------------------------- drawing
def font(path, size):
    return ImageFont.truetype(path, size)


def draw_centered(draw, text, y, fnt, fill, stroke, stroke_fill=(20, 20, 20), spacing=12, max_w=W - 120):
    """여러 줄 텍스트를 가운데 정렬로 그린다. 너무 길면 글자 크기를 줄인다."""
    text = text.replace("…", "...")  # Black Han Sans에 말줄임표 글자가 없음
    size = fnt.size
    while True:
        lines = text.split("\n")
        widths = [draw.textlength(l, font=fnt) for l in lines]
        if max(widths) <= max_w or size < 30:
            break
        size -= 4
        fnt = font(fnt.path, size)
    line_h = fnt.size + spacing
    for i, line in enumerate(lines):
        x = (W - widths[i]) / 2
        outlined_text(draw._image, (x, y + i * line_h), line, fnt, fill, stroke, stroke_fill)
    return y + len(lines) * line_h


def _paint(im, color, mask):
    color = ImageColor.getrgb(color) if isinstance(color, str) else tuple(color)
    if im.mode == "RGBA":
        layer = Image.new("RGBA", im.size, color[:3] + (255,))
        layer.putalpha(mask)
        im.alpha_composite(layer)
    else:
        im.paste(color[:3], mask=mask)


def outlined_text(im, xy, text, fnt, fill, stroke, stroke_fill):
    """테두리 글자. FreeType 테두리(stroke_width)는 획이 겹친 글자에서 'ㅇ' 같은 부분의 테두리를 빠뜨리거나
    안쪽에 선을 그어서, 글자 모양 마스크를 직접 부풀려(팽창) 테두리를 만든다. 모든 글자에 똑같이 둘러진다."""
    m = Image.new("L", im.size, 0)
    ImageDraw.Draw(m).text(xy, text, font=fnt, fill=255)
    if stroke:
        box = m.getbbox()
        if box:
            pad = stroke + 3
            x0, y0 = max(0, box[0] - pad), max(0, box[1] - pad)
            x1, y1 = min(im.size[0], box[2] + pad), min(im.size[1], box[3] + pad)
            crop = m.crop((x0, y0, x1, y1))
            # 둥근 팽창: 3x3 최대값 필터를 stroke번 반복(모서리 깎기 위해 마지막에 살짝 블러)
            dil = crop
            for _ in range(stroke):
                dil = dil.filter(ImageFilter.MaxFilter(3))
            dil = dil.filter(ImageFilter.GaussianBlur(0.8))
            sm = Image.new("L", im.size, 0)
            sm.paste(dil, (x0, y0))
            _paint(im, stroke_fill, sm)
    _paint(im, fill, m)


def overlay(ep, subtitle):
    """제목(상단 고정) + 시리즈 라벨 + 장면 자막을 투명 PNG 한 장으로."""
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    # 위쪽 가독성용 그라데이션
    grad = Image.new("L", (1, 560))
    for yy in range(560):
        grad.putpixel((0, yy), int(150 * (1 - yy / 560)))
    shade = Image.new("RGBA", (W, 560), (0, 0, 0, 255))
    shade.putalpha(grad.resize((W, 560)))
    img.alpha_composite(shade)
    # 글자: 얇은 테두리 + 부드러운 그림자 (두꺼운 테두리는 ㅇ·ㅁ 속 빈 공간을 메워 글자가 뭉개짐)
    texts = [(ep["title_top"], 150, FONT_BOLD, 88, "white", (20, 20, 20)),
             (ep["series_label"], None, FONT_HAND, 84, (255, 205, 60), (60, 40, 0))]
    if subtitle:
        n = subtitle.count("\n") + 1
        texts.append((subtitle, int(H * ep.get("subtitle_y", 0.70)) - (n - 1) * 50, FONT_BOLD, 80, "white", (20, 20, 20)))
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd, d = ImageDraw.Draw(shadow), ImageDraw.Draw(img)
    y_after = 150
    pos = []
    for text, y, fp, size, fill, edge in texts:
        y = y_after + 10 if y is None else y
        pos.append(y)
        y_end = draw_centered(sd, text, y + 6, font(fp, size), (0, 0, 0, 200), 7, (0, 0, 0, 200))
        if y == 150:
            y_after = y_end
    img.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(9)))
    for (text, _, fp, size, fill, edge), y in zip(texts, pos):
        draw_centered(d, text, y, font(fp, size), fill, 3, edge)
    return img


def card_image(ep):
    c = ep["card"]
    img = Image.new("RGB", (W, H), (24, 28, 38))
    d = ImageDraw.Draw(img)
    # 카드
    x0, y0, x1, y1 = 110, 560, W - 110, 1360
    d.rounded_rectangle((x0 + 12, y0 + 16, x1 + 12, y1 + 16), 48, fill=(10, 12, 18))
    d.rounded_rectangle((x0, y0, x1, y1), 48, fill=(250, 246, 236))
    d.rounded_rectangle((x0, y0, x1, y0 + 150), 48, fill=(255, 205, 60))
    d.rectangle((x0, y0 + 100, x1, y0 + 150), fill=(255, 205, 60))
    draw_centered(d, ep["series_label"], y0 + 30, font(FONT_HAND, 92), (60, 40, 0), 0)
    y = draw_centered(d, c["term_ko"], y0 + 230, font(FONT_BOLD, 104), (25, 25, 35), 0, max_w=x1 - x0 - 80)
    y = draw_centered(d, c["term_en"], y + 10, font(FONT_BOLD, 54), (120, 110, 95), 0, max_w=x1 - x0 - 80)
    d.line((x0 + 120, y + 40, x1 - 120, y + 40), fill=(220, 210, 190), width=4)
    y = draw_centered(d, c["summary"], y + 90, font(FONT_BOLD, 56), (60, 60, 70), 0, spacing=20, max_w=x1 - x0 - 80)
    draw_centered(d, c["source"], y1 - 110, font(FONT_BOLD, 38), (150, 140, 125), 0)
    draw_centered(d, "저장해두고 모아보기", 1480, font(FONT_HAND, 90), "white", 0)
    return img


def camera_move(i, frames, dur, move=None):
    """장면마다 다른 카메라 움직임(줌인/오른쪽 이동/줌아웃/왼쪽 이동)을 부드럽게(가속·감속) 준다.
    움직임 속도는 장면 길이와 상관없이 비슷하게 유지해서, 긴 장면도 멈춰 보이지 않게 한다."""
    move = move or ["in", "right", "out", "left", "in_up"][(i - 1) % 5]
    e = f"(1-cos(PI*on/{frames}))/2"                     # 0→1 부드럽게
    amt = min(0.22, 0.035 * dur + 0.04)                  # 줌 양 (초당 약 3.5%)
    base = 1.12                                           # 좌우 이동용 여유
    cx, cy = "iw/2-(iw/zoom/2)", "ih/2-(ih/zoom/2)"
    if move == "in":
        z, x, y = f"1+{amt}*{e}", cx, cy
    elif move == "out":
        z, x, y = f"1+{amt}-{amt}*{e}", cx, cy
    elif move == "in_up":
        z, x, y = f"1+{amt}*{e}", cx, f"(ih-ih/zoom)*(0.6-0.25*{e})"
    else:
        span = f"(iw-iw/zoom)"
        z = f"{base}+0.03*{e}"
        x = f"{span}*(0.15+0.7*{e})" if move == "right" else f"{span}*(0.85-0.7*{e})"
        y = cy
    return f"zoompan=z='{z}':x='{x}':y='{y}':d={frames}:s={W}x{H}:fps={FPS}"


def add_bloom(img_p, out_p, strength=0.8):
    """밝은 불빛(네온, 가로등)이 주변으로 은은하게 번지게 한다."""
    from PIL import ImageChops
    img = Image.open(img_p).convert("RGB")
    lum = img.convert("L").point(lambda v: 0 if v < 190 else int((v - 190) * 255 / 65))
    bright = Image.composite(img, Image.new("RGB", img.size), lum)
    w = img.size[0]
    glow = ImageChops.add(bright.filter(ImageFilter.GaussianBlur(w * 0.006)), bright.filter(ImageFilter.GaussianBlur(w * 0.025)), 1.0)
    glow = glow.point(lambda v: int(v * strength))
    ImageChops.screen(img, glow).save(out_p)


def chalk_board(img_p, out_p, board, rect):
    """칠판 영역(rect: 화면 비율)에 분필 글씨로 용어를 쓴다."""
    import random
    img = Image.open(img_p).convert("RGBA")
    iw, ih = img.size
    # 칠판이 화면보다 넓으면 보이는 부분 안에만 쓴다 (줌인까지 고려해 여유를 둠)
    x0, x1 = max(rect["x0"], 0.1) * iw, min(rect["x1"], 0.9) * iw
    y0, y1 = max(rect["y0"], 0.28) * ih, min(rect["y1"], 0.95) * ih
    bw, bh = x1 - x0, y1 - y0
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    white, yellow = (245, 243, 235, 235), (250, 220, 110, 235)

    def line(text, rel_y, size, color, font_path=FONT_HAND):
        f = font(font_path, int(size))
        while d.textlength(text, font=f) > bw * 0.9 and f.size > 20:
            f = font(font_path, f.size - 4)
        x = x0 + (bw - d.textlength(text, font=f)) / 2
        d.text((x, y0 + bh * rel_y), text, font=f, fill=color)
        return f

    s = bh / 10
    if board.get("label"):
        line(board["label"], 0.06, s * 0.95, yellow)
    line(board["title_ko"], 0.2, s * 1.9, white)
    line(board["title_en"], 0.43, s * 1.05, white)
    d.line((x0 + bw * 0.2, y0 + bh * 0.58, x1 - bw * 0.2, y0 + bh * 0.585), fill=(245, 243, 235, 160), width=max(3, int(s * 0.08)))
    for k, t in enumerate(board["lines"]):
        line(t, 0.63 + k * 0.13, s * 1.05, white)
    line(board["source"], 0.9, s * 0.6, (220, 218, 210, 170))
    # 분필 질감: 글씨를 군데군데 비우고 살짝 번지게
    rnd = random.Random(3)
    mask = Image.new("L", img.size, 255)
    md = ImageDraw.Draw(mask)
    for _ in range(int(iw * ih / 900)):
        px, py = rnd.uniform(x0, x1), rnd.uniform(y0, y1)
        md.point((px, py), fill=rnd.randint(0, 140))
    a = layer.getchannel("A")
    layer.putalpha(Image.composite(a, Image.new("L", img.size, 0), mask))
    layer = layer.filter(ImageFilter.GaussianBlur(0.8))
    img.alpha_composite(layer)
    img.convert("RGB").save(out_p)


def placeholder(prompt, i):
    """API 키가 없을 때 쓰는 임시 장면 그림."""
    top, bottom = (70, 90, 130), (190, 160, 140)
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img)
    for yy in range(H):
        t = yy / H
        d.line((0, yy, W, yy), fill=tuple(int(a + (b - a) * t) for a, b in zip(top, bottom)))
    d.ellipse((W / 2 - 170, 820, W / 2 + 170, 1160), fill=(230, 200, 170))
    d.pieslice((W / 2 - 185, 800, W / 2 + 185, 1100), 180, 360, fill=(70, 50, 40))
    d.ellipse((W / 2 - 70, 1010, W / 2 - 40, 1040), fill="black")
    d.ellipse((W / 2 + 40, 1010, W / 2 + 70, 1040), fill="black")
    d.rounded_rectangle((W / 2 - 230, 1170, W / 2 + 230, 1560), 80, fill=(235, 225, 200))
    f = font(FONT_BOLD, 40)
    words, line, lines = f"[임시 그림 #{i}] {prompt}".split(), "", []
    for w in words:
        if d.textlength(line + " " + w, font=f) > W - 160:
            lines.append(line)
            line = w
        else:
            line = (line + " " + w).strip()
    lines.append(line)
    d.text((80, 1620), "\n".join(lines[:4]), font=f, fill=(255, 255, 255, 200), spacing=8)
    return img.filter(ImageFilter.GaussianBlur(0.5))


# ---------------------------------------------------------------- pipeline
def run(cmd):
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)


def srt_time(t):
    ms = int(round(t * 1000))
    return f"{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02},{ms % 1000:03}"


LEAD = 0.35      # 장면 시작 후 말이 나오기까지(초)
TAIL = 1.1       # 말이 끝난 뒤 다음 컷까지 여운(초)
MIN_SCENE = 4.0  # 장면 최소 길이(초)


def build(ep_dir, regen=False):
    ep = json.loads((ep_dir / "episode.json").read_text())
    work = ep_dir / "build"
    work.mkdir(exist_ok=True)
    use_api = bool(GEMINI_KEY)
    print(f"▶ {ep['id']}  (Gemini {'사용' if use_api else '키 없음 → 임시 그림·무음 미리보기'})")

    # 0) 캐릭터 기준 이미지: 장면마다 같은 얼굴이 나오도록
    ref = ep_dir / "character.png"
    images_ok = use_api
    if use_api and (regen or not ref.exists()):
        print("  · 캐릭터 기준 이미지 생성")
        try:
            gen_image(f"{ep['style_prompt']}. Character reference sheet, full body front view of both characters side by side, plain light background. {ep['character_prompt']}", ref)
        except urllib.error.HTTPError as e:
            images_ok = False
            print(f"  ! 이미지 생성 불가({e.code}: 무료 요금제는 이미지 생성이 막혀 있을 수 있어요) → 임시 그림 사용")

    if ep.get("sprites"):  # 종이인형 애니메이션용 캐릭터 그림 (이미 있으면 건너뜀)
        print("  · 캐릭터 스프라이트 렌더링")
        subprocess.run([str(BLENDER_PY), str(ROOT / "blender/render_sprites.py"), str(ep_dir)]
                       + (["--force"] if regen else []), check=True, stdout=subprocess.DEVNULL)
    clips, srt, t, audio_parts = [], [], 0.0, []
    scenes = list(ep["scenes"])
    if ep.get("card", {}).get("enabled", True):
        scenes.append({"card": True, "min_duration": ep["card"]["duration"], "narration": "", "subtitle": ""})
    for i, sc in enumerate(scenes, 1):
        img_p, wav_p, ov_p, clip_p = (work / f"s{i:02}{ext}" for ext in (".png", ".wav", "_ov.png", ".mp4"))

        # 1) 그림: 3D 장면 설명이 있으면 Blender로 렌더링
        s3d = sc.get("scene3d")
        if s3d and not sc.get("card") and not sc.get("animate") and (regen or not img_p.exists()):
            print(f"  · 장면 {i} 3D 렌더링")
            subprocess.run([str(BLENDER_PY), str(ROOT / "blender/render_scenes.py"), str(ep_dir), "--only", str(i)],
                           check=True, stdout=subprocess.DEVNULL)
        if s3d and s3d.get("bloom") and img_p.exists():
            bloom_p = work / f"s{i:02}.bloom.png"
            if regen or not bloom_p.exists() or bloom_p.stat().st_mtime < img_p.stat().st_mtime:
                add_bloom(img_p, bloom_p, s3d["bloom"] if isinstance(s3d["bloom"], (int, float)) else 0.8)
            img_p = bloom_p
        if s3d and s3d.get("tone") == "sepia" and img_p.exists():
            sep = work / f"s{i:02}_sepia.png"
            g = Image.open(img_p).convert("L")
            Image.merge("RGB", [g.point(lambda v: min(255, int(v * 1.08 + 12))), g.point(lambda v: int(v * 0.9 + 8)),
                                g.point(lambda v: int(v * 0.7))]).save(sep)
            img_p = sep
        if sc.get("board") and img_p.exists():
            rect_p = img_p.with_suffix(".board.json")
            if rect_p.exists():
                chalk_p = work / f"s{i:02}_chalk.png"
                chalk_board(img_p, chalk_p, sc["board"], json.loads(rect_p.read_text()))
                img_p = chalk_p
        if sc.get("card"):
            card_image(ep).save(img_p)
        elif s3d:
            pass
        elif regen or not img_p.exists() or (images_ok and img_p.stat().st_size < 1):
            if images_ok:
                print(f"  · 장면 {i} 이미지 생성")
                gen_image(f"{ep['style_prompt']}. {ep['character_prompt']} Scene: {sc['image_prompt']}", img_p, ref)
            else:
                placeholder(sc["image_prompt"], i).save(img_p)

        # 2) 음성
        if sc["narration"] and use_api and (regen or not wav_p.exists()):
            print(f"  · 장면 {i} 음성 생성")
            gen_tts(sc["narration"], wav_p)
        if sc["narration"] and wav_p.exists():  # Gemini로 만들었거나, 사람이 넣어 준 음성(split_voice.py)
            # 말 앞에 숨 고를 틈(LEAD), 말 뒤에 여운(TAIL)을 둬서 컷이 급하지 않게
            dur = max(sc["min_duration"], MIN_SCENE, LEAD + wav_seconds(wav_p) + TAIL)
        else:  # 키 없음: 읽는 시간을 글자 수로 어림하고 무음으로 채움
            dur = max(sc["min_duration"], len(sc["narration"]) * 0.13 + 0.6)
            wav_p = work / "silence.wav"
            write_wav(wav_p, b"\x00\x00" * int(SAMPLE_RATE * 0.1))

        # 3) 자막 레이어
        (Image.new("RGBA", (W, H)) if sc.get("card") else overlay(ep, sc["subtitle"])).save(ov_p)

        # 4) 장면 클립: 그림이면 카메라 움직임, AI 애니메이션 영상(video)이 있으면 그 영상 + 자막 + 만화 효과
        frames = int(dur * FPS)
        stk_args, stk_chain, last = stk.ffmpeg_inputs_and_filter(sc.get("stickers", []), work, f"s{i:02}", 2, "bg")
        if sc.get("animate"):  # 부위별 캐릭터 애니메이션(Blender) + 배경 그림 합성
            print(f"  · 장면 {i} 캐릭터 애니메이션 렌더링")
            spec = dict(sc["animate"], dur=dur, seed=i)
            if s3d:
                spec["scene3d"] = s3d
            spec_p, fdir = work / f"s{i:02}_anim.json", work / f"s{i:02}_frames"
            spec_p.write_text(json.dumps(spec, ensure_ascii=False))
            old = (fdir / "spec.json").read_text() if (fdir / "spec.json").exists() else ""
            if regen or old != spec_p.read_text():
                subprocess.run(["rm", "-rf", str(fdir)])
                subprocess.run([str(BLENDER_PY), str(ROOT / "blender/animate.py"), str(spec_p), str(fdir)],
                               check=True, stdout=subprocess.DEVNULL)
                (fdir / "spec.json").write_text(spec_p.read_text())
            fps_a = spec.get("fps", 12)
            if s3d:  # 배경까지 같이 렌더된 프레임
                run(["ffmpeg", "-y", "-framerate", str(fps_a), "-i", str(fdir / "f%04d.png"),
                     "-vf", f"scale={W}:{H}:flags=lanczos,tpad=stop_mode=clone:stop_duration=5,fps={FPS},format=yuv420p",
                     "-t", f"{dur:.3f}", "-c:v", "libx264", "-crf", "18", str(work / f"s{i:02}_anim.mp4")])
            else:
                run(["ffmpeg", "-y", "-loop", "1", "-i", str(img_p), "-framerate", str(fps_a), "-i", str(fdir / "f%04d.png"),
                     "-filter_complex", f"[0:v]scale={W}:{H}[b];[1:v]scale={W}:{H}:flags=lanczos[c];"
                     f"[b][c]overlay=0:0:eof_action=repeat,fps={FPS},format=yuv420p[v]",
                     "-map", "[v]", "-t", f"{dur:.3f}", "-c:v", "libx264", "-crf", "18", str(work / f"s{i:02}_anim.mp4")])
        if sc.get("cast"):  # 종이인형 애니메이션: 배경(3D 렌더) 위에 캐릭터 스프라이트를 단순하게 움직임
            print(f"  · 장면 {i} 애니메이션 합성")
            anim.render_scene(img_p, sc["cast"], dur, work / "sprites", work / f"s{i:02}_anim.mp4", seed=i,
                              cam=sc.get("cam"))
        if sc.get("video") or sc.get("cast") or sc.get("animate"):
            vp = work / f"s{i:02}_anim.mp4" if (sc.get("cast") or sc.get("animate")) else ep_dir / sc["video"]
            vlen = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                         str(vp)], capture_output=True, text=True).stdout.strip())
            slow = max(1.0, min(dur / vlen, 1.3))  # 장면보다 짧으면 살짝 느리게, 그래도 모자라면 마지막 장면 유지
            src = ["-i", str(vp)]
            first = (f"[0:v]setpts={slow:.3f}*(PTS-STARTPTS),fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase,"
                     f"crop={W}:{H},tpad=stop_mode=clone:stop_duration=20[bg]")
        else:
            zoom = camera_move(i, frames, dur, sc.get("move"))
            src = ["-loop", "1", "-i", str(img_p)]
            first = f"[0:v]scale={W*2}:{H*2}:force_original_aspect_ratio=increase,crop={W*2}:{H*2},{zoom}[bg]"
        run(["ffmpeg", "-y", *src, "-loop", "1", "-i", str(ov_p), *stk_args,
             "-filter_complex", ";".join([first, *stk_chain,
                                          f"[{last}][1:v]overlay=0:0,fade=t=in:st=0:d=0.3,format=yuv420p[v]"]),
             "-map", "[v]", "-an", "-t", f"{dur:.3f}", "-r", str(FPS),
             "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-maxrate", "4500k", "-bufsize", "9000k", str(clip_p)])
        clips.append(clip_p)
        # 음성은 장면마다 AAC로 자르지 않고 PCM으로 이어 붙인 뒤 한 번만 인코딩 (첫소리 끊김 방지)
        nframes = int(round(dur * FPS)) / FPS
        with wave.open(str(wav_p)) as w:
            pcm = w.readframes(w.getnframes())
        lead = 0 if wav_p.name == "silence.wav" else int(SAMPLE_RATE * LEAD)
        total = int(SAMPLE_RATE * nframes)
        voice = (b"\x00\x00" * lead + pcm)[: total * 2]
        part = voice + b"\x00\x00" * (total - len(voice) // 2)
        for st in sc.get("stickers", []):  # 스티커가 튀어나올 때 '뽁' 소리
            if st.get("sound", True):
                part = stk.mix_in(part, stk.pop_sound(SAMPLE_RATE), int(SAMPLE_RATE * st.get("at", 0.3)))
        audio_parts.append(part)
        if sc["narration"]:
            srt.append(f"{len(srt) + 1}\n{srt_time(t + LEAD)} --> {srt_time(t + dur)}\n{sc['narration']}\n")
        t += int(round(dur * FPS)) / FPS
        print(f"  ✓ 장면 {i}  {dur:.1f}초")

    # 5) 이어붙이기 + 배경음(있으면)
    lst = work / "clips.txt"
    lst.write_text("".join(f"file '{c.name}'\n" for c in clips))
    joined = work / "joined.mp4"
    voice_p = work / "voice_all.wav"
    write_wav(voice_p, b"".join(audio_parts))
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-i", str(voice_p),
         "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", str(joined)])
    out = ep_dir / f"{ep['id']}.mp4"
    bgm = ROOT / "assets/bgm.mp3"
    if bgm.exists():
        run(["ffmpeg", "-y", "-i", str(joined), "-stream_loop", "-1", "-i", str(bgm), "-filter_complex",
             "[1:a]volume=0.12[b];[0:a][b]amix=inputs=2:duration=first:normalize=0[a]",
             "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-shortest", "-movflags", "+faststart", str(out)])
    else:
        run(["ffmpeg", "-y", "-i", str(joined), "-c", "copy", "-movflags", "+faststart", str(out)])

    (ep_dir / f"{ep['id']}.srt").write_text("\n".join(srt))
    u = ep["upload"]
    (ep_dir / "upload.txt").write_text(
        f"[제목]\n{u['title']}\n\n[캡션]\n{u['caption']}\n\n{' '.join(u['hashtags'])}\n\n[출처]\n{u['source']}\n")
    print(f"■ 완료: {out}  (총 {t:.1f}초)")
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="숏폼 공장")
    ap.add_argument("episode_dir")
    ap.add_argument("--regen", action="store_true", help="이미지·음성을 다시 생성")
    a = ap.parse_args()
    try:
        build(Path(a.episode_dir).resolve(), a.regen)
    except subprocess.CalledProcessError as e:
        sys.exit(f"ffmpeg 오류:\n{e.stderr.decode()[-1500:]}")
