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


def book(x, y, z, color="#8C2F2F", rot=0.0, open_=False, tilt=(0, 0)):
    c = mat("book_" + color, srgb(color), 0.6)
    r = (math.radians(tilt[0]), math.radians(tilt[1]), math.radians(rot))
    if open_:
        box((x, y, z), (0.36, 0.26, 0.02), PAPER(), 0.005, name="pages", rot=r)
    else:
        box((x, y, z), (0.26, 0.34, 0.07), c, 0.01, name="book", rot=r)
        box((x + 0.005, y, z), (0.25, 0.33, 0.06), PAPER(), 0, name="book_pages", rot=r)


def thread(points, gap=None, glow=1.2):
    """붉은 실: 점들을 잇는 가는 빛나는 실. gap=(i) 이면 i번째 구간을 비워 끊어진 실."""
    m = mat("redthread", srgb("#E0262E"), 0.4, emit=(0.95, 0.08, 0.1), emit_strength=glow)
    for i in range(len(points) - 1):
        if gap is not None and i == gap:
            continue
        kit.capsule(tuple(points[i]), tuple(points[i + 1]), 0.016, m)


def bracelet(x, y, z, rot=0.0):
    bpy_ = __import__("bpy")
    bpy_.ops.mesh.primitive_torus_add(major_radius=0.07, minor_radius=0.012, location=(x, y, z),
                                      rotation=(math.radians(70), 0, math.radians(rot)))
    o = bpy_.context.object
    for p_ in o.data.polygons:
        p_.use_smooth = True
    kit.assign(o, mat("redthread", srgb("#E0262E"), 0.4, emit=(0.95, 0.08, 0.1), emit_strength=3))
    sphere((x, y - 0.01, z - 0.07), (0.022, 0.022, 0.022), mat("bead", srgb("#F2E6C8"), 0.3), name="bead")


def earbud(x, y, z):
    sphere((x, y, z), (0.05, 0.05, 0.05), mat("earbud", srgb("#F4F4F2"), 0.25), name="earbud")


def tree(x, y, s=1.0):
    kit.capsule((x, y, 0), (x, y, 1.6 * s), 0.12 * s, mat("trunk", srgb("#6B4A32"), 0.8))
    sphere((x, y, 2.1 * s), (0.9 * s, 0.9 * s, 0.8 * s), mat("leaf", srgb("#6E9A58"), 0.8), name="leaf")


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


def cafetable(x, y):
    box((x, y, 0.64), (0.8, 0.6, 0.05), WOOD(), 0.02, name="cafetable")
    kit.capsule((x, y, 0.02), (x, y, 0.62), 0.04, METAL())
    box((x, y, 0.02), (0.4, 0.4, 0.03), METAL(), 0.01, name="tablefoot")


def stall(x, y):
    """길거리 액세서리 가판대: 천막 + 진열대 + 반짝이는 팔찌들."""
    box((x, y, 0.5), (1.6, 0.6, 1.0), mat("stallbox", srgb("#5A3A4A"), 0.6), 0.02, name="stall")
    box((x, y - 0.05, 1.02), (1.5, 0.5, 0.03), mat("velvet", srgb("#2A2440"), 0.9), 0.01, name="velvet")
    rnd = random.Random(4)
    for i in range(9):
        c = rnd.choice([(0.95, 0.1, 0.15), (1, 0.8, 0.3), (0.9, 0.9, 1.0), (1, 0.4, 0.7)])
        sphere((x - 0.6 + i * 0.15, y - 0.1, 1.05), (0.05, 0.05, 0.012), mat("trinket%d" % i, c, 0.2, 0.8, emit=c, emit_strength=1.5), name="trinket")
    for sx in (-0.8, 0.8):
        box((x + sx, y + 0.2, 1.4), (0.04, 0.04, 1.8), METAL(), 0.005, name="stallpole")
    box((x, y - 0.05, 2.3), (1.9, 0.9, 0.06), mat("awning", srgb("#C2405A"), 0.7), 0.02, name="awning", rot=(math.radians(-12), 0, 0))
    string_lights(x - 0.9, x + 0.9, y - 0.45, 2.2, 9)
    kit.point((x, y - 0.3, 2.0), 60, (1, 0.8, 0.55), 0.2)


def bag(x, y, z=0.0, color="#3A3F55", rot=0.0):
    """책가방: 둥근 몸통 + 앞주머니 + 끈."""
    r = (0, 0, math.radians(rot))
    c = mat("bag" + color, srgb(color), 0.75)
    box((x, y, z + 0.2), (0.34, 0.2, 0.4), c, 0.07, name="bag", rot=r)
    box((x - 0.11 * math.sin(r[2]), y - 0.11 * math.cos(r[2]), z + 0.13), (0.26, 0.06, 0.18), c, 0.04, name="bagpocket", rot=r)
    kit.capsule((x - 0.08, y + 0.08, z + 0.38), (x + 0.08, y + 0.08, z + 0.38), 0.02, mat("strap", srgb("#2A2A30"), 0.7))


def pencilcase(x, y, z, color="#E8A0B0", rot=0.0):
    box((x, y, z + 0.035), (0.24, 0.08, 0.07), mat("pcase" + color, srgb(color), 0.7), 0.03, name="pencilcase", rot=(0, 0, math.radians(rot)))


def bottle(x, y, z, color="#8EC5E8"):
    kit.capsule((x, y, z + 0.04), (x, y, z + 0.2), 0.035, mat("bottle" + color, srgb(color), 0.3))
    kit.capsule((x, y, z + 0.22), (x, y, z + 0.25), 0.025, mat("cap", srgb("#F4F4F2"), 0.5))


def book_stack(x, y, z, n=3, seed=0):
    rnd = random.Random(seed)
    for i in range(n):
        book(x + rnd.uniform(-0.02, 0.02), y + rnd.uniform(-0.02, 0.02), z + 0.035 + i * 0.07,
             rnd.choice(["#8C2F2F", "#2E4A7A", "#3E6B3A", "#C9A24E", "#5A3A6A"]), rot=rnd.uniform(-12, 12))


def notebook(x, y, z):
    box((x, y, z + 0.006), (0.3, 0.38, 0.012), PAPER(), 0.004, name="notebook")
    for i in range(6):
        box((x, y + 0.14 - i * 0.05, z + 0.013), (0.24, 0.01, 0.002), mat("ink2", srgb("#3A4A7A"), 0.8), 0, name="writing")



# ------------------------------------------------------------------ 배경 소품 (배경을 풍성하게)
def plant(x, y, z=0.0, s=1.0):
    kit.capsule((x, y, z + 0.02), (x, y, z + 0.22 * s), 0.12 * s, mat("pot", srgb("#C8754E"), 0.7))
    for dx, dy, dz, r in ((0, 0, 0.42, 0.2), (0.12, 0.05, 0.34, 0.15), (-0.12, -0.03, 0.36, 0.15), (0.03, -0.1, 0.55, 0.13)):
        sphere((x + dx * s, y + dy * s, z + dz * s), (r * s, r * s, r * s * 1.1), mat("leaf", srgb("#6E9A58"), 0.8), name="plant_leaf")


def clock(x, y, z, r=0.28):
    bpy_ = __import__("bpy")
    bpy_.ops.mesh.primitive_cylinder_add(vertices=48, radius=r, depth=0.06, location=(x, y, z), rotation=(math.radians(90), 0, 0))
    kit.assign(bpy_.context.object, mat("clockrim", srgb("#3A3A44"), 0.5))
    bpy_.ops.mesh.primitive_cylinder_add(vertices=48, radius=r * 0.86, depth=0.02, location=(x, y - 0.03, z), rotation=(math.radians(90), 0, 0))
    kit.assign(bpy_.context.object, mat("clockface", srgb("#FBF8F0"), 0.6))
    ink = mat("clockhand", srgb("#222228"), 0.5)
    box((x, y - 0.045, z + r * 0.25), (0.025, 0.01, r * 0.5), ink, 0, name="hand_h")
    box((x + r * 0.3, y - 0.05, z), (r * 0.6, 0.01, 0.02), ink, 0, name="hand_m")


def notice_board(x, y, z, w=1.2, h=0.8, rot=0.0):
    r = (0, 0, math.radians(rot))
    box((x, y, z), (w, 0.04, h), mat("cork", srgb("#C49A6C"), 0.9), 0.01, name="cork", rot=r)
    rnd = random.Random(int(x * 10 + z * 7))
    cols = ["#F6E7A1", "#F4B6B6", "#B6D7F4", "#FFFFFF", "#C9E7B6"]
    for _ in range(6):
        px, pz = rnd.uniform(-w / 2 + 0.15, w / 2 - 0.15), rnd.uniform(-h / 2 + 0.13, h / 2 - 0.13)
        dx, dy = px * math.cos(r[2]), px * math.sin(r[2])
        box((x + dx - 0.025 * math.sin(r[2]), y + dy - 0.025 * math.cos(r[2]), z + pz), (0.2, 0.01, 0.24),
            mat("note" + str(_ % 5), srgb(cols[_ % 5]), 0.8), 0, name="note", rot=(0, math.radians(rnd.uniform(-8, 8)), r[2]))


