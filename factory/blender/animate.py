"""부위별 캐릭터 애니메이션: 캐릭터만 투명 배경으로 프레임을 렌더링한다 (배경은 make.py가 합성).

사용법: ~/.venv-blender/bin/python factory/blender/animate.py spec.json out_dir
spec: {"dur": 4.0, "fps": 12, "res": 0.5, "actors": [{"kind": "seoa", "x": -0.5, "rot": 15, "blush": true,
        "actions": [{"do": "walk", "t0": 0, "t1": 1.2, "from_x": 3}, {"do": "hop", "t": 1.6}, ...]}]}
화면 좌표: 1080x1920 기준 발바닥이 y=1450px, 1m = 480px, x=0이 화면 가운데.
동작(do): walk / hop / look(turn, tilt) / nod / wave / cheeks(두 손 볼에) / blush / smile / bangs / turn(rot)
자동: 숨쉬기, 팔 살랑, 눈 깜빡임
"""
import json
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpy  # noqa: E402

import kit  # noqa: E402
import sets  # noqa: E402

H_M = 1920 / 480.0  # 화면 높이(m): 1m = 480px
CAM_Z = (1450 - 960) / 480.0  # 발바닥(0m)이 1450px(보도 위)에 오도록


def parts(root, prefix):
    return [o for o in root.children_recursive if o.name.split(".")[0].startswith(prefix)]


def joint(root, name):
    return bpy.data.objects[root.name + "_" + name]


class K:
    """키프레임 도우미: 초 단위로 값을 넣는다."""
    def __init__(self, fps):
        self.fps = fps

    def f(self, t):
        return 1 + round(t * self.fps)

    def rot(self, obj, t, x=None, y=None, z=None):
        e = obj.rotation_euler
        for i, v in enumerate((x, y, z)):
            if v is not None:
                e[i] = math.radians(v)
        obj.keyframe_insert("rotation_euler", frame=self.f(t))

    def loc(self, obj, t, x=None, y=None, z=None):
        for i, v in enumerate((x, y, z)):
            if v is not None:
                obj.location[i] = v
        obj.keyframe_insert("location", frame=self.f(t))

    def scale(self, obj, t, sx, sy, sz):
        obj.scale = (sx, sy, sz)
        obj.keyframe_insert("scale", frame=self.f(t))

    def hide(self, obj, t, hidden):
        obj.hide_render = hidden
        obj.keyframe_insert("hide_render", frame=self.f(t))


