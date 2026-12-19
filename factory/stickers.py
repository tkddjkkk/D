"""만화식 효과 스티커: 말풍선, 느낌표, 하트, 음표, 땀방울, 쿵! 등.

장면 JSON 예시:
    "stickers": [
        {"k": "bang", "text": "!", "at": 0.5, "xy": [815, 560]},
        {"k": "bubble", "text": "어? 이 노래", "at": 1.2, "xy": [760, 470]},
        {"k": "heart", "at": 2.0, "xy": [880, 650], "size": 1.2}
    ]
k: bubble / think(생각 풍선) / bang(굵은 글자: ! ? !?) / heart / note / drop / burst(쿵!) / cloud / sparkle
at: 장면 시작 후 몇 초에 튀어나올지, xy: 스티커 중심(1080x1920 기준), size: 배율
"""
import math
import struct
import wave
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

FPS = 30
POP = [0.0, 0.45, 0.85, 1.12, 1.18, 1.1, 1.02, 0.97, 1.0]  # 튀어나오는 크기 변화 (프레임별)
INK = (40, 36, 64, 255)
FONT_BOLD = str(Path(__file__).resolve().parent / "assets/fonts/BlackHanSans-Regular.ttf")


def _font(size):
    return ImageFont.truetype(FONT_BOLD, size)


def _bubble(text, think=False):
    f = _font(66)
    tw, th = f.getbbox(text)[2], f.getbbox(text)[3]
    pw, ph = tw + 80, th + 56
    im = Image.new("RGBA", (pw + 20, ph + 70), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([6, 6, pw + 6, ph + 6], radius=ph // 2, fill=(255, 255, 255, 255), outline=INK, width=6)
    if think:
        for cx, cy, r in ((pw * 0.3, ph + 24, 14), (pw * 0.22, ph + 52, 9)):
            d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 255, 255, 255), outline=INK, width=5)
    else:
        bx = pw * 0.3
        d.polygon([(bx, ph), (bx + 44, ph), (bx - 6, ph + 58)], fill=(255, 255, 255, 255))
        d.line([(bx, ph + 3), (bx - 6, ph + 58), (bx + 44, ph + 3)], fill=INK, width=6, joint="curve")
    d.text((6 + pw / 2, 6 + ph / 2 + 2), text, font=f, fill=INK, anchor="mm")
    return im


def _bang(text):
    f = _font(170)
    b = f.getbbox(text, stroke_width=10)
    im = Image.new("RGBA", (b[2] + 30, b[3] + 30), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((15, 15), text, font=f, fill=(255, 214, 64, 255), stroke_width=10, stroke_fill=INK)
    return im.rotate(-8, expand=True, resample=Image.BICUBIC)


def _heart(color=(255, 105, 150, 255)):
    s = 120
    pts = []
    for k in range(120):
        a = 2 * math.pi * k / 120
        x = 16 * math.sin(a) ** 3
        y = 13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)
        pts.append((s / 2 + x * 3.4, s / 2 - y * 3.4 + 4))
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.polygon(pts, fill=color, outline=INK, width=5)
    d.ellipse([s * 0.27, s * 0.28, s * 0.4, s * 0.4], fill=(255, 255, 255, 200))
    return im