def curtain(x, y, z, h=1.8):
    for k in range(3):  # 주름진 천
        box((x - 0.06 + k * 0.06, y + (0.012 if k % 2 else 0), z), (0.07, 0.04, h), mat("curtain", srgb("#EADBC0"), 0.95), 0.025, name="curtain")


def ceiling_light(x, y, z, w=1.2):
    box((x, y, z), (w, 0.25, 0.05), mat("lamp", (1, 0.97, 0.9), 0.4, emit=(1, 0.95, 0.85), emit_strength=4), 0.01, name="ceiling_light")


def sky(y=14, top=(0.55, 0.7, 0.9), horizon=(1.0, 0.82, 0.62)):
    """바깥 장면 뒤에 하늘(위는 푸르고 아래는 노을빛)."""
    box((0, y, 9), (60, 0.2, 12), mat("skytop", top, 1, emit=top, emit_strength=1.0), 0, name="sky_top")
    box((0, y - 0.1, 2.0), (60, 0.2, 4.0), mat("skyhz", horizon, 1, emit=horizon, emit_strength=1.2), 0, name="sky_hz")
    for cx, cz in ((-6, 6.5), (4, 7.5), (9, 5.8)):
        for dx, r in ((0, 0.9), (0.9, 0.7), (-0.9, 0.65), (0.4, 0.75)):
            sphere((cx + dx, y - 0.8, cz + r * 0.2), (r * 1.2, 0.3, r * 0.6), mat("cloud", (1, 0.97, 0.94), 1, emit=(1, 0.95, 0.9), emit_strength=1.1), name="cloud")


def street_lamp(x, y, h=3.0):
    kit.capsule((x, y, 0), (x, y, h), 0.05, mat("lamppost", srgb("#3E4450"), 0.4, 0.5))
    sphere((x, y, h + 0.1), (0.16, 0.16, 0.16), mat("bulb", (1, 0.9, 0.7), 0.3, emit=(1, 0.85, 0.6), emit_strength=3), name="bulb")


def house(x, y, w=2.6, h=2.2, color="#E8D5BC", roof="#9A4E3A"):
    box((x, y, h / 2), (w, 2.0, h), mat("house" + color, srgb(color), 0.85), 0.03, name="house")
    box((x, y, h + 0.25), (w + 0.3, 2.3, 0.5), mat("roof" + roof, srgb(roof), 0.7), 0.05, name="roof")
    for wx in (-w / 4, w / 4):
        box((x + wx, y - 1.01, h * 0.55), (0.5, 0.02, 0.5), mat("hwin", (1, 0.85, 0.6), 0.3, emit=(1, 0.8, 0.55), emit_strength=1.5), 0, name="hwin")


def string_lights(x0, x1, y, z, n=9):
    for i in range(n):
        t = i / (n - 1)
        sphere((x0 + (x1 - x0) * t, y, z - 0.12 * math.sin(math.pi * t)), (0.035, 0.035, 0.045),
               mat("fairy", (1, 0.85, 0.5), 0.3, emit=(1, 0.8, 0.45), emit_strength=8), name="fairy")


def rug(x, y, w, d, color="#C98E8E"):
    box((x, y, 0.008), (w, d, 0.016), mat("rug" + color, srgb(color), 0.95), 0.006, name="rug")
    box((x, y, 0.017), (w - 0.16, d - 0.16, 0.004), mat("rugin" + color, tuple(c * 0.85 for c in srgb(color)), 0.95), 0, name="rug_in")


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
            box((wx, 2.36, 1.1), (1.45, 0.2, 0.05), mat("sill", srgb("#EDEAE4"), 0.5), 0.01, name="sill")
            curtain(wx - 0.78, 2.3, 1.95)
        plant(-0.25, 2.36, 1.13, 0.55)
        plant(2.65, 2.36, 1.13, 0.5)
        clock(0.3, 2.48, 3.15)
        notice_board(-3.48, 0.6, 1.9, 1.6, 0.9, 90)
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


def bedroom(city=False):
    box((0, 0, -0.05), (10, 10, 0.1), mat("floor", srgb("#9C7A5E"), 0.6), 0, name="floor")
    box((0, 1.6, 2.0), (10, 0.2, 4.2), mat("wall", srgb("#C9C0D6"), 0.9), 0, name="backwall")
    box((-2.2, 0, 2.0), (0.2, 10, 4.2), mat("wall", srgb("#C9C0D6"), 0.9), 0, name="sidewall")
    # 침대: 머리가 +Y(벽 쪽)
    box((0, 0.2, 0.25), (1.4, 2.4, 0.5), mat("bedframe", srgb("#8C6A4E"), 0.6), 0.03, name="bed")
    box((0, 0.2, 0.55), (1.3, 2.3, 0.18), mat("mattress", srgb("#F2EEE8"), 0.8), 0.06, name="mattress")
    sphere((0, 1.05, 0.72), (0.45, 0.22, 0.12), mat("pillow", srgb("#FFFFFF"), 0.8), name="pillow")
    window(1.0, 1.48, 2.0, 1.1, 1.2, (0.35, 0.45, 0.9) if not city else (0.12, 0.1, 0.3), 2.5)
    if city:  # 창밖 도시 불빛
        rnd = random.Random(11)
        for _ in range(70):
            c = rnd.choice([(1, 0.75, 0.45), (1, 0.3, 0.6), (0.3, 0.85, 1), (1, 0.9, 0.7)])
            box((1.0 + rnd.uniform(-0.5, 0.5), 1.425, 1.45 + rnd.uniform(0, 0.75) ** 1.3), (0.035, 0.005, 0.03),
                mat("citydot%d" % int(c[1] * 10), c, 0.3, emit=c, emit_strength=12), 0, name="citydot")
    string_lights(-1.9, 0.4, 1.47, 2.9)
    rug(0.2, -1.3, 1.8, 1.0, "#D9A3B0")
    bookshelf(-1.8, 1.35, 0.7, 1.4)
    plant(1.9, 1.2, 0.0, 0.9)
    for px, pc in ((-0.4, "#F4B6B6"), (0.05, "#B6D7F4")):
        box((px, 1.49, 2.6), (0.34, 0.02, 0.46), mat("poster" + pc, srgb(pc), 0.8), 0.005, name="poster")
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
    for hx, col, rf in ((-5, "#E8D5BC", "#9A4E3A"), (-1.8, "#D9C2A8", "#5E6E8A"), (1.6, "#EADFCB", "#8A5A3A"), (4.8, "#E0C9B0", "#6E7E5A")):
        house(hx, 5.0, 2.8, 2.3, col, rf)
    for tx in (-3.4, 3.2):
        tree(tx, 3.8, 1.0)
    street_lamp(-1.5, 2.5)
    street_lamp(2.6, 2.5)
    sky(14, (0.62, 0.62, 0.85), (1.0, 0.7, 0.5))
    kit.world((0.95, 0.62, 0.5), 0.8)
    kit.sun((80, 0, 170), 3.0, (1.0, 0.6, 0.4), 3)
    kit.area((0, -4, 3), (0, 0, 1), 200, 4, (1.0, 0.75, 0.6))


def hallway(time="morning"):
    """복도: 왼쪽 창문, 오른쪽 사물함. 카메라는 -Y에서 +Y(복도 안쪽)를 본다."""
    box((0, 4, -0.05), (5, 16, 0.1), mat("floor", srgb("#C49A6C"), 0.45, 0.35), 0, name="floor")
    box((0, 4, 3.6), (5, 16, 0.1), mat("ceiling", srgb("#F1ECE2"), 0.9), 0, name="ceiling")
    box((-2.0, 4, 2.0), (0.2, 16, 4.2), mat("wall", srgb("#E9E1D3"), 0.9), 0, name="leftwall")
    box((2.0, 4, 2.0), (0.2, 16, 4.2), mat("wall", srgb("#E9E1D3"), 0.9), 0, name="rightwall")
    box((0, 12, 2.0), (5, 0.2, 4.2), mat("wall", srgb("#E9E1D3"), 0.9), 0, name="endwall")
    box((-1.88, 4, 0.45), (0.06, 16, 0.9), mat("wainscot", srgb("#A9C3B0"), 0.8), 0, name="wainscot")
    color = (1.0, 0.85, 0.65)  # 모든 장소를 1편 교실의 따뜻한 오후 빛으로 통일
    for wy in (0.5, 3.0, 5.5, 8.0, 10.5):
        bpy_ = __import__("bpy")
        box((-1.89, wy, 1.9), (0.08, 1.7, 1.4), mat("frame", srgb("#EDEAE4"), 0.5), 0.01, name="hw_frame")
        box((-1.84, wy, 1.9), (0.02, 1.55, 1.25), mat("glass", color, 0.3, emit=color, emit_strength=6), 0, name="hw_glass")
    lock = mat("locker", srgb("#7C9CB8"), 0.5, 0.3)
    for ly in [i * 0.55 for i in range(-2, 20)]:
        box((1.75, ly, 0.9), (0.4, 0.52, 1.8), lock, 0.01, name="locker")
        box((1.54, ly + 0.15, 1.0), (0.02, 0.04, 0.12), METAL(), 0.004, name="handle")
    for ly in (0.0, 2.5, 5.0, 7.5, 10.0):
        ceiling_light(0, ly, 3.53)
    for py in (1.75, 4.25, 6.75):
        plant(-1.6, py, 0.0, 0.7)
    box((0, 11.88, 1.15), (1.2, 0.06, 2.3), mat("door", srgb("#9C7350"), 0.6), 0.02, name="door")
    notice_board(-0.9, 11.85, 1.9, 0.6, 0.7)
    notice_board(0.9, 11.85, 1.9, 0.6, 0.7)
    clock(0, 11.86, 2.95, 0.22)
    kit.world((0.75, 0.72, 0.68), 0.55)
    kit.sun((55, 0, -110), 4.0, color, 4)
    kit.area((0, -3, 3.3), (0, 2, 1), 420, 4, (1, 0.95, 0.9))