def animate_actor(k, a, dur, rnd):
    root = kit.character(a["kind"], (a.get("x", 0), a.get("y", 0), 0), math.radians(a.get("rot", 0)), rig=True,
                         **{key: a[key] for key in ("pose", "head_turn", "head_tilt", "look_down", "blush", "expression",
                                                    "bangs_lift", "messy") if key in a})
    bs = a.get("scale", 1.0)
    root.scale = (bs, bs, bs)
    body = joint(root, "body")
    neck = [o for o in root.children_recursive if o.name.startswith(a["kind"] + "_neck")][0]
    armL, armR, legL, legR = (joint(root, n) for n in ("armL", "armR", "legL", "legR"))
    base_neck = tuple(math.degrees(v) for v in neck.rotation_euler)
    acts = a.get("actions", [])
    busy = []  # (t0, t1) 구간: 이 동안은 기본 숨쉬기 대신 동작

    # 기본: 숨쉬기 + 팔 살랑 (0.6초마다 키)
    t = 0.0
    while t <= dur + 0.01:
        ph = 2 * math.pi * t / 1.6
        k.scale(body, t, 1 - 0.01 * math.sin(ph), 1, 1 + 0.025 * math.sin(ph))
        t += 0.4
    for arm, s in ((armL, -1), (armR, 1)):
        k.rot(arm, 0, 0, -6 * s, 0)
    for leg in (legL, legR):
        k.rot(leg, 0, 0, 0, 0)
    k.rot(neck, 0, *base_neck)
    k.loc(root, 0, z=0)

    for ac in acts:
        do = ac["do"]
        if do == "walk":
            t0, t1 = ac["t0"], ac["t1"]
            k.loc(root, 0, x=ac["from_x"])
            k.loc(root, t0, x=ac["from_x"])
            k.loc(root, t1, x=a.get("x", 0))
            step, n = 0.22, 0
            tt = t0
            while tt < t1:
                sw = 28 if n % 2 == 0 else -28
                k.rot(legL, tt, sw, 0, 0); k.rot(legR, tt, -sw, 0, 0)
                k.rot(armL, tt, -sw * 0.9, 8, 0); k.rot(armR, tt, sw * 0.9, -8, 0)
                k.loc(root, tt, z=0.0); k.loc(root, tt + step / 2, z=0.06)
                tt += step
                n += 1
            k.rot(legL, t1, 0, 0, 0); k.rot(legR, t1, 0, 0, 0)
            k.rot(armL, t1, 0, 6, 0); k.rot(armR, t1, 0, -6, 0)
            k.loc(root, t1, z=0.0)
        elif do == "hop":
            t0 = ac["t"]
            b = bs
            k.loc(root, t0, z=0); k.scale(root, t0, b, b, b)
            k.scale(root, t0 + 0.08, 1.06 * b, 1.06 * b, 0.9 * b)
            k.loc(root, t0 + 0.1, z=0)
            k.loc(root, t0 + 0.3, z=ac.get("height", 0.3)); k.scale(root, t0 + 0.2, 0.95 * b, 0.95 * b, 1.08 * b)
            k.rot(armL, t0 + 0.3, 0, 70, 0); k.rot(armR, t0 + 0.3, 0, -70, 0)
            k.loc(root, t0 + 0.5, z=0); k.scale(root, t0 + 0.5, 1.07 * b, 1.07 * b, 0.9 * b)
            k.scale(root, t0 + 0.62, b, b, b)
            k.rot(armL, t0 + 0.62, 0, 6, 0); k.rot(armR, t0 + 0.62, 0, -6, 0)
        elif do == "look":
            t0 = ac["t"]
            k.rot(neck, max(0, t0 - 0.01), *[math.degrees(v) for v in neck.rotation_euler])
            k.rot(neck, t0 + ac.get("d", 0.25), base_neck[0] + ac.get("nod", 0), base_neck[1] + ac.get("tilt", 0),
                  base_neck[2] + ac.get("turn", 0))
        elif do == "nod":
            t0 = ac["t"]
            for j in range(ac.get("n", 2)):
                k.rot(neck, t0 + j * 0.36, base_neck[0], None, None)
                k.rot(neck, t0 + j * 0.36 + 0.18, base_neck[0] + 14, None, None)
            k.rot(neck, t0 + ac.get("n", 2) * 0.36, base_neck[0], None, None)
        elif do == "wave":
            t0, d = ac["t"], ac.get("d", 1.2)
            arm = armR if ac.get("side", "R") == "R" else armL
            s = 1 if arm is armR else -1
            k.rot(arm, t0, 0, -6 * s, 0)
            tt, n = t0 + 0.2, 0
            while tt < t0 + d:
                k.rot(arm, tt, 0, -(150 if n % 2 == 0 else 115) * s, 0)
                tt += 0.2
                n += 1
            k.rot(arm, t0 + d + 0.2, 0, -6 * s, 0)
        elif do == "cheeks":  # 부끄러워서 두 손을 볼로
            t0 = ac["t"]
            for arm, s in ((armL, -1), (armR, 1)):
                k.rot(arm, t0, 0, -6 * s, 0)
                k.rot(arm, t0 + 0.25, -150, 25 * s, 0)
                if ac.get("d"):
                    k.rot(arm, t0 + ac["d"], -150, 25 * s, 0)
                    k.rot(arm, t0 + ac["d"] + 0.25, 0, -6 * s, 0)
            k.rot(neck, t0, *base_neck)
            k.rot(neck, t0 + 0.25, base_neck[0] + 8, base_neck[1] + 10, base_neck[2])
        elif do == "blush":
            for o in parts(root, "blush"):
                k.hide(o, 0, True)
                k.hide(o, ac["t"], False)
        elif do == "smile":
            for o in parts(root, "mouth"):
                k.scale(o, 0, *o.scale)
                k.scale(o, ac["t"], o.scale[0] * 1.7, o.scale[1], o.scale[2] * 1.6)
        elif do == "bangs":
            t0 = ac["t"]
            for o in parts(root, "bang_strand") + parts(root, "front_mass"):  # 바람에 앞머리가 위로 넘어감
                k.loc(o, 0, *o.location)
                k.rot(o, 0, *[math.degrees(v) for v in o.rotation_euler])
                k.loc(o, t0, *o.location)
                k.rot(o, t0, *[math.degrees(v) for v in o.rotation_euler])
                up = 0.04 if o.name.startswith("front_mass") else 0.16
                k.loc(o, t0 + 0.35, o.location[0], o.location[1] + 0.03, o.location[2] + up)
                if o.name.startswith("bang"):
                    k.rot(o, t0 + 0.35, -70, math.degrees(o.rotation_euler[1]), 0)
            # 바람에 살랑: 고개 살짝
            k.rot(neck, t0 + 0.35, base_neck[0] - 6, base_neck[1] + 4, base_neck[2])
        elif do == "cover":  # 두 손으로 앞머리(이마) 가리기
            t0, d = ac["t"], ac.get("d", 2.0)
            for arm, s in ((armL, -1), (armR, 1)):
                k.rot(arm, t0, 0, -6 * s, 0)
                k.rot(arm, t0 + 0.25, -156, 30 * s, 0)
                k.rot(arm, t0 + d, -156, 30 * s, 0)
                k.rot(arm, t0 + d + 0.25, 0, -6 * s, 0)
            k.rot(neck, t0, *base_neck)
            k.rot(neck, t0 + 0.25, base_neck[0] + 20, base_neck[1], base_neck[2])
            k.rot(neck, t0 + d, base_neck[0] + 20, base_neck[1], base_neck[2])
            k.rot(neck, t0 + d + 0.25, *base_neck)
        elif do == "grab":  # 옆 사람 팔을 꽉 붙잡기: 팔을 뻗고 몸을 살짝 기울여 다가감
            t0, d = ac["t"], ac.get("d", 2.0)
            arm = armR if ac.get("side", "R") == "R" else armL
            s = 1 if arm is armR else -1
            dx = ac.get("dx", 0.18) * s
            x0 = a.get("x", 0)
            k.rot(arm, t0, 0, -6 * s, 0)
            k.loc(root, t0, x=x0)
            k.rot(arm, t0 + 0.15, -35, -75 * s, 0)
            k.loc(root, t0 + 0.15, x=x0 + dx)
            k.rot(body, t0, 0, 0, 0)
            k.rot(body, t0 + 0.15, 0, -8 * s, 0)
            # 덜덜 떨기
            tt, n = t0 + 0.25, 0
            while tt < t0 + d:
                k.rot(arm, tt, -35, (-75 + (4 if n % 2 else -4)) * s, 0)
                tt += 0.12
                n += 1
            k.rot(arm, t0 + d, -35, -75 * s, 0)
        elif do == "shake":  # 무서워서 덜덜
            t0, d = ac["t"], ac.get("d", 1.0)
            tt, n = t0, 0
            while tt < t0 + d:
                k.rot(body, tt, 0, 3 if n % 2 else -3, 0)
                tt += 0.08
                n += 1
            k.rot(body, t0 + d, 0, 0, 0)
        elif do == "turn":
            k.rot(root, ac["t"], None, None, math.degrees(root.rotation_euler[2]))
            k.rot(root, ac["t"] + 0.25, None, None, ac["rot"])

    # 눈 깜빡임
    eyes = parts(root, "eye") + parts(root, "glint")
    if a.get("blink", True) and eyes:
        tt = rnd.uniform(0.5, 1.5)
        for o in eyes:
            k.scale(o, 0, *o.scale)
        while tt < dur:
            for o in eyes:
                sc = tuple(o.scale)
                k.scale(o, tt - 0.01, *sc)
                k.scale(o, tt + 0.06, sc[0], sc[1], sc[2] * 0.12)
                k.scale(o, tt + 0.15, *sc)
            tt += rnd.uniform(2.2, 3.6)