def _note():
    im = Image.new("RGBA", (110, 150), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = (120, 110, 230, 255)
    d.ellipse([10, 100, 60, 140], fill=c, outline=INK, width=4)
    d.rectangle([50, 18, 60, 122], fill=c, outline=INK, width=3)
    d.polygon([(60, 18), (100, 40), (100, 62), (60, 44)], fill=c, outline=INK)
    return im


def _drop(color=(120, 200, 255, 255)):
    im = Image.new("RGBA", (80, 110), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse([10, 40, 70, 100], fill=color, outline=INK, width=4)
    d.polygon([(40, 4), (14, 58), (66, 58)], fill=color)
    d.line([(40, 4), (13, 60)], fill=INK, width=4)
    d.line([(40, 4), (67, 60)], fill=INK, width=4)
    d.ellipse([24, 58, 38, 74], fill=(255, 255, 255, 220))
    return im


def _burst(text):
    s = 300
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    pts = []
    for k in range(24):
        r = s * (0.48 if k % 2 == 0 else 0.3)
        a = math.pi * k / 12
        pts.append((s / 2 + r * math.cos(a), s / 2 + r * math.sin(a)))
    d.polygon(pts, fill=(255, 230, 90, 255), outline=INK, width=6)
    d.text((s / 2, s / 2), text, font=_font(90), fill=(230, 60, 60, 255), anchor="mm", stroke_width=6,
           stroke_fill=(255, 255, 255, 255))
    return im


def _cloud():
    im = Image.new("RGBA", (300, 230), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    g = (120, 125, 140, 255)
    for x, y, r in ((90, 90, 55), (150, 70, 70), (215, 95, 55), (150, 115, 55)):
        d.ellipse([x - r - 4, y - r - 4, x + r + 4, y + r + 4], fill=INK)
    for x, y, r in ((90, 90, 55), (150, 70, 70), (215, 95, 55), (150, 115, 55)):
        d.ellipse([x - r, y - r, x + r, y + r], fill=g)
    for x in (100, 150, 200):
        d.line([(x, 185), (x - 10, 215)], fill=(120, 200, 255, 255), width=7)
    return im


def _sparkle():
    s = 120
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    pts = []
    for k in range(8):
        r = s * (0.48 if k % 2 == 0 else 0.12)
        a = math.pi * k / 4 - math.pi / 2
        pts.append((s / 2 + r * math.cos(a), s / 2 + r * math.sin(a)))
    d.polygon(pts, fill=(255, 245, 170, 255), outline=(255, 200, 60, 255), width=3)
    return im


def make_sticker(st):
    k = st["k"]
    im = {"bubble": lambda: _bubble(st["text"]), "think": lambda: _bubble(st["text"], True),
          "bang": lambda: _bang(st.get("text", "!")), "heart": _heart, "note": _note, "drop": _drop,
          "burst": lambda: _burst(st.get("text", "쿵!")), "cloud": _cloud, "sparkle": _sparkle}[k]()
    sz = st.get("size", 1.0)
    if sz != 1.0:
        im = im.resize((int(im.width * sz), int(im.height * sz)), Image.LANCZOS)
    return im


def render_frames(st, out_dir, idx):
    """스티커가 튀어나오는 프레임들(png)을 만들고 (패턴, 캔버스 크기)를 돌려준다."""
    base = make_sticker(st)
    cw, ch = int(base.width * 1.25), int(base.height * 1.25)
    for f, sc in enumerate(POP):
        fr = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
        if sc > 0:
            w, h = max(1, int(base.width * sc)), max(1, int(base.height * sc))
            fr.paste(base.resize((w, h), Image.LANCZOS), ((cw - w) // 2, (ch - h) // 2))
        fr.save(out_dir / f"st{idx}_{f:02}.png")
    return str(out_dir / f"st{idx}_%02d.png"), cw, ch


def ffmpeg_inputs_and_filter(stickers, out_dir, prefix, first_input, base_label):
    """ffmpeg 입력 인자와 filter_complex 조각을 만든다. 마지막 라벨을 함께 돌려준다."""
    args, chain, cur = [], [], base_label
    for n, st in enumerate(stickers):
        pat, cw, ch = render_frames(st, out_dir, f"{prefix}_{n}")
        at = st.get("at", 0.3)
        x0, y0 = st["xy"][0] - cw // 2, st["xy"][1] - ch // 2
        bob = st.get("bob", 7 if st["k"] not in ("bubble", "think") else 4)
        args += ["-framerate", str(FPS), "-i", pat]
        idx = first_input + n
        chain.append(f"[{idx}:v]format=rgba,setpts=PTS+{at}/TB[s{n}]")
        nxt = f"st{n}"
        chain.append(f"[{cur}][s{n}]overlay=x={x0}:y='{y0}+{bob}*sin(2*PI*(t-{at})/1.4)'"
                     f":enable='gte(t,{at})':eof_action=repeat[{nxt}]")
        cur = nxt
    return args, chain, cur


def pop_sound(sample_rate=24000):
    """짧은 '뽁' 소리 (16bit PCM bytes)."""
    n = int(sample_rate * 0.09)
    out = bytearray()
    for i in range(n):
        tt = i / sample_rate
        f = 900 + 1400 * (tt / 0.09)
        amp = 5200 * math.exp(-tt * 45)
        out += struct.pack("<h", int(amp * math.sin(2 * math.pi * f * tt)))
    return bytes(out)


def mix_in(pcm, sfx, offset_samples):
    """pcm(bytes, 16bit mono)의 offset 위치에 sfx를 더한다."""
    a = bytearray(pcm)
    for i in range(0, len(sfx), 2):
        j = offset_samples * 2 + i
        if j + 2 > len(a):
            break
        v = struct.unpack_from("<h", a, j)[0] + struct.unpack_from("<h", sfx, i)[0]
        struct.pack_into("<h", a, j, max(-32768, min(32767, v)))
    return bytes(a)
