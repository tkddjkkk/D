"""종이인형(컷아웃) 애니메이션: 배경 그림 위에 캐릭터 스프라이트를 단순하게 움직인다.

움직임은 일부러 단순하게: 숨쉬기(살짝 들썩), 눈 깜빡임, 걸어 들어오기/나가기, 통통 뛰기, 표정·포즈 바꾸기.
카메라는 고정.

장면 JSON 예시:
    "cast": [
        {"sprite": "seoa_n", "x": 330, "h": 1000,
         "enter": {"from": "left", "t": 0, "d": 1.0, "walk": "seoa_walk"},
         "swaps": [{"t": 2.0, "sprite": "seoa_blush"}],
         "hops": [2.0]},
        {"sprite": "yunjae_n", "x": 760, "h": 1000, "exit": {"to": "right", "t": 3.0, "d": 1.0, "walk": "yunjae_walk_r"}}
    ]
x: 캐릭터 가운데(px), h: 스프라이트 높이(px), ground: 발 위치 y(px, 기본 1780)
"""
import math
import random
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

W, H, FPS = 1080, 1920, 30
GROUND = 1780
FOOT = 0.905  # 스프라이트 안에서 발바닥 위치(높이 비율)


class Sprites:
    def __init__(self, folder):
        self.folder = Path(folder)
        self.cache = {}

    def get(self, name, h):
        key = (name, h)
        if key not in self.cache:
            p = self.folder / f"{name}.png"
            im = Image.open(p).convert("RGBA")
            self.cache[key] = im.resize((h, h), Image.LANCZOS)
        return self.cache[key]

    def has(self, name):
        return (self.folder / f"{name}.png").exists()


def ease(p):
    p = max(0.0, min(1.0, p))
    return p * p * (3 - 2 * p)


def back_out(p):  # 살짝 지나쳤다가 제자리 (통통 튀는 느낌)
    p = max(0.0, min(1.0, p))
    c = 1.6
    return 1 + (c + 1) * (p - 1) ** 3 + c * (p - 1) ** 2


def actor_state(a, t, rng_blinks):
    """시간 t에서 배우의 (스프라이트 이름, x, y 오프셋, 걷는 중인지, 가로 배율, 세로 배율)."""
    name, x, dy, walking = a["sprite"], a["x"], 0.0, False
    sx = sy = 1.0
    for sw in a.get("swaps", []):
        if t >= sw["t"]:
            name = sw["sprite"]
    off = W * 0.5 + a.get("h", 1000) * 0.5
    en = a.get("enter")
    if en:
        start = -off if en["from"] == "left" else W + off
        if t < en["t"]:
            return None
        p = (t - en["t"]) / en.get("d", 1.0)
        if p < 1:
            x = start + (a["x"] - start) * back_out(p)
            walking = p < 0.85
            name = en.get("walk", name)
    ex = a.get("exit")
    if ex and t >= ex["t"]:
        end = -off if ex["to"] == "left" else W + off
        p = (t - ex["t"]) / ex.get("d", 1.0)
        if p >= 1:
            return None
        x = a["x"] + (end - a["x"]) * p
        walking = True
        name = ex.get("walk", name)
    if walking:  # 걸을 때 통통
        b = abs(math.sin(t * math.pi * 3.6))
        dy -= b * 34
        sy, sx = 1 + 0.05 * b, 1 - 0.03 * b
    for h0 in a.get("hops", []):  # 놀라서 폴짝: 웅크림 → 쭉 늘어나며 점프 → 착지 찌그러짐
        p = (t - h0) / 0.55
        if 0 <= p < 0.15:
            q = p / 0.15
            sy, sx = 1 - 0.12 * q, 1 + 0.08 * q
        elif 0.15 <= p < 0.75:
            q = (p - 0.15) / 0.6
            dy -= math.sin(q * math.pi) * a.get("hop_px", 120)
            sy, sx = 1.1 - 0.1 * q, 0.94 + 0.06 * q
        elif 0.75 <= p <= 1:
            q = (p - 0.75) / 0.25
            sy, sx = 1 - 0.1 * math.sin(q * math.pi), 1 + 0.07 * math.sin(q * math.pi)
    for p0 in a.get("pops", []):  # 표정 바뀔 때 '뿅' 커졌다 돌아오기
        p = (t - p0) / 0.3
        if 0 <= p <= 1:
            k = math.sin(p * math.pi) * 0.08
            sx, sy = sx * (1 + k), sy * (1 + k)
    # 눈 깜빡임 (걷는 중에도)
    if a.get("blink", True):
        for b in rng_blinks:
            if b <= t < b + 0.13:
                name = name + "_blink"
                break
    return name, x, dy, walking, sx, sy