def library():
    box((0, 0, -0.05), (12, 12, 0.1), mat("floor", srgb("#8C6A4E"), 0.6), 0, name="floor")
    box((0, 2.6, 2.0), (12, 0.2, 4.2), mat("wall", srgb("#E4D9C6"), 0.9), 0, name="backwall")
    for bx in (-2.3, 0, 2.3):
        bookshelf(bx, 2.3, 2.2, 2.4)
    bookshelf(-0.6, 0.55, 2.2, 2.0)  # 주인공들이 책을 꺼내는 책장
    box((0, 2.48, 0.5), (12, 0.06, 1.0), mat("wainscot", srgb("#A9C3B0"), 0.8), 0, name="wainscot")
    rug(-0.6, -0.4, 2.6, 1.4, "#9E6A5E")
    plant(1.0, 0.6, 0.0, 1.0)
    plant(-2.3, 0.6, 0.0, 0.9)
    for lx in (-2.0, 0.6):
        kit.capsule((lx, 0.4, 3.0), (lx, 0.4, 3.8), 0.01, METAL())
        sphere((lx, 0.4, 2.95), (0.2, 0.2, 0.12), mat("pendant", (1, 0.85, 0.6), 0.4, emit=(1, 0.8, 0.5), emit_strength=4), name="pendant")
    clock(3.0, 2.48, 3.4, 0.25)
    window(3.6, 2.45, 2.0, 1.0, 1.6, (1.0, 0.85, 0.65), 5)
    kit.world((0.75, 0.72, 0.68), 0.55)
    kit.sun((55, 0, 160), 4.0, (1.0, 0.85, 0.65), 4)
    kit.area((0, -3.5, 3.5), (0, 0, 1), 450, 5, (1, 0.95, 0.9))


def busstop():
    box((0, 0, -0.05), (20, 20, 0.1), mat("sidewalk", srgb("#CDB79C"), 0.8), 0, name="ground")
    box((0, -3.0, -0.04), (20, 3.0, 0.1), mat("road", srgb("#4A4A50"), 0.8), 0, name="road")
    box((0, 1.0, 2.4), (3.2, 1.4, 0.08), mat("roof", srgb("#C9A27E"), 0.5, 0.2), 0.02, name="roof")
    box((0, 4.2, 0.45), (20, 0.3, 0.9), mat("brick", srgb("#C98E6A"), 0.85), 0.02, name="backwall")
    for sx in (-1.55, 1.55):
        box((sx, 1.0, 1.2), (0.07, 0.07, 2.4), METAL(), 0.005, name="post")
    box((0, 1.3, 0.45), (2.4, 0.4, 0.06), WOOD(), 0.01, name="bench")
    box((2.3, 0.2, 1.3), (0.06, 0.06, 2.6), METAL(), 0.005, name="signpole")
    box((2.3, 0.2, 2.5), (0.5, 0.05, 0.5), mat("sign", srgb("#2E7A4E"), 0.5), 0.02, name="sign")
    for tx in (-4, 4.5):
        tree(tx, 3.5, 1.1)
    for hx, col, rf in ((-5.5, "#E8D5BC", "#9A4E3A"), (-2.2, "#D9C2A8", "#5E6E8A"), (1.6, "#EADFCB", "#8A5A3A"), (5.2, "#E0C9B0", "#6E7E5A")):
        house(hx, 6.5, 2.8, 2.4 + (hx % 2) * 0.4, col, rf)
    sky(14)
    street_lamp(-2.3, 0.3)
    box((1.55, 0.95, 1.5), (0.03, 0.5, 0.7), mat("timetable", srgb("#F6F3EA"), 0.7), 0.01, name="timetable")
    kit.world((0.75, 0.72, 0.68), 0.55)
    kit.sun((55, 0, 160), 4.0, (1.0, 0.85, 0.65), 4)
    kit.area((0, -3.5, 3.5), (0, 0, 1), 450, 5, (1, 0.95, 0.9))


def schoolyard():
    box((0, 0, -0.05), (30, 30, 0.1), mat("dirt", srgb("#C9A882"), 0.9), 0, name="ground")
    box((0, 9, 3.0), (20, 3, 6), mat("building", srgb("#D9CBB6"), 0.8), 0.05, name="school")
    for wx in range(-4, 5):
        for wz in (2.0, 4.0):
            box((wx * 2.0, 7.45, wz), (1.0, 0.05, 0.9), mat("bwin", (0.55, 0.65, 0.8), 0.2), 0, name="bwin")
    for tx in (-5, -2.5, 3, 5.5):
        tree(tx, 5, 1.2)
    clock(0, 7.45, 5.2, 0.45)
    sky(16)
    for gx in (-1.2, 1.2):  # 축구 골대
        kit.capsule((4.5 + gx, 3.2, 0), (4.5 + gx, 3.2, 1.6), 0.05, mat("goal", srgb("#F4F4F2"), 0.4))
    kit.capsule((3.3, 3.2, 1.6), (5.7, 3.2, 1.6), 0.05, mat("goal", srgb("#F4F4F2"), 0.4))
    box((-3.5, 2.5, 0.3), (1.6, 0.4, 0.06), WOOD(), 0.01, name="bench")
    for i in range(-14, 15):
        box((i * 1.0, 6.8, 0.6), (0.06, 0.06, 1.2), mat("fencepost", srgb("#4E6A52"), 0.6), 0, name="fp")
    box((0, 6.8, 1.1), (29, 0.05, 0.06), mat("fencepost", srgb("#4E6A52"), 0.6), 0, name="frail")
    kit.world((0.95, 0.66, 0.5), 0.8)
    kit.sun((78, 0, 170), 3.2, (1.0, 0.62, 0.42), 3)
    kit.area((0, -4, 3), (0, 0, 1), 220, 4, (1.0, 0.78, 0.6))


# ------------------------------------------------------------------ 2026 서울 번화가 (밤, 네온)
FONT_PATH = str(__import__("pathlib").Path(__file__).resolve().parents[1] / "assets" / "fonts" / "BlackHanSans-Regular.ttf")
NEON = {"pink": (1.0, 0.18, 0.55), "cyan": (0.15, 0.85, 1.0), "yellow": (1.0, 0.78, 0.2), "purple": (0.6, 0.3, 1.0),
        "red": (1.0, 0.2, 0.15), "green": (0.3, 1.0, 0.5), "white": (1.0, 0.95, 0.9), "orange": (1.0, 0.5, 0.15)}


def neon_text(text, loc, size=0.5, color="pink", strength=12, rot_z=0.0, vertical=False):
    bpy_ = __import__("bpy")
    font = bpy_.data.fonts.get("BlackHanSans") or bpy_.data.fonts.load(FONT_PATH)
    font.name = "BlackHanSans"
    chars = list(text) if vertical else [text]
    c = NEON[color]
    m = mat("neon_" + color, c, 0.4, emit=c, emit_strength=strength)
    for i, t in enumerate(chars):
        bpy_.ops.object.text_add(location=(loc[0], loc[1], loc[2] - i * size * 1.05), rotation=(math.radians(90), 0, math.radians(rot_z)))
        o = bpy_.context.object
        o.data.body = t
        o.data.font = font
        o.data.size = size
        o.data.extrude = 0.01
        o.data.align_x = "CENTER"
        o.data.align_y = "CENTER"
        o.data.materials.append(m)


def sign_board(x, y, z, w, h, color, text=None, bg="#1A1A22", text_color="white", strength=10, vertical=False):
    """간판: 어두운 판 + 빛나는 테두리 + 빛나는 글자."""
    c = NEON[color]
    box((x, y + 0.03, z), (w, 0.08, h), mat("signbg" + bg, srgb(bg), 0.5), 0.01, name="sign_bg")
    edge = mat("neon_" + color, c, 0.4, emit=c, emit_strength=strength)
    t = 0.035
    for dz in (h / 2, -h / 2):
        box((x, y - 0.02, z + dz), (w, 0.03, t), edge, 0, name="sign_edge")
    for dx in (w / 2, -w / 2):
        box((x + dx, y - 0.02, z), (t, 0.03, h), edge, 0, name="sign_edge")
    if text:
        size = min(h * 0.62, w / max(1, len(text)) * 0.95) if not vertical else min(w * 0.7, h / max(1, len(text)) * 0.9)
        top = z + (h / 2 - size * 0.6) if vertical else z
        neon_text(text, (x, y - 0.03, top), size, text_color, strength + 2, vertical=vertical)


