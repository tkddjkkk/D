"""세트(배경)와 소품. 캐릭터는 -Y 방향(카메라 쪽)을 바라본다. 단위는 대략 1 = 60cm."""
import math
import random

import kit
from kit import box, mat, sphere, srgb

WOOD = lambda: mat("wood", srgb("#B07A4E"), 0.55)
DARKWOOD = lambda: mat("darkwood", srgb("#6B4428"), 0.5)
METAL = lambda: mat("metal", srgb("#8A8E96"), 0.35, 0.6)
PAPER = lambda: mat("paper", srgb("#F6F3EA"), 0.8)


# ------------------------------------------------------------------ 소품
def desk(x, y, rot=0.0):
    top = box((x, y, 0.64), (0.95, 0.6, 0.05), WOOD(), 0.01, name="desk_top")
    for sx in (-1, 1):
        for sy in (-1, 1):
            box((x + 0.42 * sx, y + 0.25 * sy, 0.31), (0.04, 0.04, 0.62), METAL(), 0.005, name="desk_leg")
    box((x, y + 0.05, 0.5), (0.85, 0.45, 0.02), METAL(), 0.005, name="desk_shelf")
    return top


def chair(x, y):
    box((x, y, 0.42), (0.5, 0.45, 0.04), WOOD(), 0.01, name="seat")
    box((x, y + 0.24, 0.7), (0.5, 0.04, 0.36), WOOD(), 0.01, name="back")
    for sx in (-1, 1):
        for sy in (-1, 1):
            box((x + 0.22 * sx, y + 0.2 * sy, 0.2), (0.035, 0.035, 0.42), METAL(), 0.005, name="chair_leg")


def paper(x, y, z=0.67, rot=0.0):
    p = box((x, y, z), (0.24, 0.32, 0.004), PAPER(), 0, name="paper", rot=(0, 0, rot))
    for i in range(5):  # 문제 줄
        box((x - 0.02, y + 0.1 - i * 0.05, z + 0.003), (0.16, 0.012, 0.002), mat("ink", srgb("#7A7F8A"), 0.8), 0, name="line", rot=(0, 0, rot))
    return p


def book(x, y, z, color="#8C2F2F", rot=0.0, open_=False):
    c = mat("book_" + color, srgb(color), 0.6)
    if open_:
        box((x, y, z), (0.36, 0.26, 0.02), PAPER(), 0.005, name="pages", rot=(0, 0, rot))
    else:
        box((x, y, z), (0.26, 0.34, 0.07), c, 0.01, name="book", rot=(0, 0, rot))
        box((x + 0.005, y, z), (0.25, 0.33, 0.06), PAPER(), 0, name="book_pages", rot=(0, 0, rot))


def cup(x, y, z):
    kit.capsule((x, y, z + 0.04), (x, y, z + 0.14), 0.05, mat("cup", srgb("#EDE7DD"), 0.4))
    box((x, y, z + 0.11), (0.1, 0.1, 0.05), mat("sleeve", srgb("#8E2A2A"), 0.7), 0.02, name="sleeve")


def candle(x, y, z):
    kit.capsule((x, y, z), (x, y, z + 0.18), 0.035, mat("wax", srgb("#F3E9D2"), 0.5))
    sphere((x, y, z + 0.27), (0.025, 0.025, 0.05), mat("flame", (1, 0.6, 0.2), 0.5, emit=(1, 0.55, 0.15), emit_strength=40))
    kit.point((x, y, z + 0.3), 9, (1, 0.62, 0.3), 0.05)


def bookshelf(x, y, w=2.0, h=2.2, rot=0.0):
    box((x, y, h / 2), (w, 0.35, h), DARKWOOD(), 0.01, name="shelf")
    rnd = random.Random(7)
    colors = ["#7A2E2E", "#2E4A7A", "#3E6B3A", "#8A6A2E", "#5A3A6A", "#9A5A3A"]
    for row in range(4):
        z = 0.25 + row * (h - 0.3) / 4
        cx = x - w / 2 + 0.1
        while cx < x + w / 2 - 0.12:
            bw = rnd.uniform(0.05, 0.09)
            bh = rnd.uniform(0.28, 0.4)
            box((cx + bw / 2, y - 0.1, z + bh / 2), (bw, 0.22, bh), mat("b" + str(row), srgb(rnd.choice(colors)), 0.6), 0.004, name="spine")
            cx += bw + 0.006


def window(x, y, z, w=1.4, h=1.6, color=(1.0, 0.93, 0.8), strength=6):
    box((x, y, z), (w + 0.12, 0.08, h + 0.12), mat("frame", srgb("#EDEAE4"), 0.5), 0.01, name="win_frame")
    box((x, y - 0.045, z), (w, 0.02, h), mat("glass", color, 0.3, emit=color, emit_strength=strength), 0, name="win_glass")
    box((x, y - 0.06, z), (0.05, 0.02, h), mat("frame", srgb("#EDEAE4"), 0.5), 0, name="win_bar")