def camera_at(t, cam):
    """장면 카메라: 시작할 때 살짝 줌아웃, punch 시점에 확 다가갔다 천천히 복귀, shake 시점에 흔들림."""
    z, ox, oy = 1.0, 0.0, 0.0
    z += 0.07 * (1 - ease(t / 0.6))  # 장면 시작 줌
    for p0 in cam.get("punch", []):
        p = t - p0
        if p >= 0:
            z += 0.12 * (ease(p / 0.15) if p < 0.15 else math.exp(-(p - 0.15) * 1.6))
    for s0 in cam.get("shake", []):
        p = t - s0
        if 0 <= p < 0.4:
            amp = 18 * (1 - p / 0.4)
            ox += amp * math.sin(p * 90)
            oy += amp * math.cos(p * 70)
    return z, ox, oy


def render_scene(bg_path, cast, dur, sprite_dir, out_path, seed=0, bg_blur=0, cam=None):
    cam = cam or {}
    sprites = Sprites(sprite_dir)
    bg = Image.open(bg_path).convert("RGB").resize((W, H), Image.LANCZOS)
    if bg_blur:  # 배경은 살짝 흐리게 → 캐릭터가 또렷하게, 화면은 단순하게
        bg = bg.filter(ImageFilter.GaussianBlur(bg_blur))
    rng = random.Random(seed)
    blinks = []
    for a in cast:
        bl, tt = [], rng.uniform(0.6, 1.8)
        while tt < dur:
            bl.append(tt)
            tt += rng.uniform(2.4, 3.8)
        blinks.append(bl)
    # 바닥 그림자 (흐린 타원) 하나를 미리 만든다
    sh = Image.new("RGBA", (320, 80), (0, 0, 0, 0))
    ImageDraw.Draw(sh).ellipse([10, 10, 310, 70], fill=(0, 0, 0, 110))
    sh = sh.filter(ImageFilter.GaussianBlur(10))
    n = int(round(dur * FPS))
    proc = subprocess.Popen(
        ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
         "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
         str(out_path)], stdin=subprocess.PIPE)
    order = sorted(range(len(cast)), key=lambda k: cast[k].get("z", 0))
    for f in range(n):
        t = f / FPS
        fr = bg.copy()
        for k in order:
            a = cast[k]
            st = actor_state(a, t, blinks[k])
            if st is None:
                continue
            name, x, dy, walking, sx, sy = st
            if name.endswith("_blink") and not sprites.has(name):
                name = name[: -len("_blink")]
            h = a.get("h", 1000)
            ground = a.get("ground", GROUND)
            # 숨쉬기: 세로로 아주 살짝
            if not walking:  # 숨쉬기 + 살랑살랑
                sy *= 1.0 + 0.02 * math.sin(2 * math.pi * t / 1.8 + k)
                sx *= 1.0 - 0.01 * math.sin(2 * math.pi * t / 1.8 + k)
            im = sprites.get(name, h)
            if sx != 1.0 or sy != 1.0:
                im = im.resize((int(h * sx), int(h * sy)), Image.BILINEAR)
            if a.get("flip"):
                im = im.transpose(Image.FLIP_LEFT_RIGHT)
            foot_y = ground + dy
            top = int(foot_y - im.height * FOOT)
            left = int(x - im.width / 2)
            sw = int(h * 0.34)
            shadow = sh.resize((sw, int(sw * 0.25)))
            fr.paste(shadow, (int(x - sw / 2), int(ground - sw * 0.1)), shadow)
            fr.paste(im, (left, top), im)
        z, ox, oy = camera_at(t, cam)
        if z != 1.0 or ox or oy:
            cw, ch = W / z, H / z
            cx, cy = W / 2 + ox, H * 0.55 + oy
            box = (cx - cw / 2, cy - ch * 0.55, cx + cw / 2, cy + ch * 0.45)
            fr = fr.transform((W, H), Image.EXTENT, box, Image.BILINEAR)
        proc.stdin.write(fr.tobytes())
    proc.stdin.close()
    if proc.wait() != 0:
        raise RuntimeError("ffmpeg 실패")
    return out_path