def lit_windows(x, y, z0, w, h, seed=0, warm_ratio=0.6, density=0.55):
    rnd = random.Random(seed)
    cols, rows = max(1, int(w / 0.7)), max(1, int(h / 0.9))
    for i in range(cols):
        for j in range(rows):
            if rnd.random() > density:
                continue
            c = (1.0, 0.78, 0.5) if rnd.random() < warm_ratio else (0.7, 0.85, 1.0)
            wx = x - w / 2 + (i + 0.5) * w / cols
            wz = z0 + (j + 0.5) * h / rows
            box((wx, y - 0.02, wz), (w / cols * 0.6, 0.02, h / rows * 0.55),
                mat("bwin%d" % (c[0] > 0.9), c, 0.3, emit=c, emit_strength=rnd.uniform(0.35, 1.0)), 0, name="bwin")


def city_block(y=6.0, seed=1, x_range=(-9, 9), signs=True):
    """뒤쪽 빌딩 줄: 불 켜진 창문, 세로 네온 간판, 1층 가게 불빛, 전광판."""
    rnd = random.Random(seed)
    words = ["카페", "노래방", "PC방", "편의점", "치킨", "서점", "약국", "24시", "포토", "떡볶이", "OPEN", "코인노래"]
    colors = ["pink", "cyan", "yellow", "purple", "red", "green", "orange"]
    x = x_range[0]
    while x < x_range[1]:
        w = rnd.uniform(2.2, 3.6)
        h = rnd.uniform(6, 14)
        bc = rnd.choice(["#2A2D3A", "#33303A", "#262B36", "#3A3540", "#2E3440"])
        box((x + w / 2, y + 1.5, h / 2), (w - 0.1, 3, h), mat("bldg" + bc, srgb(bc), 0.7), 0.02, name="bldg")
        lit_windows(x + w / 2, y, 3.2, w - 0.6, h - 3.6, seed=int(x * 13 + seed))
        # 1층 가게: 따뜻한 쇼윈도
        shop = (1.0, 0.62, 0.3) if rnd.random() < 0.7 else (0.5, 0.75, 1.0)
        box((x + w / 2, y - 0.02, 1.1), (w - 0.5, 0.03, 1.6), mat("shopwin%d" % (shop[0] > 0.9), shop, 0.3, emit=shop, emit_strength=0.9), 0, name="shopwin")
        if signs:
            col = rnd.choice(colors)
            sign_board(x + w / 2, y - 0.05, 2.35, w - 0.4, 0.6, col, rnd.choice(words), text_color=col, strength=4)
            if rnd.random() < 0.75:  # 세로 간판
                wd = rnd.choice(words)
                vh = 0.55 * len(wd) + 0.3
                sign_board(x + w - 0.35, y - 0.25, 3.3 + vh / 2 + rnd.uniform(0, 2), 0.55, vh, rnd.choice(colors), wd, vertical=True, strength=4)
        x += w


def led_billboard(x, y, z, w=3.2, h=1.8, seed=0):
    rnd = random.Random(seed)
    box((x, y + 0.05, z), (w + 0.2, 0.12, h + 0.2), mat("bbframe", srgb("#15161C"), 0.4), 0.02, name="bb_frame")
    n = 6
    for i in range(n):  # 세로 그라데이션 띠 (광고 화면 느낌)
        t = i / (n - 1)
        c = (0.35 + 0.65 * t, 0.15 + 0.2 * rnd.random(), 1.0 - 0.6 * t)
        box((x, y - 0.02, z - h / 2 + h * (i + 0.5) / n), (w, 0.02, h / n + 0.002), mat("bb%d" % i, c, 0.3, emit=c, emit_strength=2.5), 0, name="bb")


def street_lamp_city(x, y, h=4.2, color=(1.0, 0.82, 0.55)):
    kit.capsule((x, y, 0), (x, y, h), 0.06, mat("lamppost2", srgb("#2A2D35"), 0.4, 0.5))
    kit.capsule((x, y, h), (x + 0.7, y, h + 0.1), 0.04, mat("lamppost2", srgb("#2A2D35"), 0.4, 0.5))
    sphere((x + 0.75, y, h), (0.18, 0.18, 0.08), mat("lamphead", color, 0.3, emit=color, emit_strength=14), name="lamphead")
    kit.point((x + 0.75, y, h - 0.2), 220, color, 0.3)


def downtown(time="night", crosswalk=False, seed=3, rim=("pink", "cyan")):
    """2026 서울 번화가 밤거리. 젖은 바닥에 네온이 비친다. 인물은 y≈0, 카메라는 -Y에서 본다."""
    # 젖은 보도 / 도로 (거칠기 낮게 → 불빛 반사)
    box((0, 3, -0.05), (40, 10, 0.1), mat("wetpave", srgb("#3A3A42"), 0.12, 0.6), 0, name="sidewalk")
    box((0, -3.5, -0.06), (40, 5, 0.1), mat("wetroad", srgb("#22232A"), 0.08, 0.6), 0, name="road")
    if crosswalk:
        for i in range(-6, 7):
            box((i * 0.75, -0.4, 0.0), (0.45, 4.6, 0.012), mat("stripe", srgb("#E8E6E0"), 0.25), 0, name="stripe")
    box((0, 1.6, 0.06), (40, 0.25, 0.12), mat("curb", srgb("#6A6A72"), 0.5), 0.01, name="curb")
    city_block(8.0, seed, (-12, 12))
    city_block(15, seed + 7, (-18, 18))
    led_billboard(-2.8, 7.7, 6.0, 3.4, 1.9, seed)
    led_billboard(4.0, 14.7, 9.0, 4.0, 2.2, seed + 1)
    for lx in (-4.2, 4.6):
        street_lamp_city(lx, 1.9)
    # 하늘: 블루아워
    if time == "dusk":
        sky(26, (0.18, 0.22, 0.48), (0.95, 0.5, 0.45))
        kit.world((0.25, 0.25, 0.42), 0.45)
    else:
        sky(26, (0.05, 0.06, 0.16), (0.32, 0.18, 0.35))
        kit.world((0.1, 0.1, 0.2), 0.35)
    # 인물 조명: 앞쪽 따뜻한 키 + 뒤쪽 네온 림라이트 두 색
    kit.area((-1.5, -3.2, 2.6), (0, 0, 1.1), 230, 2.5, (1.0, 0.85, 0.7))
    kit.area((-2.2, 2.0, 2.2), (0, 0, 1.2), 260, 1.2, NEON[rim[0]])
    kit.area((2.2, 2.0, 2.2), (0, 0, 1.2), 240, 1.2, NEON[rim[1]])


def shop_interior(kind="bookstore", seed=5):
    """번화가 가게 안 (서점/카페): 따뜻한 실내 조명 + 뒤쪽 통유리 너머 네온 거리."""
    box((0, 0, -0.05), (12, 12, 0.1), mat("woodfloor", srgb("#8A6446"), 0.35, 0.3), 0, name="floor")
    box((0, 0, 3.6), (12, 12, 0.1), mat("ceiling2", srgb("#2A2420"), 0.8), 0, name="ceiling")
    # 통유리(거의 투명): 프레임만
    for fx in (-3, -1, 1, 3):
        box((fx, 2.6, 1.8), (0.08, 0.08, 3.6), mat("mullion", srgb("#1E1E22"), 0.4), 0, name="mullion")
    box((0, 2.6, 0.15), (12, 0.12, 0.3), mat("mullion", srgb("#1E1E22"), 0.4), 0, name="sill")
    # 유리 바깥 거리
    box((0, 6, -0.06), (40, 8, 0.1), mat("wetpave", srgb("#3A3A42"), 0.12, 0.6), 0, name="outside")
    city_block(9.0, seed, (-12, 12))
    sky(20, (0.05, 0.06, 0.16), (0.32, 0.18, 0.35))
    if kind == "bookstore":
        bookshelf(-1.9, 1.3, 1.6, 2.2, 0)
        bookshelf(1.9, 1.3, 1.6, 2.2, 0)
    else:  # cafe
        box((0, 2.2, 0.9), (6, 0.5, 0.05), WOOD(), 0.02, name="window_bar")  # 창가 바 테이블
        for cx in (-2, -0.6, 1.4):
            cup(cx, 2.2, 0.925)
    for lx in (-1.8, 0, 1.8):  # 따뜻한 펜던트 조명
        kit.capsule((lx, 0.6, 2.8), (lx, 0.6, 3.55), 0.008, METAL())
        sphere((lx, 0.6, 2.75), (0.17, 0.17, 0.14), mat("pendant2", (1, 0.78, 0.45), 0.3, emit=(1, 0.75, 0.4), emit_strength=4), name="pendant")
        kit.point((lx, 0.6, 2.55), 70, (1, 0.75, 0.45), 0.15)
    plant(-2.2, 2.2, 0.0, 1.0)
    string_lights(-3, 3, 2.5, 3.3, 15)
    kit.world((0.1, 0.1, 0.2), 0.3)
    kit.area((-1.2, -3.0, 2.6), (0, 0, 1.1), 260, 2.5, (1.0, 0.85, 0.7))
    kit.area((0, 2.4, 2.2), (0, 0, 1.2), 160, 2.0, NEON["purple"])