def laptop(x, y, z, rot=0.0, glow=True):
    import math
    base = box((x, y, z + 0.012), (0.42, 0.3, 0.024), METAL(), 0.006, name="laptop_base", rot=(0, 0, math.radians(rot)))
    scr_m = mat("screen", (0.75, 0.85, 1.0), 0.3, emit=(0.7, 0.82, 1.0), emit_strength=3 if glow else 0)
    f = -1 if abs(rot) == 180 else 1  # 180이면 화면이 +Y(뒤쪽 사람)를 향함
    lid = box((x, y + 0.14 * f, z + 0.16), (0.42, 0.02, 0.28), METAL(), 0.006, name="laptop_lid", rot=(math.radians(-12 * f), 0, 0))
    box((x, y + 0.128 * f, z + 0.16), (0.38, 0.005, 0.24), scr_m, 0, name="laptop_screen", rot=(math.radians(-12 * f), 0, 0))
    if glow:
        kit.point((x, y - 0.25 * f, z + 0.25), 12, (0.7, 0.82, 1.0), 0.2)
    return base


def phone(x, y, z, rot=0.0):
    import math
    box((x, y, z), (0.08, 0.15, 0.012), mat("phone", srgb("#1E1F24"), 0.3, 0.6), 0.006, name="phone", rot=(math.radians(-60), 0, math.radians(rot)))
    box((x, y - 0.006, z + 0.004), (0.07, 0.13, 0.002), mat("phscreen", (0.6, 0.75, 1.0), 0.3, emit=(0.6, 0.75, 1.0), emit_strength=2), 0, name="phone_screen", rot=(math.radians(-60), 0, math.radians(rot)))


def notebook(x, y, z):
    box((x, y, z + 0.006), (0.3, 0.38, 0.012), PAPER(), 0.004, name="notebook")
    for i in range(6):
        box((x, y + 0.14 - i * 0.05, z + 0.013), (0.24, 0.01, 0.002), mat("ink2", srgb("#3A4A7A"), 0.8), 0, name="writing")


# ------------------------------------------------------------------ 세트
def classroom(time="afternoon"):
    box((0, 0, -0.05), (14, 14, 0.1), mat("floor", srgb("#C49A6C"), 0.55), 0, name="floor")
    box((0, 2.6, 2.0), (14, 0.2, 4.2), mat("wall", srgb("#E9E1D3"), 0.9), 0, name="backwall")
    box((-3.6, 0, 2.0), (0.2, 14, 4.2), mat("wall", srgb("#E9E1D3"), 0.9), 0, name="sidewall")
    box((0, 2.48, 0.5), (14, 0.06, 1.0), mat("wainscot", srgb("#A9C3B0"), 0.8), 0, name="wainscot")
    if time == "night":
        kit.world((0.05, 0.07, 0.15), 0.3)
    else:
        warm = time == "afternoon"
        color = (1.0, 0.85, 0.65) if warm else (0.95, 0.97, 1.0)
        for wx in (-2.4, -0.6, 1.2, 3.0):
            window(wx, 2.45, 1.9, 1.3, 1.5, color, 5 if warm else 7)
        kit.world((0.75, 0.72, 0.68) if warm else (0.75, 0.8, 0.9), 0.55)
        kit.sun((55, 0, 160 if warm else 200), 4.0 if warm else 3.0, color, 4)
    kit.area((0, -3.5, 3.5), (0, 0, 1), 450, 5, (1, 0.95, 0.9))


def chalkboard_set():
    box((0, 0.3, 1.6), (6, 0.1, 3.4), mat("wall", srgb("#E9E1D3"), 0.9), 0, name="wall")
    box((0, 0.22, 1.7), (3.6, 0.06, 1.9), mat("frame", srgb("#8A6038"), 0.5), 0.01, name="board_frame")
    box((0, 0.18, 1.7), (3.4, 0.03, 1.7), mat("board", srgb("#2F4A3C"), 0.95), 0, name="board")
    box((0, 0.08, 0.78), (3.6, 0.16, 0.05), mat("frame", srgb("#8A6038"), 0.5), 0.01, name="ledge")
    box((0.6, 0.06, 0.82), (0.12, 0.025, 0.025), mat("chalk", srgb("#F8F6F0"), 0.9), 0.004, name="chalk")
    box((-0.9, 0.06, 0.83), (0.22, 0.08, 0.05), mat("eraser", srgb("#3A3A4A"), 0.8), 0.01, name="eraser")
    kit.world((0.6, 0.58, 0.55), 0.4)
    kit.area((-2.5, -2.5, 3.2), (0, 0.2, 1.6), 380, 2.5, (1.0, 0.9, 0.75))
    kit.area((2.8, -2.0, 2.0), (0, 0.2, 1.6), 120, 3, (0.8, 0.85, 1.0))