def main():
    spec = json.loads(Path(sys.argv[-2]).read_text())
    out = Path(sys.argv[-1])
    out.mkdir(parents=True, exist_ok=True)
    sc = kit.reset()
    kit._mats.clear()
    fps, dur = spec.get("fps", 12), spec["dur"]
    sc.render.fps = fps
    sc.frame_start, sc.frame_end = 1, 1 + round(dur * fps)
    sc.render.film_transparent = True
    sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
    sc.render.resolution_percentage = int(spec.get("res", 0.5) * 100)
    sc.cycles.samples = spec.get("samples", 16)
    # 디테일 모드(Cycles): 적은 샘플 + 디노이즈 + 프레임 간 BVH 재사용으로 프레임당 몇 초
    sc.cycles.use_denoising = True
    sc.cycles.denoiser = "OPENIMAGEDENOISE"
    sc.cycles.max_bounces = 2
    sc.cycles.denoising_prefilter = "FAST"
    sc.render.use_persistent_data = True
    if spec.get("scene3d"):  # 배경 세트까지 같이 움직이는 한 장면으로 렌더 (그림자도 바닥에 생김)
        sd = spec["scene3d"]
        sets.SETS[sd["set"]](**sd.get("set_args", {}))
        for p in sd.get("props", []):
            sets.PROPS[p["type"]](p)
        c = sd["camera"]
        kit.camera(c["pos"], c["target"], c.get("lens", 40))
        sc.render.film_transparent = False
    else:
        kit.world((0.18, 0.18, 0.3), 0.7)
        kit.area((-1.6, -4.4, 3.0), (0, 0, 1.0), 450, 3.0, (1.0, 0.88, 0.75))
        kit.area((-2.4, 2.0, 2.2), (0, 0, 1.1), 260, 1.2, (1.0, 0.35, 0.65))
        kit.area((2.4, 2.0, 2.2), (0, 0, 1.1), 240, 1.2, (0.35, 0.85, 1.0))
        bpy.ops.object.camera_add(location=(0, -10, CAM_Z), rotation=(math.radians(90), 0, 0))
        cam = bpy.context.object
        cam.data.type = "ORTHO"
        cam.data.ortho_scale = H_M
        sc.camera = cam
    if spec.get("flat"):
        kit.flat_style(sc)
    k = K(fps)
    rnd = random.Random(spec.get("seed", 0))
    for a in spec["actors"]:
        animate_actor(k, a, dur, rnd)
    for g in spec.get("ghosts", []):  # 튀어나오는 귀신: t까지 숨어 있다가 쑥
        gr = sets.ghost(g["x"], g.get("y", -3.6), 0)
        t0 = g["t"]
        gs = g.get("scale", 1.0)
        k.scale(gr, 0, 0.01, 0.01, 0.01)
        k.scale(gr, t0, 0.01, 0.01, 0.01)
        k.scale(gr, t0 + 0.15, 1.2 * gs, 1.2 * gs, 1.25 * gs)
        k.scale(gr, t0 + 0.3, gs, gs, gs)
        k.loc(gr, t0, z=-1.0)
        k.loc(gr, t0 + 0.15, z=0.25)
        tt, n = t0 + 0.3, 0
        while tt < dur:
            k.loc(gr, tt, z=0.25 + (0.08 if n % 2 else 0))
            k.rot(gr, tt, 0, 6 if n % 2 else -6, 0)
            tt += 0.35
            n += 1
    # 부드럽게 (베지어 기본) — 걷기만 너무 흐물하지 않도록 그대로 둔다
    sc.render.filepath = str(out / "f")
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGBA"
    bpy.ops.render.render(animation=True)


if __name__ == "__main__":
    main()