# ------------------------------------------------------------------ 홍대 (단순하고 장난감 같은 느낌)
def _win(x, y, z, w, h, color=(1.0, 0.8, 0.5), strength=0.6, arch=False):
    box((x, y - 0.02, z), (w, 0.04, h), mat("hwin%.2f" % color[2], color, 0.5, emit=color, emit_strength=strength), 0.0, name="win")
    if arch:
        sphere((x, y - 0.02, z + h / 2), (w / 2, 0.02, w / 2), mat("hwin%.2f" % color[2], color, 0.5, emit=color, emit_strength=strength), name="arch")


def _bldg(x, y, w, h, color, d=2.0):
    box((x, y + d / 2, h / 2), (w, d, h), mat("bd" + color, srgb(color), 0.9, 0.1), 0.04, name="bldg")
    box((x, y + d / 2, h + 0.06), (w + 0.12, d + 0.12, 0.12), mat("trim", srgb("#3A3440"), 0.8), 0.02, name="trim")


def namsan_tower(x, y, s=1.0):
    """남산타워: 산 위에 하얀 기둥 + 둥근 전망대 + 빨간 안테나, 불이 켜진 모습."""
    sphere((x, y + 4, 0), (9 * s, 3 * s, 4.2 * s), mat("hill", srgb("#1E2A44"), 1.0), name="hill")
    base = 4.0 * s
    glow = mat("tower", srgb("#F4EEE6"), 0.5, emit=(1, 0.95, 0.85), emit_strength=1.2)
    kit.capsule((x, y, base), (x, y, base + 4.2 * s), 0.18 * s, glow)
    sphere((x, y, base + 4.3 * s), (0.75 * s, 0.75 * s, 0.32 * s), glow, name="deck")
    sphere((x, y, base + 4.75 * s), (0.5 * s, 0.5 * s, 0.22 * s), mat("deck2", srgb("#8FD3FF"), 0.4, emit=(0.5, 0.8, 1), emit_strength=3), name="deck2")
    kit.capsule((x, y, base + 4.9 * s), (x, y, base + 6.6 * s), 0.07 * s, mat("antenna", (1, 0.2, 0.2), 0.4, emit=(1, 0.15, 0.1), emit_strength=4))


def hongdae(seed=1, tower_x=0.6, sign_set=0):
    """홍대 걷고싶은거리 느낌: 낮은 건물마다 다른 색과 모양, 가운데 골목 너머로 남산타워."""
    # 바닥: 무광 보도블록(반사 없음) + 차도 + 연석
    box((0, 3, -0.05), (40, 12, 0.1), mat("hpave", srgb("#8E8796"), 0.95, 0.1), 0, name="pave")
    box((0, -9.0, -0.06), (60, 16, 0.1), mat("hroad", srgb("#4A4652"), 0.95, 0.1), 0, name="road")
    box((0, -1.0, 0.04), (40, 0.2, 0.08), mat("hcurb", srgb("#B8B2BE"), 0.9), 0.01, name="curb")
    for i in range(-12, 13):  # 차선
        box((i * 1.6, -3.2, 0.0), (0.8, 0.12, 0.01), mat("lane", srgb("#E8E0C8"), 0.9), 0, name="lane")
    # 하늘 + 달 + 남산타워
    sky(40, (0.06, 0.08, 0.22), (0.34, 0.22, 0.42))
    sphere((-3.2, 38, 19), (1.0, 0.2, 1.0), mat("moon", (1, 0.97, 0.85), 0.5, emit=(1, 0.95, 0.8), emit_strength=3), name="moon")
    namsan_tower(tower_x, 30, 1.6)
    # 골목 끝 작은 건물들
    rnd = random.Random(seed)
    for bx, col in ((-2.6, "#F2C14E"), (-0.6, "#9B7FD1"), (1.6, "#5FB7A8"), (3.4, "#E07A7A")):
        h = rnd.uniform(2.2, 3.4)
        _bldg(bx, 13, 1.9, h, col)
        for k in range(2):
            _win(bx + (k - 0.5) * 0.8, 13, h * 0.6, 0.45, 0.5, (1, 0.82, 0.55), 1.0)
    pal = rnd.sample(["#B4553E", "#F4B6C2", "#7CCFB8", "#F2C14E", "#9BB7E8", "#C9A2E0", "#F29E6B"], 3)
    signs = [("카페", "pink", "LIVE", "cyan", "노래방", "yellow"), ("디저트", "orange", "BAR", "purple", "코인노래", "green")][sign_set % 2]
    # 왼쪽 1: 빨간 벽돌 3층, 아치 창문, 옥상 물탱크
    _bldg(-5.4, 3.4, 2.6, 5.2, pal[0])
    for row in range(3):
        for col in (-0.7, 0, 0.7):
            _win(-5.4 + col, 3.4, 1.1 + row * 1.5, 0.4, 0.6, (1, 0.8, 0.5), 1.1, arch=True)
    kit.capsule((-5.0, 4.0, 5.3), (-5.0, 4.0, 6.0), 0.35, mat("tank", srgb("#4F8FC9"), 0.7))
    # 왼쪽 2: 파스텔 분홍 카페, 줄무늬 차양, 큰 통유리
    _bldg(-2.5, 3.0, 2.8, 3.6, pal[1])
    box((-2.5, 2.98, 0.85), (2.3, 0.04, 1.5), mat("cafeglass", (1, 0.85, 0.6), 0.3, emit=(1, 0.7, 0.4), emit_strength=0.7), 0, name="glass")
    for k in range(7):
        box((-3.75 + k * 0.42, 2.7, 1.9), (0.42, 0.7, 0.08), mat("awn%d" % (k % 2), srgb("#E84A6F" if k % 2 else "#FFFFFF"), 0.8), 0.01, name="awning", rot=(math.radians(-25), 0, 0))
    sign_board(-2.5, 2.95, 2.75, 1.6, 0.5, signs[1], signs[0], bg="#3A2030")
    _win(-3.1, 3.0, 3.1, 0.5, 0.5, (1, 0.8, 0.5)); _win(-1.9, 3.0, 3.1, 0.5, 0.5, (1, 0.8, 0.5))
    # 오른쪽 1: 민트색, 동그란 창, 세로 간판
    _bldg(2.6, 3.0, 2.6, 4.6, pal[2])
    sphere((2.6, 2.97, 3.3), (0.55, 0.03, 0.55), mat("roundwin", (0.75, 0.9, 1), 0.3, emit=(0.7, 0.88, 1), emit_strength=0.6), name="round")
    box((2.6, 2.97, 0.85), (1.8, 0.04, 1.3), mat("cafeglass", (1, 0.85, 0.6), 0.3, emit=(1, 0.7, 0.4), emit_strength=0.7), 0, name="glass")
    sign_board(1.45, 2.85, 2.4, 0.45, 1.8, signs[5], signs[4], vertical=True)
    # 오른쪽 2: 까만 공연장 건물, 알록달록 그래피티 판, LIVE 네온
    _bldg(5.3, 3.4, 2.6, 4.0, "#2E2B36")
    for k in range(9):
        c = rnd.choice(["#FF5DA2", "#4FD1FF", "#FFD84D", "#7CFF8A", "#B07CFF"])
        box((4.3 + rnd.uniform(0, 2.0), 3.36, rnd.uniform(0.4, 1.8)), (rnd.uniform(0.3, 0.7), 0.03, rnd.uniform(0.2, 0.5)),
            mat("graf" + c, srgb(c), 0.7), 0.0, name="graffiti")
    sign_board(5.3, 3.35, 3.0, 1.4, 0.55, signs[3], signs[2])
    # 거리 소품: 가로등, 가로수, 골목 위 전구줄
    for lx in (-3.9, 4.0):
        street_lamp(lx, 1.6, 3.2)
        kit.point((lx, 1.6, 3.0), 120, (1, 0.8, 0.5), 0.2)
    tree(-7.2, 2.4, 1.1)
    tree(7.4, 2.4, 1.0)
    string_lights(-1.1, 1.3, 3.6, 3.4, 9)
    string_lights(-1.1, 1.3, 6.0, 3.0, 9)
    # 조명: 밝은 주변광으로 그림자를 부드럽고 단순하게
    kit.world((0.07, 0.09, 0.25), 1.0)
    kit.area((-1.5, -4.0, 4.0), (0, 2, 1.2), 500, 6, (1.0, 0.88, 0.75))
    kit.area((0, -1, 6), (0, 3, 0), 300, 8, (0.7, 0.7, 1.0))


# ------------------------------------------------------------------ 밤거리 장면별 배경 (단순한 그림체용)
# 인물은 y≈-4.6, 카메라는 (0,-7.5,1.1)에서 +Y를 본다.
def _night(tower_x=0.8, tower=True, pave="#8E8796"):
    box((0, 0, -0.05), (60, 40, 0.1), mat("npave" + pave, srgb(pave), 0.95, 0.1), 0, name="pave")
    sky(40, (0.06, 0.08, 0.22), (0.34, 0.22, 0.42))
    sphere((-3.2, 38, 19), (1.0, 0.2, 1.0), mat("moon", (1, 0.97, 0.85), 0.5, emit=(1, 0.95, 0.8), emit_strength=3), name="moon")
    if tower:
        namsan_tower(tower_x, 30, 1.6)
    kit.world((0.07, 0.09, 0.25), 1.0)
    kit.area((-1.5, -9.0, 4.0), (0, -2, 1.2), 600, 6, (1.0, 0.88, 0.75))
    kit.area((0, -3, 6), (0, 0, 0), 300, 8, (0.7, 0.7, 1.0))