def bedroom():
    box((0, 0, -0.05), (10, 10, 0.1), mat("floor", srgb("#9C7A5E"), 0.6), 0, name="floor")
    box((0, 1.6, 2.0), (10, 0.2, 4.2), mat("wall", srgb("#C9C0D6"), 0.9), 0, name="backwall")
    box((-2.2, 0, 2.0), (0.2, 10, 4.2), mat("wall", srgb("#C9C0D6"), 0.9), 0, name="sidewall")
    # 침대: 머리가 +Y(벽 쪽)
    box((0, 0.2, 0.25), (1.4, 2.4, 0.5), mat("bedframe", srgb("#8C6A4E"), 0.6), 0.03, name="bed")
    box((0, 0.2, 0.55), (1.3, 2.3, 0.18), mat("mattress", srgb("#F2EEE8"), 0.8), 0.06, name="mattress")
    sphere((0, 1.05, 0.72), (0.45, 0.22, 0.12), mat("pillow", srgb("#FFFFFF"), 0.8), name="pillow")
    window(1.0, 1.48, 2.0, 1.1, 1.2, (0.35, 0.45, 0.9), 2.5)
    kit.world((0.04, 0.05, 0.12), 0.35)
    kit.point((-1.2, 1.1, 1.2), 90, (1.0, 0.68, 0.38), 0.2)  # 스탠드
    box((-1.2, 1.15, 0.4), (0.35, 0.35, 0.8), mat("nightstand", srgb("#7A5A40"), 0.6), 0.02, name="nightstand")
    sphere((-1.2, 1.15, 1.05), (0.16, 0.16, 0.13), mat("lampshade", (1, 0.8, 0.55), 0.6, emit=(1, 0.7, 0.4), emit_strength=6), name="lamp")
    kit.area((0, -1.5, 4), (0, 0.3, 0.6), 60, 3, (0.55, 0.62, 1.0))


def blanket(x=0, y=-0.1, z=0.7):
    return box((x, y, z), (1.32, 1.5, 0.16), mat("blanket", srgb("#E7A8A0"), 0.85), 0.07, name="blanket")


def study():
    box((0, 0, -0.05), (10, 10, 0.1), mat("floor", srgb("#6B4A32"), 0.6), 0, name="floor")
    box((0, 2.2, 2.0), (10, 0.2, 4.2), mat("panel", srgb("#7C5A3E"), 0.7), 0, name="backwall")
    bookshelf(-1.6, 1.9, 2.2, 2.4)
    window(1.5, 2.08, 2.0, 1.0, 1.4, (0.25, 0.3, 0.55), 1.0)
    box((0, -0.55, 0.62), (1.6, 0.8, 0.06), DARKWOOD(), 0.01, name="table")
    for sx in (-1, 1):
        box((0.72 * sx, -0.55, 0.3), (0.08, 0.7, 0.6), DARKWOOD(), 0.01, name="table_leg")
    candle(-0.55, -0.6, 0.65)
    candle(0.55, -0.45, 0.65)
    kit.world((0.08, 0.06, 0.05), 0.3)
    kit.area((0, -3, 3), (0, 0, 1.2), 120, 4, (1.0, 0.75, 0.5))


def path_sunset():
    box((0, 0, -0.05), (20, 30, 0.1), mat("ground", srgb("#9C8A7A"), 0.8), 0, name="ground")
    box((0, 3, 0.4), (20, 0.4, 0.8), mat("fence", srgb("#B28A68"), 0.7), 0.02, name="wall")
    kit.world((0.95, 0.62, 0.5), 0.8)
    kit.sun((80, 0, 170), 3.0, (1.0, 0.6, 0.4), 3)
    kit.area((0, -4, 3), (0, 0, 1), 200, 4, (1.0, 0.75, 0.6))


SETS = {"classroom": classroom, "chalkboard": chalkboard_set, "bedroom": bedroom, "study": study, "path": path_sunset}

PROPS = {
    "desk": lambda p: desk(*p["pos"][:2]),
    "chair": lambda p: chair(*p["pos"][:2]),
    "paper": lambda p: paper(*p["pos"]),
    "book": lambda p: book(*p["pos"], color=p.get("color", "#8C2F2F"), open_=p.get("open", False)),
    "cup": lambda p: cup(*p["pos"]),
    "candle": lambda p: candle(*p["pos"]),
    "blanket": lambda p: blanket(*p.get("pos", (0, -0.1, 0.7))),
    "laptop": lambda p: laptop(*p["pos"], rot=p.get("rot", 0)),
    "phone": lambda p: phone(*p["pos"], rot=p.get("rot", 0)),
    "notebook": lambda p: notebook(*p["pos"]),
}