def _shop_row(y, seed, x_range=(-7, 7)):
    """뒤쪽 낮은 가게 줄 (색만 다른 단순한 상자)."""
    rnd = random.Random(seed)
    x = x_range[0]
    while x < x_range[1]:
        w = rnd.uniform(1.8, 2.8)
        h = rnd.uniform(2.4, 4.2)
        _bldg(x + w / 2, y, w - 0.1, h, rnd.choice(["#F4B6C2", "#7CCFB8", "#F2C14E", "#9BB7E8", "#C9A2E0", "#F29E6B", "#B4553E"]))
        for k in range(int(w // 0.8)):
            _win(x + 0.5 + k * 0.8, y, h * 0.65, 0.4, 0.5, (1, 0.82, 0.55))
        x += w


def academy_street(seed=2):
    """학원가: 세로로 쌓인 학원 간판들이 붙은 큰 건물."""
    _night(1.6)
    _bldg(-1.6, 1.5, 4.2, 6.2, "#D8D2C8")
    for row in range(4):
        for col in range(4):
            _win(-3.0 + col * 0.95, 1.5, 2.0 + row * 1.1, 0.6, 0.7, (1.0, 0.95, 0.75), 0.8)
    sign_board(-1.6, 1.44, 4.75, 3.0, 0.6, "cyan", "수학학원", bg="#1E2340")
    sign_board(-1.6, 1.44, 1.25, 3.6, 0.55, "pink", "영어학원 · 독서실", bg="#3A1E30")
    box((-1.6, 1.44, 0.45), (1.4, 0.05, 0.9), mat("door", srgb("#F6E6C8"), 0.6), 0, name="door")
    _bldg(3.2, 0.2, 2.6, 4.0, "#7CCFB8")
    sign_board(3.2, 0.15, 3.0, 1.6, 0.5, "yellow", "분식", bg="#3A2A20")
    _shop_row(6, seed)
    street_lamp(2.0, -2.6, 3.2)


def crosswalk_street(seed=3):
    """횡단보도: 발밑의 흰 줄무늬 + 보행자 신호등, 길 건너 가게들."""
    _night(-0.6)
    box((0, -4.0, -0.04), (60, 6.0, 0.1), mat("croad", srgb("#4A4652"), 0.95, 0.1), 0, name="road")
    for i in range(-7, 8):
        box((i * 0.6, -4.0, 0.02), (0.36, 5.4, 0.02), mat("stripe2", srgb("#F2F0EA"), 0.9), 0, name="stripe")
    box((0, -0.9, 0.06), (60, 0.25, 0.12), mat("hcurb", srgb("#B8B2BE"), 0.9), 0.01, name="curb")
    # 보행자 신호등 (초록 사람)
    kit.capsule((2.2, -1.2, 0), (2.2, -1.2, 2.6), 0.05, mat("pole", srgb("#3E4450"), 0.5))
    box((2.2, -1.25, 2.3), (0.4, 0.25, 0.75), mat("sigbox", srgb("#2A2A30"), 0.6), 0.03, name="sigbox")
    box((2.2, -1.39, 2.48), (0.26, 0.02, 0.26), mat("sigred", srgb("#5A2222"), 0.6), 0.01, name="red")
    box((2.2, -1.39, 2.14), (0.26, 0.02, 0.26), mat("siggreen", srgb("#4CFF8A"), 0.6, emit=(0.3, 1, 0.5), emit_strength=3), 0.01, name="green")
    _shop_row(1.5, seed)
    _shop_row(7, seed + 1)
    for lx in (-4.0, 4.4):
        street_lamp(lx, -0.6, 3.2)


def convenience_store(seed=4):
    """편의점 앞: 하얀 건물 + 초록·파랑 띠 간판, 진열대가 보이는 통유리, 파라솔 테이블."""
    _night(2.6, pave="#9A94A2")
    box((-0.4, 0.0, 1.7), (6.0, 1.6, 3.4), mat("cvwall", srgb("#F4F4F0"), 0.9), 0.03, name="cv")
    box((-0.4, -0.82, 3.05), (6.0, 0.08, 0.5), mat("cvband1", srgb("#2FB37A"), 0.8), 0, name="band")
    box((-0.4, -0.82, 2.72), (6.0, 0.08, 0.16), mat("cvband2", srgb("#2F6FD6"), 0.8), 0, name="band2")
    neon_text("편의점 24", (-0.4, -0.88, 3.05), 0.36, "white", 4)
    box((-1.0, -0.82, 1.15), (4.2, 0.04, 2.0), mat("cvglass", srgb("#DDEFF6"), 0.4, emit=(0.9, 0.97, 1), emit_strength=0.8), 0, name="glass")
    rnd = random.Random(seed)
    for row in range(3):  # 유리 너머 진열대 상품
        for k in range(14):
            c = rnd.choice(["#E84A6F", "#F2C14E", "#4FA3E8", "#7CCF6B", "#F29E6B", "#B07CFF"])
            box((-2.9 + k * 0.27, -0.86, 0.45 + row * 0.55), (0.2, 0.03, 0.3), mat("goods" + c, srgb(c), 0.8), 0, name="goods")
    box((1.95, -0.82, 1.0), (1.0, 0.05, 2.0), mat("cvdoor", srgb("#CFE8F2"), 0.4), 0, name="door")
    # 파라솔 테이블 + 아이스크림 냉동고
    kit.capsule((-3.4, -2.2, 0), (-3.4, -2.2, 2.0), 0.03, mat("pole", srgb("#3E4450"), 0.5))
    sphere((-3.4, -2.2, 2.0), (0.9, 0.9, 0.22), mat("parasol", srgb("#2FB37A"), 0.8), name="parasol")
    box((-3.4, -2.2, 0.72), (0.8, 0.8, 0.05), mat("ptable", srgb("#F4F4F0"), 0.8), 0.01, name="ptable")
    box((3.4, -1.2, 0.45), (1.1, 0.7, 0.9), mat("freezer", srgb("#F4F4F0"), 0.8), 0.04, name="freezer")
    box((3.4, -1.56, 0.6), (0.9, 0.02, 0.4), mat("freezerlogo", srgb("#E84A6F"), 0.8), 0, name="logo")
    _shop_row(7, seed)


def bus_stop_night(seed=5, bus=False):
    """버스 정류장: 지붕 있는 쉼터 + 벤치 + 정류장 표지판, 뒤로 가게들. bus=True면 뒤에 버스가 서 있다."""
    _night(-1.4)
    if bus:
        body = mat("busbody", srgb("#3FA66B"), 0.6)
        box((1.2, -1.7, 1.45), (7.0, 1.6, 2.5), body, 0.12, name="bus")
        box((1.2, -2.52, 2.0), (6.4, 0.04, 0.8), mat("buswin", srgb("#BFE3F2"), 0.3, emit=(0.9, 0.97, 1), emit_strength=0.6), 0, name="buswin")
        box((1.2, -2.52, 0.55), (7.0, 0.04, 0.25), mat("busband", srgb("#F2F0EA"), 0.6), 0, name="busband")
        for wx in (-1.3, 3.6):
            kit.capsule((wx, -2.0, 0.32), (wx, -1.4, 0.32), 0.3, mat("tire", srgb("#22222A"), 0.9))
        sign_board(-1.6, -2.56, 2.75, 1.4, 0.32, "cyan", "472", bg="#1A1A22")
    box((0, -2.6, -0.04), (60, 1.2, 0.1), mat("croad", srgb("#4A4652"), 0.95, 0.1), 0, name="road_edge")
    frame = mat("shelter", srgb("#3E5A8A"), 0.6)
    for x in (-1.6, 1.6):
        box((x, -3.2, 1.2), (0.1, 0.1, 2.4), frame, 0.01, name="post")
    box((0, -3.5, 2.45), (3.6, 1.0, 0.1), frame, 0.02, name="roof")
    box((0, -2.9, 1.3), (3.2, 0.04, 1.8), mat("shglass", srgb("#BFD9EE"), 0.4), 0, name="backglass")
    box((-0.9, -2.92, 1.4), (1.0, 0.03, 1.3), mat("ad", srgb("#F4B6C2"), 0.8, emit=(1, 0.8, 0.85), emit_strength=0.8), 0, name="ad")
    neon_text("버스", (-0.9, -2.96, 1.45), 0.3, "pink", 4)
    box((0.6, -3.15, 0.45), (1.8, 0.4, 0.06), mat("bench", srgb("#C98E5A"), 0.8), 0.01, name="bench")
    # 정류장 표지판
    kit.capsule((1.25, -3.9, 0), (1.25, -3.9, 2.7), 0.04, mat("pole", srgb("#3E4450"), 0.5))
    sphere((1.25, -3.93, 2.75), (0.3, 0.05, 0.3), mat("busstopsign", srgb("#2F6FD6"), 0.8), name="sign")
    neon_text("B", (1.25, -3.99, 2.75), 0.3, "white", 4)
    box((1.25, -3.95, 1.9), (0.5, 0.03, 0.6), mat("routes", srgb("#F2F0EA"), 0.8), 0, name="routes")
    _shop_row(2.0, seed)
    _shop_row(8, seed + 2)


def room_night(seed=7, morning=False):
    """서아 방 (밤): 창밖 달과 도시 불빛, 침대, 책상 스탠드, 전구 줄. morning=True면 아침 햇살."""
    box((0, 0, -0.05), (20, 20, 0.1), mat("rfloor", srgb("#C9A27E"), 0.8), 0, name="floor")
    box((0, -1.9, 5.0), (14, 0.2, 10.0), mat("rwall", srgb("#C7BCE0"), 0.9), 0, name="backwall")
    box((0, -2.02, 3.0), (2.6, 0.06, 2.0), mat("rframe", srgb("#F2EEE8"), 0.6), 0.01, name="winframe")
    if morning:
        box((0, -2.06, 3.0), (2.4, 0.04, 1.8), mat("rskyday", srgb("#9BD6F5"), 0.5, emit=(0.75, 0.9, 1), emit_strength=1.2), 0, name="winsky")
        sphere((0.6, -2.1, 3.4), (0.26, 0.03, 0.26), mat("sun", (1, 0.95, 0.7), 0.5, emit=(1, 0.92, 0.6), emit_strength=6), name="sun")
        box((1.6, -2.0, 1.9), (0.7, 0.05, 1.5), mat("mirrorframe", srgb("#F2D6E0"), 0.5), 0.03, name="mirror_frame")
        box((1.6, -2.04, 1.9), (0.56, 0.02, 1.34), mat("mirror", srgb("#CFE3EE"), 0.05, 0.9), 0, name="mirror")
    else:
        box((0, -2.06, 3.0), (2.4, 0.04, 1.8), mat("rsky", srgb("#1F2552"), 0.9), 0, name="winsky")
        sphere((0.6, -2.1, 3.4), (0.22, 0.03, 0.22), mat("moon", (1, 0.97, 0.85), 0.5, emit=(1, 0.95, 0.8), emit_strength=3), name="moon")
    rnd = random.Random(seed)
    for _ in range(26 if not morning else 0):
        c = rnd.choice([(1, 0.8, 0.5), (1, 0.45, 0.7), (0.4, 0.85, 1)])
        box((rnd.uniform(-1.1, 1.1), -2.09, rnd.uniform(2.2, 2.9)), (0.06, 0.01, 0.05),
            mat("rdot%d" % int(c[1] * 10), c, 0.3, emit=c, emit_strength=4), 0, name="citydot")
    box((0, -2.05, 3.0), (0.05, 0.03, 1.8), mat("rframe", srgb("#F2EEE8"), 0.6), 0, name="winbar")
    # 침대 (왼쪽)
    box((-2.2, -2.9, 0.3), (2.0, 1.8, 0.6), mat("rbed", srgb("#8C6A4E"), 0.6), 0.03, name="bed")
    box((-2.2, -2.9, 0.68), (1.9, 1.7, 0.2), mat("rblanket", srgb("#F2A7B5"), 0.85), 0.06, name="blanket")
    sphere((-2.6, -2.3, 0.85), (0.4, 0.25, 0.14), mat("rpillow", srgb("#FFFFFF"), 0.8), name="pillow")
    # 책상 + 스탠드 (오른쪽)
    box((2.2, -2.5, 0.75), (1.8, 0.8, 0.08), mat("rdesk", srgb("#E8D6BC"), 0.6), 0.01, name="desk")
    for dx in (-0.8, 0.8):
        box((2.2 + dx, -2.5, 0.37), (0.08, 0.7, 0.74), mat("rdesk", srgb("#E8D6BC"), 0.6), 0, name="leg")
    kit.capsule((2.7, -2.4, 0.8), (2.7, -2.4, 1.3), 0.025, mat("pole", srgb("#3E4450"), 0.5))
    sphere((2.6, -2.4, 1.35), (0.18, 0.18, 0.12), mat("lampshade", (1, 0.8, 0.55), 0.6, emit=(1, 0.75, 0.45), emit_strength=4), name="lamp")
    book_stack(1.8, -2.5, 0.8, n=3, seed=seed)
    string_lights(-3.5, 3.5, -1.98, 4.4, n=12)
    for px, pc in ((-1.7, "#F4D06F"), (1.6, "#9BD3C0")):
        box((px, -1.98, 3.1), (0.55, 0.02, 0.75), mat("poster" + pc, srgb(pc), 0.8), 0.005, name="poster")
    if morning:
        kit.world((0.85, 0.88, 0.95), 0.8)
        kit.area((0, -7, 4), (0, -2, 1.2), 520, 6, (1.0, 0.95, 0.85))
        kit.area((0, -1.5, 3.0), (0, -1, 0.3), 150, 2.4, (1.0, 0.92, 0.75))
        return
    kit.world((0.08, 0.08, 0.2), 0.35)
    kit.area((0, -7, 4), (0, -2, 1.2), 200, 6, (0.75, 0.78, 1.0))
    kit.point((2.4, -3.0, 1.6), 120, (1.0, 0.68, 0.38), 0.25)


def classroom_day(seed=8):
    """낮 교실: 칠판, 창문 밖 파란 하늘, 시계, 뒤쪽 책상 줄."""
    box((0, 0, -0.05), (20, 20, 0.1), mat("cfloor", srgb("#C9A27A"), 0.8), 0, name="floor")
    box((0, -1.6, 5.0), (14, 0.2, 10.0), mat("cwall", srgb("#F0E9DA"), 0.9), 0, name="backwall")
    box((0, -1.72, 0.5), (14, 0.05, 1.0), mat("cwain", srgb("#A9C9B4"), 0.8), 0, name="wainscot")
    box((-1.4, -1.74, 2.9), (3.6, 0.06, 1.6), mat("cframe", srgb("#8A6038"), 0.5), 0.01, name="board_frame")
    box((-1.4, -1.78, 2.9), (3.4, 0.03, 1.4), mat("cboard", srgb("#2F5A45"), 0.95), 0, name="board")
    for wx in (2.0, 3.6):
        box((wx, -1.74, 3.0), (1.3, 0.05, 1.6), mat("cwframe", srgb("#FFFFFF"), 0.6), 0.01, name="winframe")
        box((wx, -1.77, 3.0), (1.15, 0.03, 1.45), mat("csky", srgb("#8FD0F2"), 0.5, emit=(0.7, 0.9, 1), emit_strength=0.5), 0, name="sky")
    clock(0.9, -1.74, 3.25, 0.26)
    for dx in (-3.2, -1.6, 1.6, 3.2):
        box((dx, -2.8, 0.72), (1.1, 0.7, 0.06), mat("cdesk", srgb("#D9B98E"), 0.6), 0.01, name="desk")
        box((dx, -2.8, 0.36), (1.0, 0.6, 0.7), mat("cdeskleg", srgb("#7D8A99"), 0.6), 0.02, name="desk_base")
    kit.world((0.85, 0.85, 0.85), 0.8)
    kit.area((0, -7, 4), (0, -2, 1.2), 600, 6, (1.0, 0.97, 0.92))


def _hall_base(wall, floor="#C9A27A", seed=0):
    box((0, 0, -0.05), (20, 20, 0.1), mat("hfloor" + floor, srgb(floor), 0.7), 0, name="floor")
    box((0, -1.6, 5.0), (14, 0.2, 10.0), mat("hwall" + wall, srgb(wall), 0.9), 0, name="backwall")


def bunting(x0, x1, y, z, seed=0):
    """축제 삼각 깃발 줄."""
    rnd = random.Random(seed)
    n = int((x1 - x0) / 0.42)
    for i in range(n):
        x = x0 + i * 0.42
        c = rnd.choice(["#F25C7A", "#F2C14E", "#5CC6F2", "#7CD992", "#B38CF2"])
        zz = z - 0.18 * math.sin(math.pi * i / max(1, n - 1))
        box((x, y, zz - 0.14), (0.3, 0.02, 0.28), mat("flag" + c, srgb(c), 0.7), 0, name="flag", rot=(0, math.radians(45), 0))


def balloons(x, y, z, seed=0):
    rnd = random.Random(seed)
    for i in range(3):
        c = rnd.choice(["#F25C7A", "#F2C14E", "#5CC6F2", "#B38CF2"])
        bx, bz = x + (i - 1) * 0.28, z + rnd.uniform(0, 0.3)
        sphere((bx, y, bz), (0.2, 0.2, 0.25), mat("balloon" + c, srgb(c), 0.25), name="balloon")
        kit.capsule((bx, y, bz - 0.25), (x, y, z - 0.9), 0.005, mat("string", srgb("#EEEEEE"), 0.8))


def festival_hall(seed=10):
    """학교 축제 복도 (낮): 현수막, 삼각 깃발, 풍선, 사물함, 창문."""
    _hall_base("#F3EBDD", seed=seed)
    box((0, -1.72, 0.5), (14, 0.05, 1.0), mat("hwain", srgb("#9CC5D9"), 0.8), 0, name="wainscot")
    sign_board(0, -1.74, 3.35, 3.4, 0.62, "pink", "학교 축제", bg="#F25C7A", strength=2)
    for wx in (-2.9, 2.9):
        box((wx, -1.74, 2.7), (1.4, 0.05, 1.5), mat("cwframe", srgb("#FFFFFF"), 0.6), 0.01, name="winframe")
        box((wx, -1.77, 2.7), (1.25, 0.03, 1.35), mat("csky", srgb("#8FD0F2"), 0.5, emit=(0.7, 0.9, 1), emit_strength=0.5), 0, name="sky")
    rnd = random.Random(seed)
    for i in range(6):  # 사물함
        c = rnd.choice(["#7FA7D9", "#8CC7B0", "#F2B07A"])
        box((-1.25 + i * 0.5, -1.72, 1.0), (0.46, 0.25, 1.9), mat("locker" + c, srgb(c), 0.5), 0.01, name="locker")
    bunting(-3.8, 3.8, -1.75, 4.1, seed)
    balloons(-1.9, -2.0, 2.6, seed)
    balloons(1.9, -2.0, 2.5, seed + 1)
    kit.world((0.85, 0.85, 0.85), 0.8)
    kit.area((0, -7, 4), (0, -2, 1.2), 600, 6, (1.0, 0.97, 0.92))


def haunted_entrance(seed=11):
    """귀신의 집 입구: 검은 커튼 문, 빨간 '귀신의 집' 간판, 피 묻은 손바닥 자국, 축제 깃발."""
    _hall_base("#6E6480", floor="#8C7A6A", seed=seed)
    box((0, -1.74, 1.3), (1.9, 0.06, 2.6), mat("doorframe", srgb("#3A2A22"), 0.6), 0.02, name="doorframe")
    box((0, -1.78, 1.25), (1.6, 0.04, 2.5), mat("curtain", srgb("#141018"), 0.95), 0, name="curtain")
    sign_board(0, -1.8, 3.05, 2.6, 0.6, "red", "귀신의 집", bg="#14080A", text_color="red", strength=6)
    rnd = random.Random(seed)
    for _ in range(6):
        x = rnd.choice([-1, 1]) * rnd.uniform(1.2, 2.6)
        sphere((x, -1.71, rnd.uniform(1.0, 2.4)), (0.13, 0.01, 0.17), mat("hand", srgb("#B3121C"), 0.6), name="hand")
    for x in (-2.4, 2.4):  # 종이 유령
        sphere((x, -1.75, 2.9), (0.3, 0.05, 0.36), PAPER(), name="paperghost")
        for ex in (-0.1, 0.1):
            sphere((x + ex, -1.8, 2.95), (0.04, 0.01, 0.06), mat("ink", srgb("#111111"), 0.5), name="ghosteye")
    bunting(-3.8, 3.8, -1.75, 4.1, seed)
    kit.world((0.15, 0.1, 0.2), 0.5)
    kit.area((0, -7, 4), (0, -2, 1.2), 320, 6, (1.0, 0.85, 0.85))
    kit.area((0, -2.6, 3.6), (0, 0.3, 0), 120, 2.0, (1.0, 0.2, 0.2))


def haunted_dark(seed=12):
    """귀신의 집 안 (깜깜한 교실): 검은 천, 쌓인 책상, 빨간 조명, 매달린 전구."""
    _hall_base("#1C1822", floor="#3A3038", seed=seed)
    rnd = random.Random(seed)
    for i in range(9):  # 늘어진 천
        x = -4 + i
        box((x, -1.7 - rnd.uniform(0, 0.2), 2.6), (0.9, 0.05, 5.2), mat("drape", srgb(rnd.choice(["#141018", "#201826"])), 0.95), 0, name="drape")
    for x, r in ((-2.6, 8), (2.7, -12)):  # 기울어진 책상 더미
        box((x, -2.3, 0.4), (1.1, 0.7, 0.8), mat("cdeskleg", srgb("#4A4F59"), 0.6), 0.02, name="desk", rot=(0, math.radians(r), 0))
        box((x + 0.1, -2.3, 1.0), (1.1, 0.7, 0.08), mat("cdesk", srgb("#6E5A44"), 0.6), 0.01, name="desktop", rot=(0, math.radians(-r), 0))
    kit.capsule((0.6, -2.4, 5), (0.6, -2.4, 3.3), 0.01, mat("wire", srgb("#111111"), 0.8))
    sphere((0.6, -2.4, 3.2), (0.1, 0.1, 0.13), mat("bulb", (1, 0.4, 0.3), 0.4, emit=(1, 0.35, 0.25), emit_strength=8), name="bulb")
    kit.world((0.03, 0.02, 0.05), 0.4)
    kit.area((0, -7, 4), (0, -2, 1.2), 190, 6, (0.65, 0.65, 1.0))
    kit.area((-3, -4.6, 2.5), (0, 0, 1.4), 260, 1.5, (1.0, 0.15, 0.15))
    kit.point((0.6, -2.6, 3.0), 60, (1.0, 0.4, 0.3), 0.15)


def ghost(x, y, z=0.0):
    """튀어나오는 이불 귀신. 루트 empty를 돌려준다 (animate.py가 키프레임)."""
    bpy_ = __import__("bpy")
    bpy_.ops.object.empty_add(location=(x, y, z))
    root = bpy_.context.object
    root.name = "ghost"
    white = mat("ghostsheet", srgb("#F4F2FA"), 0.7)
    sphere((0, 0, 1.75), (0.55, 0.5, 0.55), white, parent=root, name="ghost_head")
    kit.capsule((0, 0, 0.35), (0, 0, 1.6), 0.6, white, parent=root)
    for ex in (-0.18, 0.18):
        sphere((ex, -0.5, 1.8), (0.1, 0.06, 0.15), mat("ghosteyes", srgb("#111111"), 0.5), parent=root, name="ghost_eye")
    sphere((0, -0.56, 1.5), (0.12, 0.06, 0.16), mat("ghostmouth", srgb("#2A0A0E"), 0.5), parent=root, name="ghost_mouth")
    for ax in (-1, 1):
        kit.capsule((ax * 0.5, 0, 1.3), (ax * 0.95, -0.2, 1.75), 0.14, white, parent=root)
    return root


SETS = {"classroom": classroom, "chalkboard": chalkboard_set, "bedroom": bedroom, "study": study, "path": path_sunset,
        "hallway": hallway, "library": library, "busstop": busstop, "schoolyard": schoolyard,
        "downtown": downtown, "shop": shop_interior, "hongdae": hongdae, "academy": academy_street, "crosswalk": crosswalk_street,
        "convenience": convenience_store, "busstop_night": bus_stop_night,
        "room_night": room_night, "classroom_day": classroom_day,
        "festival": festival_hall, "haunted_entrance": haunted_entrance, "haunted_dark": haunted_dark}

def headlights(x, y, z=0.55, power=900):
    """다가오는 차의 전조등 두 개 + 눈부신 빛 (인물 쪽을 향함)."""
    for dx in (-0.45, 0.45):
        sphere((x, y + dx, z), (0.06, 0.13, 0.09), mat("headlamp", (1, 1, 0.95), 0.2, emit=(1, 0.97, 0.88), emit_strength=40),
               name="headlamp")
    kit.area((x + 0.3, y, z + 0.3), (0, 0, 1.0), power, 1.2, (1, 0.96, 0.88))


PROPS = {
    "headlights": lambda p: headlights(*p["pos"][:2], power=p.get("power", 900)),
    "desk": lambda p: desk(*p["pos"][:2]),
    "chair": lambda p: chair(*p["pos"][:2]),
    "paper": lambda p: paper(*p["pos"]),
    "book": lambda p: book(*p["pos"], color=p.get("color", "#8C2F2F"), rot=p.get("rot", 0), open_=p.get("open", False), tilt=p.get("tilt", (0, 0))),
    "thread": lambda p: thread(p["points"], p.get("gap")),
    "bracelet": lambda p: bracelet(*p["pos"], rot=p.get("rot", 0)),
    "earbud": lambda p: earbud(*p["pos"]),
    "tree": lambda p: tree(*p["pos"][:2], p.get("scale", 1.0)),
    "cup": lambda p: cup(*p["pos"]),
    "candle": lambda p: candle(*p["pos"]),
    "blanket": lambda p: blanket(*p.get("pos", (0, -0.1, 0.7))),
    "laptop": lambda p: laptop(*p["pos"], rot=p.get("rot", 0)),
    "phone": lambda p: phone(*p["pos"], rot=p.get("rot", 0)),
    "notebook": lambda p: notebook(*p["pos"]),
    "bag": lambda p: bag(*p["pos"], color=p.get("color", "#3A3F55"), rot=p.get("rot", 0)),
    "pencilcase": lambda p: pencilcase(*p["pos"], color=p.get("color", "#E8A0B0"), rot=p.get("rot", 0)),
    "bottle": lambda p: bottle(*p["pos"], color=p.get("color", "#8EC5E8")),
    "book_stack": lambda p: book_stack(*p["pos"], n=p.get("n", 3), seed=p.get("seed", 0)),
    "bench": lambda p: box((p["pos"][0], p["pos"][1], 0.42), (p.get("w", 2.4), 0.42, 0.06), WOOD(), 0.01, name="bench"),
    "cafetable": lambda p: cafetable(*p["pos"][:2]),
    "stall": lambda p: stall(*p["pos"][:2]),
}
